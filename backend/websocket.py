from fastapi import WebSocket, WebSocketDisconnect, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import Dict, List, Set
import json
import logging

from database import get_database

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        # Store active connections by channel
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Store user info by websocket
        self.user_connections: Dict[WebSocket, dict] = {}

    async def connect(self, websocket: WebSocket, channel_id: str, user_id: str, db: AsyncIOMotorDatabase):
        """Accept websocket connection and add to channel."""
        await websocket.accept()
        
        # Get user info
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            await websocket.close(code=4004, reason="User not found")
            return False
        
        # Add to channel connections
        if channel_id not in self.active_connections:
            self.active_connections[channel_id] = set()
        
        self.active_connections[channel_id].add(websocket)
        self.user_connections[websocket] = {
            "user_id": user_id,
            "channel_id": channel_id,
            "username": user["username"],
            "avatar": user["avatar"],
            "level": user["level"]
        }
        
        logger.info(f"User {user['username']} connected to channel {channel_id}")
        
        # Notify channel about new user
        await self.broadcast_to_channel(channel_id, {
            "type": "user_joined",
            "user": {
                "username": user["username"],
                "avatar": user["avatar"],
                "level": user["level"]
            }
        }, exclude_ws=websocket)
        
        return True

    def disconnect(self, websocket: WebSocket):
        """Remove websocket connection."""
        if websocket in self.user_connections:
            user_info = self.user_connections[websocket]
            channel_id = user_info["channel_id"]
            
            # Remove from channel
            if channel_id in self.active_connections:
                self.active_connections[channel_id].discard(websocket)
                
                # Clean up empty channels
                if not self.active_connections[channel_id]:
                    del self.active_connections[channel_id]
            
            logger.info(f"User {user_info['username']} disconnected from channel {channel_id}")
            
            # Notify channel about user leaving (fire and forget)
            try:
                import asyncio
                asyncio.create_task(self.broadcast_to_channel(channel_id, {
                    "type": "user_left",
                    "user": {
                        "username": user_info["username"]
                    }
                }))
            except Exception as e:
                logger.error(f"Error broadcasting user left: {e}")
            
            del self.user_connections[websocket]

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to specific websocket."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)

    async def broadcast_to_channel(self, channel_id: str, message: dict, exclude_ws: WebSocket = None):
        """Send message to all connections in a channel."""
        if channel_id not in self.active_connections:
            return
        
        connections_to_remove = []
        message_text = json.dumps(message)
        
        for connection in self.active_connections[channel_id].copy():
            if connection == exclude_ws:
                continue
                
            try:
                await connection.send_text(message_text)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                connections_to_remove.append(connection)
        
        # Clean up broken connections
        for connection in connections_to_remove:
            self.disconnect(connection)

    def get_channel_users(self, channel_id: str) -> List[dict]:
        """Get list of users currently in channel."""
        if channel_id not in self.active_connections:
            return []
        
        users = []
        for ws in self.active_connections[channel_id]:
            if ws in self.user_connections:
                user_info = self.user_connections[ws]
                users.append({
                    "username": user_info["username"],
                    "avatar": user_info["avatar"],
                    "level": user_info["level"]
                })
        
        return users

manager = ConnectionManager()

async def websocket_endpoint(websocket: WebSocket, channel_id: str, user_id: str, db: AsyncIOMotorDatabase = Depends(get_database)):
    """WebSocket endpoint for real-time chat."""
    
    # Connect user
    success = await manager.connect(websocket, channel_id, user_id, db)
    if not success:
        return
    
    try:
        # Send welcome message with channel users
        channel_users = manager.get_channel_users(channel_id)
        await manager.send_personal_message({
            "type": "connected",
            "channel_id": channel_id,
            "online_users": channel_users
        }, websocket)
        
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Handle different message types
            if message_data.get("type") == "chat_message":
                await handle_chat_message(websocket, channel_id, message_data, db)
            elif message_data.get("type") == "typing":
                await handle_typing(websocket, channel_id, message_data)
            elif message_data.get("type") == "reaction":
                await handle_reaction(websocket, channel_id, message_data, db)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

async def handle_chat_message(websocket: WebSocket, channel_id: str, message_data: dict, db: AsyncIOMotorDatabase):
    """Handle incoming chat message."""
    if websocket not in manager.user_connections:
        return
    
    user_info = manager.user_connections[websocket]
    user_id = ObjectId(user_info["user_id"])
    
    try:
        # Save message to database
        from datetime import datetime
        new_message = {
            "_id": ObjectId(),
            "content": message_data.get("content", ""),
            "author_id": user_id,
            "channel_id": ObjectId(channel_id),
            "reactions": [],
            "created_at": datetime.utcnow(),
            "edited_at": None
        }
        
        await db.messages.insert_one(new_message)
        
        # Award XP to user
        await db.users.update_one(
            {"_id": user_id},
            {"$inc": {"xp": 5}}
        )
        
        # Broadcast message to channel
        broadcast_message = {
            "type": "new_message",
            "message": {
                "id": str(new_message["_id"]),
                "content": new_message["content"],
                "author": {
                    "username": user_info["username"],
                    "avatar": user_info["avatar"],
                    "level": user_info["level"]
                },
                "timestamp": new_message["created_at"].isoformat(),
                "reactions": []
            }
        }
        
        await manager.broadcast_to_channel(channel_id, broadcast_message)
        
    except Exception as e:
        logger.error(f"Error handling chat message: {e}")
        await manager.send_personal_message({
            "type": "error",
            "message": "Failed to send message"
        }, websocket)

async def handle_typing(websocket: WebSocket, channel_id: str, message_data: dict):
    """Handle typing indicator."""
    if websocket not in manager.user_connections:
        return
    
    user_info = manager.user_connections[websocket]
    
    # Broadcast typing indicator
    typing_message = {
        "type": "typing",
        "user": {
            "username": user_info["username"]
        },
        "is_typing": message_data.get("is_typing", False)
    }
    
    await manager.broadcast_to_channel(channel_id, typing_message, exclude_ws=websocket)

async def handle_reaction(websocket: WebSocket, channel_id: str, message_data: dict, db: AsyncIOMotorDatabase):
    """Handle message reaction."""
    if websocket not in manager.user_connections:
        return
    
    user_info = manager.user_connections[websocket]
    user_id = ObjectId(user_info["user_id"])
    
    try:
        message_id = ObjectId(message_data.get("message_id"))
        emoji = message_data.get("emoji")
        
        # Update message in database
        message = await db.messages.find_one({"_id": message_id})
        if not message:
            return
        
        # Add reaction logic (similar to REST endpoint)
        existing_reaction = None
        for reaction in message.get("reactions", []):
            if reaction["emoji"] == emoji:
                existing_reaction = reaction
                break
        
        if existing_reaction:
            if user_id not in existing_reaction["users"]:
                await db.messages.update_one(
                    {
                        "_id": message_id,
                        "reactions.emoji": emoji
                    },
                    {
                        "$addToSet": {"reactions.$.users": user_id},
                        "$inc": {"reactions.$.count": 1}
                    }
                )
        else:
            new_reaction = {
                "emoji": emoji,
                "users": [user_id],
                "count": 1
            }
            await db.messages.update_one(
                {"_id": message_id},
                {"$push": {"reactions": new_reaction}}
            )
        
        # Broadcast reaction update
        reaction_message = {
            "type": "reaction_added",
            "message_id": str(message_id),
            "emoji": emoji,
            "user": {
                "username": user_info["username"]
            }
        }
        
        await manager.broadcast_to_channel(channel_id, reaction_message)
        
    except Exception as e:
        logger.error(f"Error handling reaction: {e}")
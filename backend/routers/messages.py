from fastapi import APIRouter, HTTPException, status, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List, Optional
from datetime import datetime

from models import MessageCreate, MessageResponse, ReactionAdd
from auth import verify_token
from database import get_database

router = APIRouter(prefix="/messages", tags=["Messages"])

@router.get("/{channel_id}", response_model=List[MessageResponse])
async def get_messages(
    channel_id: str,
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Get messages for a channel."""
    try:
        channel_obj_id = ObjectId(channel_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid channel ID"
        )
    
    # Check if channel exists
    channel = await db.channels.find_one({"_id": channel_obj_id})
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    # Get messages
    messages_cursor = (db.messages
                      .find({"channel_id": channel_obj_id})
                      .sort("created_at", -1)
                      .skip(offset)
                      .limit(limit))
    
    messages = await messages_cursor.to_list(length=limit)
    messages.reverse()  # Show oldest first
    
    # Get author information for all messages
    author_ids = list(set([msg["author_id"] for msg in messages]))
    authors_cursor = db.users.find({"_id": {"$in": author_ids}})
    authors = await authors_cursor.to_list(length=len(author_ids))
    
    # Create author lookup
    authors_dict = {str(author["_id"]): author for author in authors}
    
    formatted_messages = []
    for message in messages:
        author = authors_dict.get(str(message["author_id"]))
        if not author:
            continue
            
        # Format reactions
        formatted_reactions = []
        for reaction in message.get("reactions", []):
            formatted_reactions.append({
                "emoji": reaction["emoji"],
                "count": reaction["count"]
            })
        
        message_data = MessageResponse(
            id=str(message["_id"]),
            content=message["content"],
            author={
                "username": author["username"],
                "avatar": author["avatar"],
                "level": author["level"]
            },
            timestamp=message["created_at"],
            reactions=formatted_reactions
        )
        formatted_messages.append(message_data)
    
    return formatted_messages

@router.post("/{channel_id}")
async def send_message(
    channel_id: str,
    message_data: MessageCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Send a message to a channel."""
    try:
        channel_obj_id = ObjectId(channel_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid channel ID"
        )
    
    # Check if channel exists
    channel = await db.channels.find_one({"_id": channel_obj_id})
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    # Create message
    new_message = {
        "_id": ObjectId(),
        "content": message_data.content,
        "author_id": user_id,
        "channel_id": channel_obj_id,
        "reactions": [],
        "created_at": datetime.utcnow(),
        "edited_at": None
    }
    
    await db.messages.insert_one(new_message)
    
    # Award XP to user (5 XP per message)
    await db.users.update_one(
        {"_id": user_id},
        {"$inc": {"xp": 5}}
    )
    
    # Check for level up (every 1000 XP = 1 level)
    user = await db.users.find_one({"_id": user_id})
    new_level = (user["xp"] // 1000) + 1
    if new_level > user["level"]:
        await db.users.update_one(
            {"_id": user_id},
            {
                "$set": {"level": new_level},
                "$inc": {"coins": 50}  # Bonus coins for level up
            }
        )
    
    # Get author info for response
    author = await db.users.find_one({"_id": user_id})
    
    return {
        "id": str(new_message["_id"]),
        "content": new_message["content"],
        "author": {
            "username": author["username"],
            "avatar": author["avatar"],
            "level": author["level"]
        },
        "timestamp": new_message["created_at"],
        "reactions": []
    }

@router.post("/{message_id}/react")
async def add_reaction(
    message_id: str,
    reaction_data: ReactionAdd,
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Add a reaction to a message."""
    try:
        message_obj_id = ObjectId(message_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid message ID"
        )
    
    # Check if message exists
    message = await db.messages.find_one({"_id": message_obj_id})
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Check if user already reacted with this emoji
    existing_reaction = None
    for reaction in message.get("reactions", []):
        if reaction["emoji"] == reaction_data.emoji:
            existing_reaction = reaction
            break
    
    if existing_reaction:
        # Check if user already reacted
        if user_id not in existing_reaction["users"]:
            # Add user to reaction
            await db.messages.update_one(
                {
                    "_id": message_obj_id,
                    "reactions.emoji": reaction_data.emoji
                },
                {
                    "$addToSet": {"reactions.$.users": user_id},
                    "$inc": {"reactions.$.count": 1}
                }
            )
        else:
            return {"success": True, "message": "Already reacted with this emoji"}
    else:
        # Add new reaction
        new_reaction = {
            "emoji": reaction_data.emoji,
            "users": [user_id],
            "count": 1
        }
        await db.messages.update_one(
            {"_id": message_obj_id},
            {"$push": {"reactions": new_reaction}}
        )
    
    return {"success": True, "message": "Reaction added successfully"}
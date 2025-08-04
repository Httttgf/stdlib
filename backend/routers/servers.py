from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List

from models import ServerResponse
from auth import verify_token
from database import get_database

router = APIRouter(prefix="/servers", tags=["Servers"])

@router.get("/", response_model=List[ServerResponse])
async def get_servers(db: AsyncIOMotorDatabase = Depends(get_database), user_id: ObjectId = Depends(verify_token)):
    """Get all available servers with their channels."""
    
    # Get all servers
    servers_cursor = db.servers.find({})
    servers = await servers_cursor.to_list(length=100)
    
    formatted_servers = []
    for server in servers:
        # Get channels for this server
        channels_cursor = db.channels.find({"server_id": server["_id"]}).sort("position", 1)
        channels = await channels_cursor.to_list(length=50)
        
        # Format channels
        formatted_channels = []
        for channel in channels:
            channel_data = {
                "id": str(channel["_id"]),
                "name": channel["name"],
                "type": channel["type"],
                "unread": channel.get("unread_count", 0),
                "members": channel.get("members_count", 0) if channel["type"] == "voice" else None
            }
            formatted_channels.append(channel_data)
        
        # Format server
        server_data = ServerResponse(
            id=str(server["_id"]),
            name=server["name"],
            icon=server["icon"],
            rating=server["rating"],
            member_count=server["member_count"],
            channels=formatted_channels
        )
        formatted_servers.append(server_data)
    
    return formatted_servers

@router.get("/{server_id}/channels")
async def get_server_channels(
    server_id: str, 
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Get channels for a specific server."""
    try:
        server_obj_id = ObjectId(server_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid server ID"
        )
    
    # Check if server exists
    server = await db.servers.find_one({"_id": server_obj_id})
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    # Get channels
    channels_cursor = db.channels.find({"server_id": server_obj_id}).sort("position", 1)
    channels = await channels_cursor.to_list(length=50)
    
    formatted_channels = []
    for channel in channels:
        channel_data = {
            "id": str(channel["_id"]),
            "name": channel["name"],
            "type": channel["type"],
            "unread": channel.get("unread_count", 0),
            "members": channel.get("members_count", 0) if channel["type"] == "voice" else None,
            "position": channel["position"]
        }
        formatted_channels.append(channel_data)
    
    return {"channels": formatted_channels}

@router.post("/{server_id}/join")
async def join_server(
    server_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Join a server."""
    try:
        server_obj_id = ObjectId(server_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid server ID"
        )
    
    # Check if server exists
    server = await db.servers.find_one({"_id": server_obj_id})
    if not server:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Server not found"
        )
    
    # Check if user is already a member
    if user_id in server.get("members", []):
        return {"success": True, "message": "Already a member of this server"}
    
    # Add user to server members
    await db.servers.update_one(
        {"_id": server_obj_id},
        {
            "$addToSet": {"members": user_id},
            "$inc": {"member_count": 1}
        }
    )
    
    return {"success": True, "message": "Successfully joined server"}
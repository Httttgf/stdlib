from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime

from models import UserProfile, UserResponse
from auth import verify_token
from database import get_database

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/profile", response_model=UserResponse)
async def get_user_profile(db: AsyncIOMotorDatabase = Depends(get_database), user_id: ObjectId = Depends(verify_token)):
    """Get user profile with skins collection."""
    user = await db.users.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user skins
    user_skins_cursor = db.user_skins.find({"user_id": user_id})
    user_skins = await user_skins_cursor.to_list(length=100)
    
    # Get skin details
    skin_ids = [user_skin["skin_id"] for user_skin in user_skins]
    if skin_ids:
        skins_cursor = db.skins.find({"_id": {"$in": skin_ids}})
        skins = await skins_cursor.to_list(length=100)
    else:
        skins = []
    
    # Format skins data
    formatted_skins = []
    for skin in skins:
        skin_data = {
            "id": str(skin["_id"]),
            "name": skin["name"],
            "rarity": skin["rarity"],
            "value": skin["price"]
        }
        formatted_skins.append(skin_data)
    
    return UserResponse(
        id=str(user["_id"]),
        username=user["username"],
        email=user["email"],
        level=user["level"],
        xp=user["xp"],
        coins=user["coins"],
        avatar=user["avatar"],
        banner=user["banner"],
        custom_status=user["custom_status"],
        bio=user["bio"],
        status=user["status"],
        skins=formatted_skins
    )

@router.put("/profile")
async def update_user_profile(
    profile_data: UserProfile, 
    db: AsyncIOMotorDatabase = Depends(get_database), 
    user_id: ObjectId = Depends(verify_token)
):
    """Update user profile information."""
    
    # Build update document
    update_data = {}
    if profile_data.custom_status is not None:
        update_data["custom_status"] = profile_data.custom_status
    if profile_data.bio is not None:
        update_data["bio"] = profile_data.bio
    if profile_data.avatar is not None:
        update_data["avatar"] = profile_data.avatar
    if profile_data.banner is not None:
        update_data["banner"] = profile_data.banner
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided to update"
        )
    
    # Update user
    result = await db.users.update_one(
        {"_id": user_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {"success": True, "message": "Profile updated successfully"}

@router.get("/{user_id}/skins")
async def get_user_skins(
    user_id: str, 
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user_id: ObjectId = Depends(verify_token)
):
    """Get user's skin collection."""
    try:
        target_user_id = ObjectId(user_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID"
        )
    
    # Get user skins
    user_skins_cursor = db.user_skins.find({"user_id": target_user_id})
    user_skins = await user_skins_cursor.to_list(length=100)
    
    # Get skin details
    skin_ids = [user_skin["skin_id"] for user_skin in user_skins]
    if skin_ids:
        skins_cursor = db.skins.find({"_id": {"$in": skin_ids}})
        skins = await skins_cursor.to_list(length=100)
    else:
        skins = []
    
    # Format skins data
    formatted_skins = []
    for user_skin in user_skins:
        skin = next((s for s in skins if s["_id"] == user_skin["skin_id"]), None)
        if skin:
            skin_data = {
                "id": str(skin["_id"]),
                "name": skin["name"],
                "rarity": skin["rarity"],
                "value": skin["price"],
                "equipped": user_skin.get("equipped", False),
                "obtained_at": user_skin["obtained_at"]
            }
            formatted_skins.append(skin_data)
    
    return {"skins": formatted_skins}
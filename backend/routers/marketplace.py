from fastapi import APIRouter, HTTPException, status, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List, Optional
import random
from datetime import datetime

from models import Skin, Chest, SkinPurchase, ChestOpen
from auth import verify_token
from database import get_database

router = APIRouter(prefix="/marketplace", tags=["Marketplace"])

@router.get("/skins")
async def get_marketplace_skins(
    search: Optional[str] = Query(None),
    rarity: Optional[str] = Query(None),
    sort: str = Query("price-asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, le=50),
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Get skins available in the marketplace."""
    
    # Build query
    query = {}
    if search:
        query["name"] = {"$regex": search, "$options": "i"}
    if rarity and rarity != "all":
        query["rarity"] = rarity
    
    # Build sort
    sort_options = {
        "price-asc": ("price", 1),
        "price-desc": ("price", -1),
        "name": ("name", 1),
        "rarity": ("rarity", -1)
    }
    sort_field, sort_direction = sort_options.get(sort, ("price", 1))
    
    # Get total count
    total = await db.skins.count_documents(query)
    
    # Get skins
    skip = (page - 1) * limit
    skins_cursor = (db.skins
                   .find(query)
                   .sort(sort_field, sort_direction)
                   .skip(skip)
                   .limit(limit))
    
    skins = await skins_cursor.to_list(length=limit)
    
    formatted_skins = []
    for skin in skins:
        skin_data = {
            "id": str(skin["_id"]),
            "name": skin["name"],
            "description": skin["description"],
            "image": skin["image"],
            "rarity": skin["rarity"],
            "price": skin["price"],
            "probability": skin["probability"]
        }
        formatted_skins.append(skin_data)
    
    return {
        "skins": formatted_skins,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit
        }
    }

@router.post("/purchase")
async def purchase_skin(
    purchase_data: SkinPurchase,
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Purchase a skin from the marketplace."""
    try:
        skin_obj_id = ObjectId(purchase_data.skin_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid skin ID"
        )
    
    # Get skin
    skin = await db.skins.find_one({"_id": skin_obj_id})
    if not skin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skin not found"
        )
    
    # Get user
    user = await db.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user already owns this skin
    existing_skin = await db.user_skins.find_one({
        "user_id": user_id,
        "skin_id": skin_obj_id
    })
    if existing_skin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already own this skin"
        )
    
    # Convert price to coins (1€ = 100 coins)
    cost_in_coins = int(skin["price"] * 100)
    
    # Check if user has enough coins
    if user["coins"] < cost_in_coins:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient coins"
        )
    
    # Purchase skin
    await db.user_skins.insert_one({
        "_id": ObjectId(),
        "user_id": user_id,
        "skin_id": skin_obj_id,
        "obtained_at": datetime.utcnow(),
        "equipped": False
    })
    
    # Deduct coins
    new_balance = user["coins"] - cost_in_coins
    await db.users.update_one(
        {"_id": user_id},
        {"$set": {"coins": new_balance}}
    )
    
    return {
        "success": True,
        "message": f"Successfully purchased {skin['name']}",
        "new_balance": new_balance
    }

@router.get("/chests")
async def get_chests(
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Get available chests."""
    chests_cursor = db.chests.find({})
    chests = await chests_cursor.to_list(length=50)
    
    formatted_chests = []
    for chest in chests:
        chest_data = {
            "id": str(chest["_id"]),
            "name": chest["name"],
            "price": chest["price"],
            "image": chest["image"],
            "contents": chest["contents"]
        }
        formatted_chests.append(chest_data)
    
    return {"chests": formatted_chests}

@router.post("/open-chest")
async def open_chest(
    chest_data: ChestOpen,
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Open a chest and get a random skin."""
    try:
        chest_obj_id = ObjectId(chest_data.chest_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid chest ID"
        )
    
    # Get chest
    chest = await db.chests.find_one({"_id": chest_obj_id})
    if not chest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chest not found"
        )
    
    # Get user
    user = await db.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Convert price to coins (1€ = 100 coins)
    cost_in_coins = int(chest["price"] * 100)
    
    # Check if user has enough coins
    if user["coins"] < cost_in_coins:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient coins"
        )
    
    # Get possible skins based on chest rarity range
    rarity_order = {"common": 1, "rare": 2, "epic": 3, "legendary": 4}
    min_rarity_value = rarity_order.get(chest["min_rarity"], 1)
    max_rarity_value = rarity_order.get(chest["max_rarity"], 4)
    
    possible_rarities = [rarity for rarity, value in rarity_order.items() 
                        if min_rarity_value <= value <= max_rarity_value]
    
    # Get skins that user doesn't already own
    user_skins = await db.user_skins.find({"user_id": user_id}).to_list(length=1000)
    owned_skin_ids = [user_skin["skin_id"] for user_skin in user_skins]
    
    available_skins = await db.skins.find({
        "rarity": {"$in": possible_rarities},
        "_id": {"$nin": owned_skin_ids}
    }).to_list(length=1000)
    
    if not available_skins:
        # If no new skins available, give coins as compensation
        compensation = cost_in_coins // 2
        new_balance = user["coins"] - cost_in_coins + compensation
        await db.users.update_one(
            {"_id": user_id},
            {"$set": {"coins": new_balance}}
        )
        
        return {
            "success": True,
            "message": "No new skins available! Received coin compensation.",
            "obtained_skin": None,
            "coins_received": compensation,
            "new_balance": new_balance
        }
    
    # Weighted random selection based on rarity
    weights = []
    for skin in available_skins:
        rarity_weights = {"legendary": 1, "epic": 5, "rare": 20, "common": 74}
        weights.append(rarity_weights.get(skin["rarity"], 20))
    
    # Select random skin
    selected_skin = random.choices(available_skins, weights=weights)[0]
    
    # Give skin to user
    await db.user_skins.insert_one({
        "_id": ObjectId(),
        "user_id": user_id,
        "skin_id": selected_skin["_id"],
        "obtained_at": datetime.utcnow(),
        "equipped": False
    })
    
    # Deduct coins
    new_balance = user["coins"] - cost_in_coins
    await db.users.update_one(
        {"_id": user_id},
        {"$set": {"coins": new_balance}}
    )
    
    return {
        "success": True,
        "message": f"Congratulations! You obtained {selected_skin['name']}!",
        "obtained_skin": {
            "id": str(selected_skin["_id"]),
            "name": selected_skin["name"],
            "rarity": selected_skin["rarity"],
            "image": selected_skin["image"]
        },
        "new_balance": new_balance
    }

@router.get("/balance")
async def get_user_balance(
    db: AsyncIOMotorDatabase = Depends(get_database),
    user_id: ObjectId = Depends(verify_token)
):
    """Get user's balance and collection value."""
    user = await db.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Calculate collection value
    user_skins = await db.user_skins.find({"user_id": user_id}).to_list(length=1000)
    skin_ids = [user_skin["skin_id"] for user_skin in user_skins]
    
    if skin_ids:
        skins = await db.skins.find({"_id": {"$in": skin_ids}}).to_list(length=1000)
        total_collection_value = sum(skin["price"] for skin in skins)
    else:
        total_collection_value = 0.0
    
    return {
        "coins": user["coins"],
        "total_collection_value": total_collection_value,
        "level": user["level"],
        "xp": user["xp"]
    }
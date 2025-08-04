from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import timedelta, datetime
from bson import ObjectId

from models import UserRegistration, UserLogin, TokenResponse, UserResponse
from auth import get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES, verify_token
from database import get_database

router = APIRouter(prefix="/auth", tags=["Authentication"])

async def get_user_with_skins(db: AsyncIOMotorDatabase, user_data: dict) -> UserResponse:
    """Get user data with their skins collection."""
    # Get user skins
    user_skins_cursor = db.user_skins.find({"user_id": user_data["_id"]})
    user_skins = await user_skins_cursor.to_list(length=100)
    
    # Get skin details
    skin_ids = [user_skin["skin_id"] for user_skin in user_skins]
    skins_cursor = db.skins.find({"_id": {"$in": skin_ids}})
    skins = await skins_cursor.to_list(length=100)
    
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
        id=str(user_data["_id"]),
        username=user_data["username"],
        email=user_data["email"],
        level=user_data["level"],
        xp=user_data["xp"],
        coins=user_data["coins"],
        avatar=user_data["avatar"],
        banner=user_data["banner"],
        custom_status=user_data["custom_status"],
        bio=user_data["bio"],
        status=user_data["status"],
        skins=formatted_skins
    )

@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegistration, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Register a new user."""
    # Check if user already exists
    existing_user = await db.users.find_one({
        "$or": [
            {"email": user_data.email},
            {"username": user_data.username}
        ]
    })
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or username already exists"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = {
        "_id": ObjectId(),
        "username": user_data.username,
        "email": user_data.email,
        "password_hash": hashed_password,
        "level": 1,
        "xp": 0,
        "coins": 1000,  # Starting bonus
        "avatar": "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=100&h=100&fit=crop&crop=face",
        "banner": "https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=600&h=200&fit=crop",
        "custom_status": "🎮 Nouveau sur MetaChat !",
        "bio": "Gamer passionné, prêt à explorer MetaChat !",
        "status": "online"
    }
    
    await db.users.insert_one(new_user)
    
    # Give user a starter skin
    starter_skin = await db.skins.find_one({"rarity": "rare"})
    if starter_skin:
        await db.user_skins.insert_one({
            "_id": ObjectId(),
            "user_id": new_user["_id"],
            "skin_id": starter_skin["_id"],
            "equipped": True
        })
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(new_user["_id"])}, expires_delta=access_token_expires
    )
    
    # Return user with skins
    user_response = await get_user_with_skins(db, new_user)
    
    return TokenResponse(
        access_token=access_token,
        user=user_response
    )

@router.post("/login", response_model=TokenResponse)
async def login(user_credentials: UserLogin, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Login user and return JWT token."""
    # Find user by email
    user = await db.users.find_one({"email": user_credentials.email})
    
    if not user or not verify_password(user_credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user["_id"])}, expires_delta=access_token_expires
    )
    
    # Update last active
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_active": datetime.utcnow(), "status": "online"}}
    )
    
    # Return user with skins
    user_response = await get_user_with_skins(db, user)
    
    return TokenResponse(
        access_token=access_token,
        user=user_response
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(db: AsyncIOMotorDatabase = Depends(get_database), user_id: ObjectId = Depends(verify_token)):
    """Get current user information."""
    user = await db.users.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return await get_user_with_skins(db, user)
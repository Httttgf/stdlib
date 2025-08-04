from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId
import uuid

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        return field_schema

# User Models
class UserRegistration(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserProfile(BaseModel):
    custom_status: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None
    banner: Optional[str] = None

class UserSkin(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    skin_id: PyObjectId
    obtained_at: datetime = Field(default_factory=datetime.utcnow)
    equipped: bool = False

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class User(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    username: str
    email: EmailStr
    password_hash: str
    level: int = 1
    xp: int = 0
    coins: int = 100
    avatar: str = "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=100&h=100&fit=crop&crop=face"
    banner: str = "https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=600&h=200&fit=crop"
    custom_status: str = "🎮 Prêt à jouer !"
    bio: str = "Nouveau sur MetaChat"
    status: str = "online"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Server Models
class Channel(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    type: str  # text/voice
    server_id: PyObjectId
    position: int = 0
    unread_count: int = 0
    members_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Server(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    icon: str
    description: str = ""
    owner_id: PyObjectId
    members: List[PyObjectId] = []
    rating: float = 4.5
    member_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Message Models
class MessageReaction(BaseModel):
    emoji: str
    users: List[PyObjectId] = []
    count: int = 0

class MessageCreate(BaseModel):
    content: str

class Message(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    content: str
    author_id: PyObjectId
    channel_id: PyObjectId
    reactions: List[MessageReaction] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    edited_at: Optional[datetime] = None

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Marketplace Models
class Skin(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    description: str
    image: str
    rarity: str  # legendary/epic/rare/common
    price: float
    probability: str
    category: str = "avatar"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Chest(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    price: float
    image: str
    contents: str
    min_rarity: str = "common"
    max_rarity: str = "legendary"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Purchase Models
class SkinPurchase(BaseModel):
    skin_id: str

class ChestOpen(BaseModel):
    chest_id: str

class ReactionAdd(BaseModel):
    emoji: str

# Response Models
class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    level: int
    xp: int
    coins: int
    avatar: str
    banner: str
    custom_status: str
    bio: str
    status: str
    skins: List[dict] = []

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ServerResponse(BaseModel):
    id: str
    name: str
    icon: str
    rating: float
    member_count: int
    channels: List[dict] = []

class MessageResponse(BaseModel):
    id: str
    content: str
    author: dict
    timestamp: datetime
    reactions: List[dict] = []
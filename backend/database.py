from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from datetime import datetime
from bson import ObjectId

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient = None
    database = None

db = Database()

async def get_database():
    return db.database

async def connect_to_mongo():
    """Create database connection."""
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'metachat')
    
    logger.info(f"Connecting to MongoDB at {mongo_url}")
    db.client = AsyncIOMotorClient(mongo_url)
    db.database = db.client[db_name]
    
    # Initialize collections and indexes
    await create_indexes()
    await seed_initial_data()
    
    logger.info("Connected to MongoDB successfully")

async def close_mongo_connection():
    """Close database connection."""
    logger.info("Closing MongoDB connection")
    db.client.close()

async def create_indexes():
    """Create database indexes for performance."""
    try:
        # User indexes
        await db.database.users.create_index("email", unique=True)
        await db.database.users.create_index("username", unique=True)
        
        # Message indexes
        await db.database.messages.create_index([("channel_id", 1), ("created_at", -1)])
        
        # Server indexes  
        await db.database.servers.create_index("owner_id")
        await db.database.servers.create_index("name")
        
        # Channel indexes
        await db.database.channels.create_index("server_id")
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")

async def seed_initial_data():
    """Seed initial data if database is empty."""
    try:
        # Check if data exists
        user_count = await db.database.users.count_documents({})
        if user_count > 0:
            logger.info("Database already contains data, skipping seed")
            return

        logger.info("Seeding initial data...")

        # Create initial skins
        initial_skins = [
            {
                "_id": ObjectId(),
                "name": "Cyber Dragon",
                "description": "Un dragon cyberpunk ultra rare avec des effets lumineux",
                "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=200&h=200&fit=crop",
                "rarity": "legendary",
                "price": 299.99,
                "probability": "0.001%",
                "category": "avatar",
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Neon Samurai",
                "description": "Armure de samouraï avec effets néon",
                "image": "https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=200&h=200&fit=crop",
                "rarity": "epic",
                "price": 89.99,
                "probability": "0.5%",
                "category": "avatar",
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Pixel Art",
                "description": "Style rétro pixel art coloré",
                "image": "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=200&h=200&fit=crop",
                "rarity": "rare",
                "price": 24.99,
                "probability": "5%",
                "category": "avatar",
                "created_at": datetime.utcnow()
            }
        ]
        await db.database.skins.insert_many(initial_skins)

        # Create initial chests
        initial_chests = [
            {
                "_id": ObjectId(),
                "name": "Coffre Standard",
                "price": 0.99,
                "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=150&h=150&fit=crop",
                "contents": "Skins communs à épiques",
                "min_rarity": "common",
                "max_rarity": "epic",
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Coffre Épique",
                "price": 4.99,
                "image": "https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=150&h=150&fit=crop",
                "contents": "Skins épiques garantis + chance légendaire",
                "min_rarity": "epic",
                "max_rarity": "legendary",
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Coffre Légendaire",
                "price": 10.99,
                "image": "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=150&h=150&fit=crop",
                "contents": "Skin légendaire garanti",
                "min_rarity": "legendary",
                "max_rarity": "legendary",
                "created_at": datetime.utcnow()
            }
        ]
        await db.database.chests.insert_many(initial_chests)

        # Create initial servers
        gaming_server_id = ObjectId()
        creators_server_id = ObjectId()
        
        initial_servers = [
            {
                "_id": gaming_server_id,
                "name": "Gaming Zone",
                "icon": "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=50&h=50&fit=crop",
                "description": "Serveur communautaire pour gamers",
                "owner_id": ObjectId(),
                "members": [],
                "rating": 4.8,
                "member_count": 15420,
                "created_at": datetime.utcnow()
            },
            {
                "_id": creators_server_id,
                "name": "Créateurs FR",
                "icon": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=50&h=50&fit=crop",
                "description": "Communauté française des créateurs de contenu",
                "owner_id": ObjectId(),
                "members": [],
                "rating": 4.6,
                "member_count": 8930,
                "created_at": datetime.utcnow()
            }
        ]
        await db.database.servers.insert_many(initial_servers)

        # Create initial channels
        initial_channels = [
            # Gaming Zone channels
            {
                "_id": ObjectId(),
                "name": "général",
                "type": "text",
                "server_id": gaming_server_id,
                "position": 0,
                "unread_count": 5,
                "members_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "annonces",
                "type": "text",
                "server_id": gaming_server_id,
                "position": 1,
                "unread_count": 0,
                "members_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "gaming-chat",
                "type": "text",
                "server_id": gaming_server_id,
                "position": 2,
                "unread_count": 12,
                "members_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Salon Vocal",
                "type": "voice",
                "server_id": gaming_server_id,
                "position": 3,
                "unread_count": 0,
                "members_count": 8,
                "created_at": datetime.utcnow()
            },
            # Créateurs FR channels
            {
                "_id": ObjectId(),
                "name": "présentation",
                "type": "text",
                "server_id": creators_server_id,
                "position": 0,
                "unread_count": 2,
                "members_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "partage-contenu",
                "type": "text",
                "server_id": creators_server_id,
                "position": 1,
                "unread_count": 18,
                "members_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "discussions",
                "type": "text",
                "server_id": creators_server_id,
                "position": 2,
                "unread_count": 0,
                "members_count": 0,
                "created_at": datetime.utcnow()
            }
        ]
        await db.database.channels.insert_many(initial_channels)

        logger.info("Initial data seeded successfully")
        
    except Exception as e:
        logger.error(f"Error seeding initial data: {e}")
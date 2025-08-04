# MetaChat - Contrats API et Architecture Backend

## 🎯 Vue d'ensemble
Ce document définit les contrats API et l'architecture backend pour transformer l'interface MetaChat frontend (actuellement avec mock data) en une plateforme complète et fonctionnelle.

## 📊 Données Mock à Remplacer

### A. Données Utilisateur (mock.js - mockUser)
- Profil utilisateur avec avatar, bannière, niveau, XP, coins
- Collection de skins personnels avec rareté et valeur
- Statut en ligne et statut personnalisé

### B. Données Serveurs/Channels (mock.js - mockServers)
- Liste des serveurs avec ratings et nombre de membres
- Channels par serveur (texte/vocal) avec compteurs de messages non lus
- Métadonnées des serveurs (icônes, descriptions)

### C. Données Messages (mock.js - mockMessages)
- Messages de chat avec auteur, contenu, timestamp
- Système de réactions avec emojis et compteurs
- Badges de niveau et avatars des auteurs

### D. Données Marketplace (mock.js - mockSkins, mockChests)
- Catalogue de skins avec images, prix, rareté, probabilités
- Coffres avec prix et contenu
- Système de filtres et recherche

## 🔧 API Contracts à Implémenter

### 1. Authentication API
```
POST /api/auth/register
- Body: { username, email, password }
- Response: { user, token }

POST /api/auth/login  
- Body: { email, password }
- Response: { user, token }

GET /api/auth/me
- Headers: Authorization: Bearer <token>
- Response: { user }
```

### 2. Users API
```
GET /api/users/profile
- Response: { user_data, level, xp, coins, skins }

PUT /api/users/profile
- Body: { customStatus, bio, avatar, banner }
- Response: { success }

GET /api/users/:id/skins
- Response: { skins_collection }
```

### 3. Servers & Channels API  
```
GET /api/servers
- Response: { servers_list_with_channels }

GET /api/servers/:serverId/channels
- Response: { channels_list }

POST /api/servers/:serverId/join
- Response: { success }
```

### 4. Messages API (WebSocket + REST)
```
WebSocket: /ws/chat/:channelId
- Events: message_sent, message_received, user_typing, reactions

GET /api/messages/:channelId
- Query: limit, offset
- Response: { messages, pagination }

POST /api/messages/:channelId
- Body: { content }
- Response: { message }

POST /api/messages/:messageId/react
- Body: { emoji }
- Response: { success }
```

### 5. Marketplace API
```
GET /api/marketplace/skins
- Query: search, rarity, sort, page
- Response: { skins, pagination }

POST /api/marketplace/purchase
- Body: { skinId }
- Response: { success, new_balance }

GET /api/marketplace/chests
- Response: { available_chests }

POST /api/marketplace/open-chest
- Body: { chestId }
- Response: { obtained_skin, new_balance }
```

### 6. Economy API
```
GET /api/economy/balance
- Response: { coins, total_collection_value }

POST /api/economy/sell-skin
- Body: { skinId, price }
- Response: { success, listing_id }
```

## 🗄️ Modèles de Base de Données

### User Model
```python
{
  "_id": ObjectId,
  "username": str,
  "email": str,
  "password_hash": str,
  "level": int,
  "xp": int,
  "coins": int,
  "avatar": str,
  "banner": str,
  "custom_status": str,
  "status": str, # online/idle/offline
  "created_at": datetime,
  "last_active": datetime
}
```

### Server Model
```python
{
  "_id": ObjectId,
  "name": str,
  "icon": str,
  "description": str,
  "owner_id": ObjectId,
  "members": [ObjectId],
  "channels": [ObjectId],
  "rating": float,
  "created_at": datetime
}
```

### Channel Model  
```python
{
  "_id": ObjectId,
  "name": str,
  "type": str, # text/voice
  "server_id": ObjectId,
  "position": int,
  "created_at": datetime
}
```

### Message Model
```python
{
  "_id": ObjectId,
  "content": str,
  "author_id": ObjectId,
  "channel_id": ObjectId,
  "reactions": [{"emoji": str, "users": [ObjectId], "count": int}],
  "created_at": datetime,
  "edited_at": datetime
}
```

### Skin Model
```python
{
  "_id": ObjectId,
  "name": str,
  "description": str,
  "image": str,
  "rarity": str, # legendary/epic/rare/common
  "price": float,
  "probability": str,
  "category": str,
  "created_at": datetime
}
```

### UserSkin Model (Collection)
```python
{
  "_id": ObjectId,
  "user_id": ObjectId,
  "skin_id": ObjectId,
  "obtained_at": datetime,
  "equipped": bool
}
```

### Chest Model
```python
{
  "_id": ObjectId,
  "name": str,
  "price": float,
  "image": str,
  "contents": str,
  "min_rarity": str,
  "max_rarity": str
}
```

## 🔄 Intégration Frontend-Backend

### Phase 1: Remplacement des Mock Data
1. **Supprimer les imports mock** dans les composants React
2. **Ajouter les appels API axios** avec le backend URL
3. **Implémenter la gestion d'état** avec Context/useState pour les données utilisateur
4. **Ajouter la gestion d'erreurs** et loading states

### Phase 2: WebSocket pour le Chat Temps Réel
1. **Connexion WebSocket** dans ChatArea component
2. **Gestion des événements** messages, réactions, typing indicators
3. **Synchronisation automatique** des messages entre utilisateurs

### Phase 3: Authentification
1. **Context d'authentification** React
2. **Protection des routes** avec redirections
3. **Gestion du token** dans localStorage/cookies
4. **Refresh token** automatique

### Phase 4: Fonctionnalités Avancées
1. **Upload de fichiers** (avatars, bannières, images)
2. **Notifications push** pour nouveaux messages
3. **Recherche globale** dans les messages et skins
4. **Système de cache** pour optimiser les performances

## 🚀 Ordre d'Implémentation Backend

1. **Setup FastAPI + MongoDB** avec models de base
2. **Authentification JWT** complet
3. **CRUD utilisateurs** et profils
4. **Système de messages** avec WebSocket
5. **Marketplace et économie** 
6. **Intégration frontend** par phases
7. **Tests et optimisations**

## 📋 Points d'Attention

- **Sécurité**: Validation des données, rate limiting, CORS
- **Performance**: Indexing MongoDB, pagination, cache
- **Scalabilité**: Structure WebSocket, gestion concurrent users
- **UX**: Loading states, error handling, offline support

Ce contrat servira de guide pour une implémentation structurée et sans bugs du backend MetaChat.
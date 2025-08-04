// Mock data for MetaChat MVP
export const mockUser = {
  id: 1,
  username: "GamerPro2024",
  discriminator: "#1337",
  avatar: "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=100&h=100&fit=crop&crop=face",
  banner: "https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=600&h=200&fit=crop",
  status: "online",
  customStatus: "🎮 En train de jouer à Valorant",
  level: 25,
  xp: 8750,
  coins: 1250,
  skins: [
    { id: 1, name: "Dragon Fire", rarity: "legendary", value: 150.99 },
    { id: 2, name: "Neon Glow", rarity: "epic", value: 45.99 },
    { id: 3, name: "Crystal Ice", rarity: "rare", value: 12.99 }
  ]
};

export const mockServers = [
  {
    id: 1,
    name: "Gaming Zone",
    icon: "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=50&h=50&fit=crop",
    rating: 4.8,
    memberCount: 15420,
    channels: [
      { id: 1, name: "général", type: "text", unread: 5 },
      { id: 2, name: "annonces", type: "text", unread: 0 },
      { id: 3, name: "gaming-chat", type: "text", unread: 12 },
      { id: 4, name: "Salon Vocal", type: "voice", members: 8 }
    ]
  },
  {
    id: 2,
    name: "Créateurs FR",
    icon: "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=50&h=50&fit=crop",
    rating: 4.6,
    memberCount: 8930,
    channels: [
      { id: 5, name: "présentation", type: "text", unread: 2 },
      { id: 6, name: "partage-contenu", type: "text", unread: 18 },
      { id: 7, name: "discussions", type: "text", unread: 0 }
    ]
  }
];

export const mockMessages = [
  {
    id: 1,
    author: {
      username: "SkillMaster",
      avatar: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=40&h=40&fit=crop&crop=face",
      level: 18
    },
    content: "Quelqu'un pour une partie de Valorant ? 🎮",
    timestamp: "2024-07-15T14:30:00Z",
    reactions: [
      { emoji: "🎮", count: 3 },
      { emoji: "🔥", count: 1 }
    ]
  },
  {
    id: 2,
    author: {
      username: "ProGamer_X",
      avatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=40&h=40&fit=crop&crop=face",
      level: 32
    },
    content: "J'ai eu un skin légendaire dans mon dernier coffre ! 🎉",
    timestamp: "2024-07-15T14:25:00Z",
    reactions: [
      { emoji: "🎉", count: 8 },
      { emoji: "😍", count: 5 },
      { emoji: "🔥", count: 12 }
    ]
  },
  {
    id: 3,
    author: {
      username: "StreamerPro",
      avatar: "https://images.unsplash.com/photo-1494790108755-2616b612b786?w=40&h=40&fit=crop&crop=face",
      level: 45
    },
    content: "Live dans 10 min sur Twitch ! Venez voir mes nouveaux skins ✨",
    timestamp: "2024-07-15T14:20:00Z",
    reactions: [
      { emoji: "📺", count: 6 },
      { emoji: "✨", count: 4 }
    ]
  }
];

export const mockSkins = [
  {
    id: 1,
    name: "Cyber Dragon",
    rarity: "legendary",
    price: 299.99,
    image: "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=200&h=200&fit=crop",
    description: "Un dragon cyberpunk ultra rare avec des effets lumineux",
    probability: "0.001%"
  },
  {
    id: 2,
    name: "Neon Samurai",
    rarity: "epic",
    price: 89.99,
    image: "https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=200&h=200&fit=crop",
    description: "Armure de samouraï avec effets néon",
    probability: "0.5%"
  },
  {
    id: 3,
    name: "Pixel Art",
    rarity: "rare",
    price: 24.99,
    image: "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=200&h=200&fit=crop",
    description: "Style rétro pixel art coloré",
    probability: "5%"
  }
];

export const mockChests = [
  {
    id: 1,
    name: "Coffre Standard",
    price: 0.99,
    image: "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=150&h=150&fit=crop",
    contents: "Skins communs à épiques"
  },
  {
    id: 2,
    name: "Coffre Épique",
    price: 4.99,
    image: "https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=150&h=150&fit=crop",
    contents: "Skins épiques garantis + chance légendaire"
  },
  {
    id: 3,
    name: "Coffre Légendaire",
    price: 10.99,
    image: "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=150&h=150&fit=crop",
    contents: "Skin légendaire garanti"
  }
];

export const mockNotifications = [
  {
    id: 1,
    type: "message",
    title: "Nouveau message",
    content: "SkillMaster vous a envoyé un message privé",
    timestamp: "2024-07-15T14:35:00Z",
    unread: true
  },
  {
    id: 2,
    type: "skin",
    title: "Nouveau skin débloqué !",
    content: "Vous avez obtenu le skin 'Cyber Dragon'",
    timestamp: "2024-07-15T13:20:00Z",
    unread: true
  },
  {
    id: 3,
    type: "server",
    title: "Invitation serveur",
    content: "Vous avez été invité à rejoindre 'Pro Gamers'",
    timestamp: "2024-07-15T12:45:00Z",
    unread: false
  }
];
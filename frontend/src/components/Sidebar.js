import React, { useState } from 'react';
import { Avatar, AvatarImage, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { ScrollArea } from './ui/scroll-area';
import { 
  MessageCircle, 
  User, 
  Store, 
  Hash, 
  Volume2, 
  Crown,
  Star,
  Users,
  Settings,
  Bell
} from 'lucide-react';

const Sidebar = ({ 
  user, 
  servers, 
  activeServer, 
  activeChannel, 
  onServerSelect, 
  onChannelSelect, 
  onViewChange, 
  activeView 
}) => {
  const [collapsed, setCollapsed] = useState(false);

  const getChannelIcon = (type) => {
    return type === 'voice' ? Volume2 : Hash;
  };

  const getRarityColor = (rarity) => {
    switch (rarity) {
      case 'legendary': return 'bg-gradient-to-r from-yellow-400 to-orange-500';
      case 'epic': return 'bg-gradient-to-r from-purple-500 to-pink-500';
      case 'rare': return 'bg-gradient-to-r from-blue-500 to-cyan-500';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className={`bg-gray-800 border-r border-gray-700 flex flex-col transition-all duration-300 ${collapsed ? 'w-16' : 'w-80'}`}>
      {/* Header avec profil utilisateur */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center space-x-3">
          <Avatar className="h-10 w-10 border-2 border-indigo-400">
            <AvatarImage src={user.avatar} alt={user.username} />
            <AvatarFallback className="bg-indigo-600 text-white">
              {user.username.charAt(0)}
            </AvatarFallback>
          </Avatar>
          {!collapsed && (
            <div className="flex-1 min-w-0">
              <div className="flex items-center space-x-2">
                <h3 className="text-sm font-semibold text-white truncate">
                  {user.username}
                </h3>
                <Badge variant="outline" className="text-xs bg-indigo-600 text-white">
                  Lv.{user.level}
                </Badge>
              </div>
              <p className="text-xs text-gray-400 truncate">{user.customStatus}</p>
              <div className="flex items-center space-x-2 mt-1">
                <div className="text-xs text-yellow-400 flex items-center">
                  <Crown className="h-3 w-3 mr-1" />
                  {user.coins}
                </div>
                <div className={`h-2 w-2 rounded-full ${
                  user.status === 'online' ? 'bg-green-400' : 
                  user.status === 'idle' ? 'bg-yellow-400' : 'bg-gray-400'
                }`} />
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Navigation principale */}
      <div className="p-2 border-b border-gray-700">
        <div className="flex flex-col space-y-1">
          <Button
            variant={activeView === 'chat' ? 'secondary' : 'ghost'}
            className={`justify-start text-left ${collapsed ? 'px-2' : 'px-3'}`}
            onClick={() => onViewChange('chat')}
          >
            <MessageCircle className="h-4 w-4" />
            {!collapsed && <span className="ml-2">Chat</span>}
          </Button>
          
          <Button
            variant={activeView === 'profile' ? 'secondary' : 'ghost'}
            className={`justify-start text-left ${collapsed ? 'px-2' : 'px-3'}`}
            onClick={() => onViewChange('profile')}
          >
            <User className="h-4 w-4" />
            {!collapsed && <span className="ml-2">Profil</span>}
          </Button>
          
          <Button
            variant={activeView === 'marketplace' ? 'secondary' : 'ghost'}
            className={`justify-start text-left ${collapsed ? 'px-2' : 'px-3'}`}
            onClick={() => onViewChange('marketplace')}
          >
            <Store className="h-4 w-4" />
            {!collapsed && <span className="ml-2">Marketplace</span>}
          </Button>
        </div>
      </div>

      {/* Liste des serveurs */}
      {activeView === 'chat' && (
        <ScrollArea className="flex-1 px-2 py-2">
          <div className="space-y-2">
            <div className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-2 mb-2">
              {!collapsed ? 'Serveurs' : 'S'}
            </div>
            
            {servers.map((server) => (
              <div key={server.id} className="space-y-1">
                <Button
                  variant={activeServer.id === server.id ? 'secondary' : 'ghost'}
                  className={`w-full justify-start text-left p-2 ${collapsed ? 'px-2' : ''}`}
                  onClick={() => onServerSelect(server)}
                >
                  <Avatar className="h-8 w-8">
                    <AvatarImage src={server.icon} alt={server.name} />
                    <AvatarFallback className="bg-indigo-600 text-white text-xs">
                      {server.name.charAt(0)}
                    </AvatarFallback>
                  </Avatar>
                  {!collapsed && (
                    <div className="ml-2 flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium truncate">{server.name}</span>
                        <div className="flex items-center text-xs text-yellow-400">
                          <Star className="h-3 w-3 mr-1 fill-current" />
                          {server.rating}
                        </div>
                      </div>
                      <div className="flex items-center text-xs text-gray-400">
                        <Users className="h-3 w-3 mr-1" />
                        {server.memberCount.toLocaleString()} membres
                      </div>
                    </div>
                  )}
                </Button>

                {/* Channels pour le serveur actif */}
                {activeServer.id === server.id && !collapsed && (
                  <div className="ml-4 space-y-1">
                    {server.channels.map((channel) => {
                      const IconComponent = getChannelIcon(channel.type);
                      return (
                        <Button
                          key={channel.id}
                          variant={activeChannel.id === channel.id ? 'secondary' : 'ghost'}
                          className="w-full justify-start text-left p-2 h-auto"
                          onClick={() => onChannelSelect(channel)}
                        >
                          <IconComponent className="h-4 w-4 text-gray-400" />
                          <span className="ml-2 text-sm truncate flex-1">{channel.name}</span>
                          {channel.unread > 0 && (
                            <Badge variant="destructive" className="text-xs h-5 min-w-5 px-1">
                              {channel.unread}
                            </Badge>
                          )}
                          {channel.type === 'voice' && channel.members > 0 && (
                            <Badge variant="outline" className="text-xs h-5 px-1 bg-green-600 text-white">
                              {channel.members}
                            </Badge>
                          )}
                        </Button>
                      );
                    })}
                  </div>
                )}
              </div>
            ))}
          </div>
        </ScrollArea>
      )}

      {/* Footer avec boutons d'action */}
      <div className="p-2 border-t border-gray-700">
        <div className="flex items-center space-x-2">
          <Button 
            variant="ghost" 
            size="sm"
            className="flex-1"
            onClick={() => setCollapsed(!collapsed)}
          >
            <Settings className="h-4 w-4" />
            {!collapsed && <span className="ml-2">Paramètres</span>}
          </Button>
          
          {!collapsed && (
            <Button variant="ghost" size="sm" className="relative">
              <Bell className="h-4 w-4" />
              <div className="absolute -top-1 -right-1 h-3 w-3 bg-red-500 rounded-full" />
            </Button>
          )}
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
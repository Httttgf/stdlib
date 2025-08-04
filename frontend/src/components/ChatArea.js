import React, { useState, useRef, useEffect } from 'react';
import { Avatar, AvatarImage, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Card } from './ui/card';
import { useToast } from '../hooks/use-toast';
import { 
  Send, 
  Plus, 
  Smile, 
  Gift, 
  Hash, 
  Volume2, 
  Users,
  Star,
  Sparkles,
  Crown,
  Zap
} from 'lucide-react';
import { mockMessages } from './mock';

const ChatArea = ({ channel, server, user }) => {
  const [messages, setMessages] = useState(mockMessages);
  const [newMessage, setNewMessage] = useState('');
  const messagesEndRef = useRef(null);
  const { toast } = useToast();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = () => {
    if (!newMessage.trim()) return;

    const message = {
      id: messages.length + 1,
      author: {
        username: user.username,
        avatar: user.avatar,
        level: user.level
      },
      content: newMessage,
      timestamp: new Date().toISOString(),
      reactions: []
    };

    setMessages([...messages, message]);
    setNewMessage('');
    
    toast({
      title: "Message envoyé !",
      description: "Votre message a été publié dans le canal.",
    });
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString('fr-FR', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const handleReaction = (messageId, emoji) => {
    setMessages(messages.map(msg => {
      if (msg.id === messageId) {
        const existingReaction = msg.reactions.find(r => r.emoji === emoji);
        if (existingReaction) {
          return {
            ...msg,
            reactions: msg.reactions.map(r => 
              r.emoji === emoji ? { ...r, count: r.count + 1 } : r
            )
          };
        } else {
          return {
            ...msg,
            reactions: [...msg.reactions, { emoji, count: 1 }]
          };
        }
      }
      return msg;
    }));

    toast({
      title: "Réaction ajoutée !",
      description: `Vous avez réagi avec ${emoji}`,
    });
  };

  const getLevelBadgeColor = (level) => {
    if (level >= 40) return 'bg-gradient-to-r from-yellow-400 to-orange-500';
    if (level >= 25) return 'bg-gradient-to-r from-purple-500 to-pink-500';
    if (level >= 10) return 'bg-gradient-to-r from-blue-500 to-cyan-500';
    return 'bg-gray-500';
  };

  return (
    <div className="flex flex-col h-full bg-gray-900">
      {/* En-tête du canal */}
      <div className="bg-gray-800 border-b border-gray-700 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {channel.type === 'voice' ? (
              <Volume2 className="h-5 w-5 text-green-400" />
            ) : (
              <Hash className="h-5 w-5 text-gray-400" />
            )}
            <div>
              <h2 className="text-lg font-semibold text-white">{channel.name}</h2>
              <p className="text-sm text-gray-400">{server.name}</p>
            </div>
            {channel.type === 'voice' && channel.members > 0 && (
              <Badge className="bg-green-600 text-white">
                <Users className="h-3 w-3 mr-1" />
                {channel.members} connectés
              </Badge>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            <Badge className="bg-yellow-600 text-white flex items-center">
              <Star className="h-3 w-3 mr-1 fill-current" />
              {server.rating}/5
            </Badge>
            <Badge variant="outline" className="text-gray-300">
              <Users className="h-3 w-3 mr-1" />
              {server.memberCount.toLocaleString()}
            </Badge>
          </div>
        </div>
      </div>

      {/* Zone des messages */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          {messages.map((message) => (
            <Card key={message.id} className="bg-gray-800 border-gray-700 p-4 hover:bg-gray-750 transition-colors">
              <div className="flex items-start space-x-3">
                <Avatar className="h-10 w-10 border-2 border-gray-600">
                  <AvatarImage src={message.author.avatar} alt={message.author.username} />
                  <AvatarFallback className="bg-indigo-600 text-white">
                    {message.author.username.charAt(0)}
                  </AvatarFallback>
                </Avatar>
                
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-1">
                    <h4 className="text-sm font-semibold text-white">
                      {message.author.username}
                    </h4>
                    <Badge 
                      className={`text-xs text-white ${getLevelBadgeColor(message.author.level)}`}
                    >
                      <Crown className="h-3 w-3 mr-1" />
                      Nv.{message.author.level}
                    </Badge>
                    <span className="text-xs text-gray-400">
                      {formatTime(message.timestamp)}
                    </span>
                  </div>
                  
                  <p className="text-gray-200 text-sm leading-relaxed">
                    {message.content}
                  </p>
                  
                  {/* Réactions */}
                  {message.reactions && message.reactions.length > 0 && (
                    <div className="flex items-center space-x-2 mt-2">
                      {message.reactions.map((reaction, index) => (
                        <Button
                          key={index}
                          variant="outline"
                          size="sm"
                          className="h-7 px-2 bg-gray-700 border-gray-600 hover:bg-gray-600 text-xs"
                          onClick={() => handleReaction(message.id, reaction.emoji)}
                        >
                          <span className="mr-1">{reaction.emoji}</span>
                          <span>{reaction.count}</span>
                        </Button>
                      ))}
                      
                      {/* Boutons de réaction rapide */}
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-7 w-7 p-0 text-gray-400 hover:text-white"
                        onClick={() => handleReaction(message.id, '🎮')}
                      >
                        🎮
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-7 w-7 p-0 text-gray-400 hover:text-white"
                        onClick={() => handleReaction(message.id, '🔥')}
                      >
                        🔥
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-7 w-7 p-0 text-gray-400 hover:text-white"
                        onClick={() => handleReaction(message.id, '⭐')}
                      >
                        ⭐
                      </Button>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          ))}
          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Zone de saisie */}
      <div className="bg-gray-800 border-t border-gray-700 p-4">
        <div className="flex items-end space-x-2">
          <div className="flex-1">
            <div className="relative">
              <Input
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={`Envoyer un message dans #${channel.name}...`}
                className="bg-gray-700 border-gray-600 text-white placeholder-gray-400 pr-20"
              />
              <div className="absolute right-2 top-1/2 transform -translate-y-1/2 flex items-center space-x-1">
                <Button
                  variant="ghost"
                  size="sm"
                  className="h-8 w-8 p-0 text-gray-400 hover:text-white"
                >
                  <Smile className="h-4 w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  className="h-8 w-8 p-0 text-gray-400 hover:text-white"
                >
                  <Gift className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
          
          <Button
            onClick={handleSendMessage}
            disabled={!newMessage.trim()}
            className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 h-10"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
        
        {/* Indicateurs de frappe (mock) */}
        <div className="mt-2 text-xs text-gray-400 h-4">
          <span className="animate-pulse">
            <Sparkles className="inline h-3 w-3 mr-1" />
            IA en train de modérer les messages...
          </span>
        </div>
      </div>
    </div>
  );
};

export default ChatArea;
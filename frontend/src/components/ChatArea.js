import React, { useState, useRef, useEffect } from 'react';
import { Avatar, AvatarImage, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Card } from './ui/card';
import { useToast } from '../hooks/use-toast';
import { useAuth } from '../contexts/AuthContext';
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
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ChatArea = ({ channel, server, user }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef(null);
  const { toast } = useToast();
  const { refreshUser } = useAuth();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load messages when channel changes
  useEffect(() => {
    const loadMessages = async () => {
      if (!channel?.id) return;
      
      setLoading(true);
      try {
        const response = await axios.get(`${API}/messages/${channel.id}`);
        setMessages(response.data || []);
      } catch (error) {
        console.error('Failed to load messages:', error);
        toast({
          title: "Erreur",
          description: "Impossible de charger les messages.",
          variant: "destructive"
        });
      } finally {
        setLoading(false);
      }
    };

    loadMessages();
  }, [channel?.id]);

  const handleSendMessage = async () => {
    if (!newMessage.trim() || sending) return;

    setSending(true);
    try {
      const response = await axios.post(`${API}/messages/${channel.id}`, {
        content: newMessage
      });

      // Add new message to the list
      setMessages(prevMessages => [...prevMessages, response.data]);
      setNewMessage('');
      
      // Refresh user data to update XP/level
      refreshUser();
      
      toast({
        title: "Message envoyé !",
        description: "Votre message a été publié dans le canal.",
      });
    } catch (error) {
      console.error('Failed to send message:', error);
      toast({
        title: "Erreur",
        description: "Impossible d'envoyer le message.",
        variant: "destructive"
      });
    } finally {
      setSending(false);
    }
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

  const handleReaction = async (messageId, emoji) => {
    try {
      await axios.post(`${API}/messages/${messageId}/react`, {
        emoji
      });

      // Update the message reactions locally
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
    } catch (error) {
      console.error('Failed to add reaction:', error);
      toast({
        title: "Erreur",
        description: "Impossible d'ajouter la réaction.",
        variant: "destructive"
      });
    }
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
              {server.member_count?.toLocaleString()}
            </Badge>
          </div>
        </div>
      </div>

      {/* Zone des messages */}
      <ScrollArea className="flex-1 p-4">
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center text-gray-400">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto mb-2"></div>
              <p>Chargement des messages...</p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.length === 0 ? (
              <div className="text-center text-gray-400 py-8">
                <Hash className="h-16 w-16 mx-auto mb-4 opacity-50" />
                <p className="text-lg">Aucun message dans ce canal</p>
                <p className="text-sm">Soyez le premier à démarrer la conversation !</p>
              </div>
            ) : (
              messages.map((message) => (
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
              ))
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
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
                disabled={sending}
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
            disabled={!newMessage.trim() || sending}
            className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 h-10"
          >
            {sending ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
            ) : (
              <Send className="h-4 w-4" />
            )}
          </Button>
        </div>
        
        {/* Indicateurs de frappe (placeholder) */}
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
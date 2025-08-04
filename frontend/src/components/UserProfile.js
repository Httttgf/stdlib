import React, { useState } from 'react';
import { Avatar, AvatarImage, AvatarFallback } from './ui/avatar';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { ScrollArea } from './ui/scroll-area';
import { Input } from './ui/input';
import { Textarea } from './ui/textarea';
import { useToast } from '../hooks/use-toast';
import { 
  Crown, 
  Star, 
  Trophy, 
  Coins, 
  Edit3, 
  Save, 
  Camera,
  Sparkles,
  TrendingUp,
  Award,
  Gift,
  Zap
} from 'lucide-react';

const UserProfile = ({ user }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedProfile, setEditedProfile] = useState({
    customStatus: user.customStatus,
    bio: "Gamer passionné et collectionneur de skins rares. Toujours prêt pour une partie !"
  });
  const { toast } = useToast();

  const handleSave = () => {
    setIsEditing(false);
    toast({
      title: "Profil mis à jour !",
      description: "Vos modifications ont été sauvegardées.",
    });
  };

  const getRarityColor = (rarity) => {
    switch (rarity) {
      case 'legendary': return 'from-yellow-400 to-orange-500';
      case 'epic': return 'from-purple-500 to-pink-500';
      case 'rare': return 'from-blue-500 to-cyan-500';
      default: return 'from-gray-500 to-gray-600';
    }
  };

  const getRarityText = (rarity) => {
    switch (rarity) {
      case 'legendary': return 'Légendaire';
      case 'epic': return 'Épique';
      case 'rare': return 'Rare';
      default: return 'Commun';
    }
  };

  const xpToNext = 10000 - (user.xp % 10000);
  const xpProgress = ((user.xp % 10000) / 10000) * 100;

  return (
    <div className="h-full bg-gray-900 overflow-hidden">
      <ScrollArea className="h-full">
        <div className="relative">
          {/* Bannière de profil */}
          <div 
            className="h-48 bg-cover bg-center relative"
            style={{ 
              backgroundImage: `linear-gradient(rgba(0,0,0,0.4), rgba(0,0,0,0.6)), url(${user.banner})`
            }}
          >
            <div className="absolute inset-0 bg-gradient-to-t from-gray-900 via-transparent to-transparent" />
            <Button 
              variant="secondary" 
              size="sm"
              className="absolute top-4 right-4 bg-black/50 hover:bg-black/70 text-white"
            >
              <Camera className="h-4 w-4 mr-2" />
              Changer la bannière
            </Button>
          </div>

          {/* Section profil */}
          <div className="px-6 pb-6">
            <div className="flex flex-col md:flex-row items-start md:items-end -mt-16 mb-6">
              <div className="relative mb-4 md:mb-0">
                <Avatar className="h-32 w-32 border-4 border-gray-800 bg-gray-800">
                  <AvatarImage src={user.avatar} alt={user.username} />
                  <AvatarFallback className="text-4xl bg-indigo-600 text-white">
                    {user.username.charAt(0)}
                  </AvatarFallback>
                </Avatar>
                <Button 
                  size="sm"
                  className="absolute bottom-0 right-0 h-8 w-8 p-0 rounded-full bg-indigo-600 hover:bg-indigo-700"
                >
                  <Camera className="h-4 w-4" />
                </Button>
              </div>

              <div className="flex-1 md:ml-6">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between">
                  <div className="mb-4 md:mb-0">
                    <div className="flex items-center space-x-3 mb-2">
                      <h1 className="text-3xl font-bold text-white">{user.username}</h1>
                      <Badge className="bg-gradient-to-r from-yellow-400 to-orange-500 text-black font-semibold">
                        <Crown className="h-4 w-4 mr-1" />
                        Niveau {user.level}
                      </Badge>
                    </div>
                    
                    {isEditing ? (
                      <Input
                        value={editedProfile.customStatus}
                        onChange={(e) => setEditedProfile({
                          ...editedProfile,
                          customStatus: e.target.value
                        })}
                        className="bg-gray-700 border-gray-600 text-white w-full md:w-96"
                        placeholder="Votre statut personnalisé..."
                      />
                    ) : (
                      <p className="text-gray-300 text-lg">{user.customStatus}</p>
                    )}
                  </div>

                  <Button
                    onClick={() => isEditing ? handleSave() : setIsEditing(true)}
                    className="bg-indigo-600 hover:bg-indigo-700 self-start md:self-auto"
                  >
                    {isEditing ? (
                      <>
                        <Save className="h-4 w-4 mr-2" />
                        Sauvegarder
                      </>
                    ) : (
                      <>
                        <Edit3 className="h-4 w-4 mr-2" />
                        Modifier
                      </>
                    )}
                  </Button>
                </div>
              </div>
            </div>

            <Tabs defaultValue="overview" className="space-y-6">
              <TabsList className="grid w-full grid-cols-4 lg:w-fit bg-gray-800 border-gray-700">
                <TabsTrigger value="overview" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  Vue d'ensemble
                </TabsTrigger>
                <TabsTrigger value="skins" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  Collection
                </TabsTrigger>
                <TabsTrigger value="stats" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  Statistiques
                </TabsTrigger>
                <TabsTrigger value="settings" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  Paramètres
                </TabsTrigger>
              </TabsList>

              <TabsContent value="overview" className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {/* Progression XP */}
                  <Card className="bg-gray-800 border-gray-700">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-white flex items-center">
                        <TrendingUp className="h-5 w-5 mr-2 text-green-400" />
                        Progression
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-300">Niveau {user.level}</span>
                        <span className="text-gray-300">Niveau {user.level + 1}</span>
                      </div>
                      <Progress 
                        value={xpProgress} 
                        className="h-3 bg-gray-700"
                      />
                      <div className="text-center text-sm text-gray-400">
                        {xpToNext} XP pour le prochain niveau
                      </div>
                    </CardContent>
                  </Card>

                  {/* Statistiques de richesse */}
                  <Card className="bg-gray-800 border-gray-700">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-white flex items-center">
                        <Coins className="h-5 w-5 mr-2 text-yellow-400" />
                        Économie
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-gray-300">Coins</span>
                        <Badge className="bg-yellow-600 text-white">
                          <Crown className="h-3 w-3 mr-1" />
                          {user.coins.toLocaleString()}
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-gray-300">Valeur collection</span>
                        <Badge className="bg-green-600 text-white">
                          <Sparkles className="h-3 w-3 mr-1" />
                          {user.skins.reduce((sum, skin) => sum + skin.value, 0).toFixed(2)}€
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-gray-300">Skins possédés</span>
                        <Badge className="bg-purple-600 text-white">
                          <Gift className="h-3 w-3 mr-1" />
                          {user.skins.length}
                        </Badge>
                      </div>
                    </CardContent>
                  </Card>

                  {/* Réalisations */}
                  <Card className="bg-gray-800 border-gray-700">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-white flex items-center">
                        <Trophy className="h-5 w-5 mr-2 text-yellow-400" />
                        Réalisations
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2">
                      <Badge className="w-full justify-start bg-gradient-to-r from-yellow-400 to-orange-500 text-black">
                        <Crown className="h-4 w-4 mr-2" />
                        Collectionneur Légendaire
                      </Badge>
                      <Badge className="w-full justify-start bg-gradient-to-r from-purple-500 to-pink-500 text-white">
                        <Zap className="h-4 w-4 mr-2" />
                        Maître du Chat
                      </Badge>
                      <Badge className="w-full justify-start bg-gradient-to-r from-blue-500 to-cyan-500 text-white">
                        <Award className="h-4 w-4 mr-2" />
                        Vétéran MetaChat
                      </Badge>
                    </CardContent>
                  </Card>
                </div>

                {/* Bio */}
                <Card className="bg-gray-800 border-gray-700">
                  <CardHeader>
                    <CardTitle className="text-white">À propos</CardTitle>
                  </CardHeader>
                  <CardContent>
                    {isEditing ? (
                      <Textarea
                        value={editedProfile.bio}
                        onChange={(e) => setEditedProfile({
                          ...editedProfile,
                          bio: e.target.value
                        })}
                        className="bg-gray-700 border-gray-600 text-white resize-none"
                        rows={3}
                        placeholder="Parlez-nous de vous..."
                      />
                    ) : (
                      <p className="text-gray-300">{editedProfile.bio}</p>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="skins" className="space-y-6">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {user.skins.map((skin) => (
                    <Card key={skin.id} className="bg-gray-800 border-gray-700 overflow-hidden hover:border-gray-600 transition-colors">
                      <div className={`h-2 bg-gradient-to-r ${getRarityColor(skin.rarity)}`} />
                      <CardContent className="p-4">
                        <div className="text-center space-y-3">
                          <div className="text-lg font-semibold text-white">{skin.name}</div>
                          <Badge className={`bg-gradient-to-r ${getRarityColor(skin.rarity)} text-white`}>
                            <Sparkles className="h-3 w-3 mr-1" />
                            {getRarityText(skin.rarity)}
                          </Badge>
                          <div className="text-2xl font-bold text-green-400">
                            {skin.value.toFixed(2)}€
                          </div>
                          <Button variant="outline" size="sm" className="w-full border-gray-600 hover:bg-gray-700">
                            <Star className="h-4 w-4 mr-2" />
                            Équiper
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>

              <TabsContent value="stats" className="space-y-6">
                <div className="text-center py-12">
                  <Trophy className="h-16 w-16 text-gray-500 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-white mb-2">Statistiques détaillées</h3>
                  <p className="text-gray-400">Cette section sera bientôt disponible avec vos statistiques complètes.</p>
                </div>
              </TabsContent>

              <TabsContent value="settings" className="space-y-6">
                <div className="text-center py-12">
                  <span className="text-4xl mb-4 block">⚙️</span>
                  <h3 className="text-xl font-semibold text-white mb-2">Paramètres de profil</h3>
                  <p className="text-gray-400">Options de confidentialité et personnalisation avancées à venir.</p>
                </div>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </ScrollArea>
    </div>
  );
};

export default UserProfile;
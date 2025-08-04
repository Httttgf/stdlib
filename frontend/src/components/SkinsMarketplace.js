import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Input } from './ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { ScrollArea } from './ui/scroll-area';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Progress } from './ui/progress';
import { useToast } from '../hooks/use-toast';
import { 
  ShoppingCart, 
  Sparkles, 
  TrendingUp, 
  Crown, 
  Star,
  Gift,
  Zap,
  Package,
  DollarSign,
  Filter,
  Search,
  Eye,
  Heart
} from 'lucide-react';
import { mockSkins, mockChests } from './mock';

const SkinsMarketplace = ({ user }) => {
  const [selectedTab, setSelectedTab] = useState('marketplace');
  const [searchQuery, setSearchQuery] = useState('');
  const [rarityFilter, setRarityFilter] = useState('all');
  const [sortBy, setSortBy] = useState('price-asc');
  const [selectedSkin, setSelectedSkin] = useState(null);
  const [isOpening, setIsOpening] = useState(false);
  const [openingProgress, setOpeningProgress] = useState(0);
  const { toast } = useToast();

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

  const filteredSkins = mockSkins
    .filter(skin => 
      skin.name.toLowerCase().includes(searchQuery.toLowerCase()) &&
      (rarityFilter === 'all' || skin.rarity === rarityFilter)
    )
    .sort((a, b) => {
      switch (sortBy) {
        case 'price-asc': return a.price - b.price;
        case 'price-desc': return b.price - a.price;
        case 'name': return a.name.localeCompare(b.name);
        case 'rarity': 
          const rarityOrder = { legendary: 4, epic: 3, rare: 2, common: 1 };
          return rarityOrder[b.rarity] - rarityOrder[a.rarity];
        default: return 0;
      }
    });

  const handleBuySkin = (skin) => {
    if (user.coins >= skin.price * 100) { // Convertir euros en coins
      toast({
        title: "Achat réussi !",
        description: `Vous avez acheté le skin "${skin.name}" pour ${skin.price}€`,
      });
    } else {
      toast({
        title: "Coins insuffisants",
        description: "Vous n'avez pas assez de coins pour cet achat.",
        variant: "destructive"
      });
    }
  };

  const handleOpenChest = (chest) => {
    setIsOpening(true);
    setOpeningProgress(0);
    
    // Animation d'ouverture du coffre
    const interval = setInterval(() => {
      setOpeningProgress(prev => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsOpening(false);
          
          // Simulation de l'obtention d'un skin aléatoire
          const randomSkin = mockSkins[Math.floor(Math.random() * mockSkins.length)];
          toast({
            title: "🎉 Coffre ouvert !",
            description: `Vous avez obtenu le skin "${randomSkin.name}" (${getRarityText(randomSkin.rarity)}) !`,
          });
          return 0;
        }
        return prev + 5;
      });
    }, 50);
  };

  return (
    <div className="h-full bg-gray-900 overflow-hidden">
      <ScrollArea className="h-full">
        <div className="p-6">
          {/* En-tête du marketplace */}
          <div className="mb-8">
            <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between mb-6">
              <div>
                <h1 className="text-3xl font-bold text-white mb-2 flex items-center">
                  <ShoppingCart className="h-8 w-8 mr-3 text-indigo-400" />
                  MetaChat Marketplace
                </h1>
                <p className="text-gray-400">Découvrez, achetez et collectionnez les skins les plus exclusifs</p>
              </div>
              
              <div className="flex items-center space-x-4 mt-4 lg:mt-0">
                <Badge className="bg-yellow-600 text-white text-lg px-4 py-2">
                  <Crown className="h-4 w-4 mr-2" />
                  {user.coins.toLocaleString()} coins
                </Badge>
                <Badge className="bg-green-600 text-white text-lg px-4 py-2">
                  <Sparkles className="h-4 w-4 mr-2" />
                  Collection: {user.skins.reduce((sum, skin) => sum + skin.value, 0).toFixed(2)}€
                </Badge>
              </div>
            </div>

            <Tabs value={selectedTab} onValueChange={setSelectedTab} className="w-full">
              <TabsList className="grid w-full grid-cols-3 bg-gray-800 border-gray-700">
                <TabsTrigger value="marketplace" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  <ShoppingCart className="h-4 w-4 mr-2" />
                  Marketplace
                </TabsTrigger>
                <TabsTrigger value="chests" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  <Package className="h-4 w-4 mr-2" />
                  Coffres
                </TabsTrigger>
                <TabsTrigger value="trending" className="data-[state=active]:bg-indigo-600 data-[state=active]:text-white">
                  <TrendingUp className="h-4 w-4 mr-2" />
                  Tendances
                </TabsTrigger>
              </TabsList>

              <TabsContent value="marketplace" className="space-y-6 mt-6">
                {/* Filtres et recherche */}
                <Card className="bg-gray-800 border-gray-700">
                  <CardContent className="p-4">
                    <div className="flex flex-col lg:flex-row gap-4">
                      <div className="relative flex-1">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
                        <Input
                          placeholder="Rechercher des skins..."
                          value={searchQuery}
                          onChange={(e) => setSearchQuery(e.target.value)}
                          className="pl-10 bg-gray-700 border-gray-600 text-white"
                        />
                      </div>
                      
                      <Select value={rarityFilter} onValueChange={setRarityFilter}>
                        <SelectTrigger className="w-full lg:w-48 bg-gray-700 border-gray-600 text-white">
                          <Filter className="h-4 w-4 mr-2" />
                          <SelectValue placeholder="Rareté" />
                        </SelectTrigger>
                        <SelectContent className="bg-gray-700 border-gray-600">
                          <SelectItem value="all">Toutes les raretés</SelectItem>
                          <SelectItem value="legendary">Légendaire</SelectItem>
                          <SelectItem value="epic">Épique</SelectItem>
                          <SelectItem value="rare">Rare</SelectItem>
                        </SelectContent>
                      </Select>
                      
                      <Select value={sortBy} onValueChange={setSortBy}>
                        <SelectTrigger className="w-full lg:w-48 bg-gray-700 border-gray-600 text-white">
                          <SelectValue placeholder="Trier par" />
                        </SelectTrigger>
                        <SelectContent className="bg-gray-700 border-gray-600">
                          <SelectItem value="price-asc">Prix croissant</SelectItem>
                          <SelectItem value="price-desc">Prix décroissant</SelectItem>
                          <SelectItem value="name">Nom A-Z</SelectItem>
                          <SelectItem value="rarity">Par rareté</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </CardContent>
                </Card>

                {/* Grille des skins */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                  {filteredSkins.map((skin) => (
                    <Card key={skin.id} className="bg-gray-800 border-gray-700 overflow-hidden hover:border-gray-600 transition-all hover:scale-105 group">
                      <div className={`h-3 bg-gradient-to-r ${getRarityColor(skin.rarity)}`} />
                      <CardContent className="p-4">
                        <div className="relative mb-4 overflow-hidden rounded-lg">
                          <img 
                            src={skin.image} 
                            alt={skin.name}
                            className="w-full h-32 object-cover group-hover:scale-110 transition-transform"
                          />
                          <div className="absolute top-2 right-2 flex space-x-1">
                            <Button size="sm" variant="ghost" className="h-8 w-8 p-0 bg-black/50 hover:bg-black/70 text-white">
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button size="sm" variant="ghost" className="h-8 w-8 p-0 bg-black/50 hover:bg-black/70 text-white">
                              <Heart className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                        
                        <div className="space-y-3">
                          <div>
                            <h3 className="font-semibold text-white text-lg">{skin.name}</h3>
                            <p className="text-sm text-gray-400 line-clamp-2">{skin.description}</p>
                          </div>
                          
                          <div className="flex items-center justify-between">
                            <Badge className={`bg-gradient-to-r ${getRarityColor(skin.rarity)} text-white`}>
                              <Sparkles className="h-3 w-3 mr-1" />
                              {getRarityText(skin.rarity)}
                            </Badge>
                            <div className="text-xs text-gray-400">
                              Chance: {skin.probability}
                            </div>
                          </div>
                          
                          <div className="flex items-center justify-between">
                            <div className="text-2xl font-bold text-green-400">
                              {skin.price.toFixed(2)}€
                            </div>
                            <Button 
                              onClick={() => handleBuySkin(skin)}
                              className="bg-indigo-600 hover:bg-indigo-700"
                            >
                              <ShoppingCart className="h-4 w-4 mr-2" />
                              Acheter
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </TabsContent>

              <TabsContent value="chests" className="space-y-6 mt-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {mockChests.map((chest) => (
                    <Card key={chest.id} className="bg-gray-800 border-gray-700 overflow-hidden hover:border-gray-600 transition-all hover:scale-105">
                      <CardContent className="p-6 text-center">
                        <div className="mb-4">
                          <img 
                            src={chest.image} 
                            alt={chest.name}
                            className="w-24 h-24 mx-auto rounded-lg object-cover"
                          />
                        </div>
                        
                        <h3 className="text-xl font-bold text-white mb-2">{chest.name}</h3>
                        <p className="text-gray-400 text-sm mb-4">{chest.contents}</p>
                        
                        <div className="text-3xl font-bold text-green-400 mb-4">
                          {chest.price.toFixed(2)}€
                        </div>
                        
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button className="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600">
                              <Gift className="h-4 w-4 mr-2" />
                              Ouvrir le coffre
                            </Button>
                          </DialogTrigger>
                          <DialogContent className="bg-gray-800 border-gray-700 text-white">
                            <DialogHeader>
                              <DialogTitle className="text-center text-2xl">
                                Ouverture de {chest.name}
                              </DialogTitle>
                            </DialogHeader>
                            <div className="p-6 text-center space-y-4">
                              {isOpening ? (
                                <>
                                  <div className="text-6xl animate-bounce">📦</div>
                                  <div className="text-xl">Ouverture en cours...</div>
                                  <Progress value={openingProgress} className="h-4 bg-gray-700" />
                                </>
                              ) : (
                                <>
                                  <div className="text-6xl">✨</div>
                                  <div className="text-lg mb-4">Êtes-vous prêt à découvrir ce que contient ce coffre ?</div>
                                  <Button 
                                    onClick={() => handleOpenChest(chest)}
                                    className="bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600"
                                    size="lg"
                                  >
                                    <Zap className="h-5 w-5 mr-2" />
                                    Ouvrir maintenant !
                                  </Button>
                                </>
                              )}
                            </div>
                          </DialogContent>
                        </Dialog>
                      </CardContent>
                    </Card>
                  ))}
                </div>

                {/* Section explicative des coffres */}
                <Card className="bg-gradient-to-r from-purple-900/50 to-pink-900/50 border-purple-700">
                  <CardHeader>
                    <CardTitle className="text-white text-xl flex items-center">
                      <Sparkles className="h-6 w-6 mr-2 text-yellow-400" />
                      Comment fonctionnent les coffres ?
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="text-gray-300 space-y-2">
                    <p>• Chaque coffre contient des skins aléatoires avec différentes probabilités</p>
                    <p>• Les skins légendaires sont ultra-rares (0,001% de chance)</p>
                    <p>• Plus le coffre est cher, plus vos chances d'obtenir des skins rares sont élevées</p>
                    <p>• Tous les skins peuvent être revendus sur le marketplace pour de vrais euros</p>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="trending" className="space-y-6 mt-6">
                <div className="text-center py-12">
                  <TrendingUp className="h-16 w-16 text-gray-500 mx-auto mb-4" />
                  <h3 className="text-2xl font-semibold text-white mb-4">Tendances du marché</h3>
                  <p className="text-gray-400 max-w-2xl mx-auto">
                    Cette section affichera bientôt les skins les plus populaires, 
                    les variations de prix en temps réel et les recommandations personnalisées 
                    basées sur vos goûts et votre historique d'achat.
                  </p>
                  <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
                    <Card className="bg-gray-800 border-gray-700">
                      <CardContent className="p-6 text-center">
                        <div className="text-3xl mb-2">📈</div>
                        <div className="text-lg font-semibold text-white">Prix en temps réel</div>
                        <div className="text-sm text-gray-400">Suivez l'évolution des prix</div>
                      </CardContent>
                    </Card>
                    <Card className="bg-gray-800 border-gray-700">
                      <CardContent className="p-6 text-center">
                        <div className="text-3xl mb-2">🎯</div>
                        <div className="text-lg font-semibold text-white">Recommandations IA</div>
                        <div className="text-sm text-gray-400">Suggestions personnalisées</div>
                      </CardContent>
                    </Card>
                    <Card className="bg-gray-800 border-gray-700">
                      <CardContent className="p-6 text-center">
                        <div className="text-3xl mb-2">🏆</div>
                        <div className="text-lg font-semibold text-white">Top des ventes</div>
                        <div className="text-sm text-gray-400">Les plus populaires</div>
                      </CardContent>
                    </Card>
                  </div>
                </div>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </ScrollArea>
    </div>
  );
};

export default SkinsMarketplace;
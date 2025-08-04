import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import { Toaster } from './components/ui/toaster';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import UserProfile from './components/UserProfile';
import SkinsMarketplace from './components/SkinsMarketplace';
import AuthModal from './components/AuthModal';
import LoadingScreen from './components/LoadingScreen';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Main App Component (authenticated users)
const MainApp = () => {
  const { user, loading } = useAuth();
  const [servers, setServers] = useState([]);
  const [activeServer, setActiveServer] = useState(null);
  const [activeChannel, setActiveChannel] = useState(null);
  const [activeView, setActiveView] = useState('chat');
  const [dataLoading, setDataLoading] = useState(true);

  // Fetch servers data
  useEffect(() => {
    const fetchServers = async () => {
      try {
        const response = await axios.get(`${API}/servers`);
        setServers(response.data);
        
        if (response.data.length > 0) {
          setActiveServer(response.data[0]);
          if (response.data[0].channels.length > 0) {
            setActiveChannel(response.data[0].channels[0]);
          }
        }
      } catch (error) {
        console.error('Failed to fetch servers:', error);
      } finally {
        setDataLoading(false);
      }
    };

    if (user && !loading) {
      fetchServers();
    }
  }, [user, loading]);

  const handleServerSelect = (server) => {
    setActiveServer(server);
    if (server.channels.length > 0) {
      setActiveChannel(server.channels[0]);
    }
  };

  const handleChannelSelect = (channel) => {
    setActiveChannel(channel);
    setActiveView('chat');
  };

  if (loading || dataLoading) {
    return <LoadingScreen />;
  }

  return (
    <div className="flex h-full">
      {/* Sidebar */}
      <Sidebar 
        user={user}
        servers={servers}
        activeServer={activeServer}
        activeChannel={activeChannel}
        onServerSelect={handleServerSelect}
        onChannelSelect={handleChannelSelect}
        onViewChange={setActiveView}
        activeView={activeView}
      />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col">
        {activeView === 'chat' && activeChannel && (
          <ChatArea 
            channel={activeChannel}
            server={activeServer}
            user={user}
          />
        )}
        
        {activeView === 'profile' && (
          <UserProfile user={user} />
        )}
        
        {activeView === 'marketplace' && (
          <SkinsMarketplace user={user} />
        )}
      </div>
    </div>
  );
};

// Auth Gate Component
const AuthGate = ({ children }) => {
  const { user, loading } = useAuth();
  const [showAuthModal, setShowAuthModal] = useState(false);

  useEffect(() => {
    if (!loading && !user) {
      setShowAuthModal(true);
    }
  }, [loading, user]);

  if (loading) {
    return <LoadingScreen />;
  }

  if (!user) {
    return (
      <>
        <div className="h-screen bg-gray-900 flex items-center justify-center">
          <div className="text-center text-white">
            <div className="text-6xl mb-4">🎮</div>
            <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-indigo-400 to-purple-400 bg-clip-text text-transparent">
              MetaChat
            </h1>
            <p className="text-gray-400 mb-8">La nouvelle génération de communication gaming</p>
          </div>
        </div>
        <AuthModal isOpen={showAuthModal} onClose={() => setShowAuthModal(false)} />
      </>
    );
  }

  return children;
};

function App() {
  return (
    <div className="App h-screen bg-gray-900 text-white overflow-hidden">
      <BrowserRouter>
        <AuthProvider>
          <AuthGate>
            <Routes>
              <Route path="/" element={<MainApp />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </AuthGate>
          <Toaster />
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
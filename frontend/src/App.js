import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import './App.css';
import { Toaster } from './components/ui/toaster';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import UserProfile from './components/UserProfile';
import SkinsMarketplace from './components/SkinsMarketplace';
import { mockUser, mockServers } from './components/mock';

function App() {
  const [currentUser, setCurrentUser] = useState(mockUser);
  const [activeServer, setActiveServer] = useState(mockServers[0]);
  const [activeChannel, setActiveChannel] = useState(mockServers[0].channels[0]);
  const [activeView, setActiveView] = useState('chat'); // chat, profile, marketplace

  return (
    <div className="App h-screen bg-gray-900 text-white overflow-hidden">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={
            <div className="flex h-full">
              {/* Sidebar */}
              <Sidebar 
                user={currentUser}
                servers={mockServers}
                activeServer={activeServer}
                activeChannel={activeChannel}
                onServerSelect={setActiveServer}
                onChannelSelect={setActiveChannel}
                onViewChange={setActiveView}
                activeView={activeView}
              />
              
              {/* Main Content Area */}
              <div className="flex-1 flex flex-col">
                {activeView === 'chat' && (
                  <ChatArea 
                    channel={activeChannel}
                    server={activeServer}
                    user={currentUser}
                  />
                )}
                
                {activeView === 'profile' && (
                  <UserProfile user={currentUser} />
                )}
                
                {activeView === 'marketplace' && (
                  <SkinsMarketplace user={currentUser} />
                )}
              </div>
            </div>
          } />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default App;
#!/usr/bin/env python3
"""
MetaChat Backend API Test Suite
Tests all backend endpoints comprehensively
"""

import requests
import json
import os
from datetime import datetime
import time

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://209161c9-9d30-42b6-b5fc-9f5387540862.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

class MetaChatTester:
    def __init__(self):
        self.session = requests.Session()
        self.access_token = None
        self.user_data = None
        self.test_results = []
        
    def log_test(self, test_name, success, message="", data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
    def set_auth_header(self):
        """Set authorization header for authenticated requests"""
        if self.access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.access_token}'
            })
    
    def test_health_check(self):
        """Test API health check"""
        try:
            response = self.session.get(f"{API_BASE}/")
            if response.status_code == 200:
                data = response.json()
                self.log_test("Health Check", True, f"API is running: {data.get('message')}")
                return True
            else:
                self.log_test("Health Check", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Health Check", False, f"Connection error: {str(e)}")
            return False
    
    def test_user_registration(self):
        """Test user registration"""
        try:
            # Generate unique test data
            timestamp = int(time.time())
            test_user = {
                "username": f"gamer_alex_{timestamp}",
                "email": f"alex.gamer{timestamp}@metachat.fr",
                "password": "MetaChat2024!"
            }
            
            response = self.session.post(f"{API_BASE}/auth/register", json=test_user)
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access_token')
                self.user_data = data.get('user')
                self.set_auth_header()
                
                # Verify response structure
                required_fields = ['access_token', 'token_type', 'user']
                user_fields = ['id', 'username', 'email', 'level', 'xp', 'coins', 'skins']
                
                missing_fields = [field for field in required_fields if field not in data]
                missing_user_fields = [field for field in user_fields if field not in data['user']]
                
                if not missing_fields and not missing_user_fields:
                    self.log_test("User Registration", True, 
                                f"User {test_user['username']} registered successfully with {data['user']['coins']} coins")
                    return True
                else:
                    self.log_test("User Registration", False, 
                                f"Missing fields: {missing_fields + missing_user_fields}")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("User Registration", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("User Registration", False, f"Exception: {str(e)}")
            return False
    
    def test_user_login(self):
        """Test user login with existing credentials"""
        if not self.user_data:
            self.log_test("User Login", False, "No user data available for login test")
            return False
            
        try:
            login_data = {
                "email": self.user_data['email'],
                "password": "MetaChat2024!"
            }
            
            response = self.session.post(f"{API_BASE}/auth/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access_token')
                self.set_auth_header()
                self.log_test("User Login", True, f"Login successful for {self.user_data['username']}")
                return True
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("User Login", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("User Login", False, f"Exception: {str(e)}")
            return False
    
    def test_get_current_user(self):
        """Test getting current user info"""
        if not self.access_token:
            self.log_test("Get Current User", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/auth/me")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['id', 'username', 'email', 'level', 'xp', 'coins', 'skins']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test("Get Current User", True, 
                                f"User info retrieved: Level {data['level']}, {data['coins']} coins, {len(data['skins'])} skins")
                    return True
                else:
                    self.log_test("Get Current User", False, f"Missing fields: {missing_fields}")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Current User", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Current User", False, f"Exception: {str(e)}")
            return False
    
    def test_get_user_profile(self):
        """Test getting user profile"""
        if not self.access_token:
            self.log_test("Get User Profile", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/users/profile")
            
            if response.status_code == 200:
                data = response.json()
                self.log_test("Get User Profile", True, 
                            f"Profile retrieved: {data['username']}, {len(data['skins'])} skins in collection")
                return True
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get User Profile", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get User Profile", False, f"Exception: {str(e)}")
            return False
    
    def test_update_user_profile(self):
        """Test updating user profile"""
        if not self.access_token:
            self.log_test("Update User Profile", False, "No access token available")
            return False
            
        try:
            update_data = {
                "custom_status": "🚀 Testing MetaChat APIs!",
                "bio": "Développeur passionné testant les fonctionnalités de MetaChat"
            }
            
            response = self.session.put(f"{API_BASE}/users/profile", json=update_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.log_test("Update User Profile", True, "Profile updated successfully")
                    return True
                else:
                    self.log_test("Update User Profile", False, "Update failed")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Update User Profile", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Update User Profile", False, f"Exception: {str(e)}")
            return False
    
    def test_get_servers(self):
        """Test getting servers list"""
        if not self.access_token:
            self.log_test("Get Servers", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/servers/")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    server_count = len(data)
                    total_channels = sum(len(server.get('channels', [])) for server in data)
                    self.log_test("Get Servers", True, 
                                f"Retrieved {server_count} servers with {total_channels} total channels")
                    return data
                else:
                    self.log_test("Get Servers", False, "No servers found")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Servers", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Servers", False, f"Exception: {str(e)}")
            return False
    
    def test_get_server_channels(self, server_id):
        """Test getting channels for a specific server"""
        if not self.access_token:
            self.log_test("Get Server Channels", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/servers/{server_id}/channels")
            
            if response.status_code == 200:
                data = response.json()
                channels = data.get('channels', [])
                if channels:
                    text_channels = [ch for ch in channels if ch['type'] == 'text']
                    voice_channels = [ch for ch in channels if ch['type'] == 'voice']
                    self.log_test("Get Server Channels", True, 
                                f"Retrieved {len(text_channels)} text and {len(voice_channels)} voice channels")
                    return channels
                else:
                    self.log_test("Get Server Channels", False, "No channels found")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Server Channels", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Server Channels", False, f"Exception: {str(e)}")
            return False
    
    def test_get_messages(self, channel_id):
        """Test getting messages from a channel"""
        if not self.access_token:
            self.log_test("Get Messages", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/messages/{channel_id}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get Messages", True, f"Retrieved {len(data)} messages from channel")
                    return data
                else:
                    self.log_test("Get Messages", False, "Invalid response format")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Messages", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Messages", False, f"Exception: {str(e)}")
            return False
    
    def test_send_message(self, channel_id):
        """Test sending a message to a channel"""
        if not self.access_token:
            self.log_test("Send Message", False, "No access token available")
            return False
            
        try:
            message_data = {
                "content": "🎮 Salut tout le monde! Je teste l'API MetaChat. Qui est prêt pour une partie?"
            }
            
            response = self.session.post(f"{API_BASE}/messages/{channel_id}", json=message_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('id') and data.get('content'):
                    self.log_test("Send Message", True, f"Message sent successfully: {data['content'][:50]}...")
                    return data
                else:
                    self.log_test("Send Message", False, "Invalid response format")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Send Message", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Send Message", False, f"Exception: {str(e)}")
            return False
    
    def test_add_reaction(self, message_id):
        """Test adding a reaction to a message"""
        if not self.access_token:
            self.log_test("Add Reaction", False, "No access token available")
            return False
            
        try:
            reaction_data = {
                "emoji": "🔥"
            }
            
            response = self.session.post(f"{API_BASE}/messages/{message_id}/react", json=reaction_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.log_test("Add Reaction", True, f"Reaction {reaction_data['emoji']} added successfully")
                    return True
                else:
                    self.log_test("Add Reaction", False, "Reaction failed")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Add Reaction", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Add Reaction", False, f"Exception: {str(e)}")
            return False
    
    def test_get_marketplace_skins(self):
        """Test getting marketplace skins"""
        if not self.access_token:
            self.log_test("Get Marketplace Skins", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/marketplace/skins")
            
            if response.status_code == 200:
                data = response.json()
                skins = data.get('skins', [])
                pagination = data.get('pagination', {})
                
                if skins:
                    rarities = {}
                    for skin in skins:
                        rarity = skin.get('rarity', 'unknown')
                        rarities[rarity] = rarities.get(rarity, 0) + 1
                    
                    rarity_summary = ", ".join([f"{count} {rarity}" for rarity, count in rarities.items()])
                    self.log_test("Get Marketplace Skins", True, 
                                f"Retrieved {len(skins)} skins: {rarity_summary}")
                    return skins
                else:
                    self.log_test("Get Marketplace Skins", False, "No skins found")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Marketplace Skins", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Marketplace Skins", False, f"Exception: {str(e)}")
            return False
    
    def test_purchase_skin(self, skin_id):
        """Test purchasing a skin"""
        if not self.access_token:
            self.log_test("Purchase Skin", False, "No access token available")
            return False
            
        try:
            purchase_data = {
                "skin_id": skin_id
            }
            
            response = self.session.post(f"{API_BASE}/marketplace/purchase", json=purchase_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.log_test("Purchase Skin", True, 
                                f"Skin purchased successfully. New balance: {data.get('new_balance')} coins")
                    return True
                else:
                    self.log_test("Purchase Skin", False, "Purchase failed")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                # If already owned or insufficient coins, it's expected behavior
                if "already own" in error_msg.lower() or "insufficient" in error_msg.lower():
                    self.log_test("Purchase Skin", True, f"Expected error: {error_msg}")
                    return True
                else:
                    self.log_test("Purchase Skin", False, error_msg)
                    return False
                
        except Exception as e:
            self.log_test("Purchase Skin", False, f"Exception: {str(e)}")
            return False
    
    def test_get_chests(self):
        """Test getting available chests"""
        if not self.access_token:
            self.log_test("Get Chests", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/marketplace/chests")
            
            if response.status_code == 200:
                data = response.json()
                chests = data.get('chests', [])
                
                if chests:
                    chest_names = [chest['name'] for chest in chests]
                    self.log_test("Get Chests", True, 
                                f"Retrieved {len(chests)} chests: {', '.join(chest_names)}")
                    return chests
                else:
                    self.log_test("Get Chests", False, "No chests found")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Chests", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Chests", False, f"Exception: {str(e)}")
            return False
    
    def test_open_chest(self, chest_id):
        """Test opening a chest"""
        if not self.access_token:
            self.log_test("Open Chest", False, "No access token available")
            return False
            
        try:
            chest_data = {
                "chest_id": chest_id
            }
            
            response = self.session.post(f"{API_BASE}/marketplace/open-chest", json=chest_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    obtained_skin = data.get('obtained_skin')
                    if obtained_skin:
                        self.log_test("Open Chest", True, 
                                    f"Chest opened! Obtained {obtained_skin['name']} ({obtained_skin['rarity']})")
                    else:
                        self.log_test("Open Chest", True, 
                                    f"Chest opened! Received coin compensation: {data.get('coins_received', 0)}")
                    return True
                else:
                    self.log_test("Open Chest", False, "Chest opening failed")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                # If insufficient coins, it's expected behavior
                if "insufficient" in error_msg.lower():
                    self.log_test("Open Chest", True, f"Expected error: {error_msg}")
                    return True
                else:
                    self.log_test("Open Chest", False, error_msg)
                    return False
                
        except Exception as e:
            self.log_test("Open Chest", False, f"Exception: {str(e)}")
            return False
    
    def test_get_balance(self):
        """Test getting user balance"""
        if not self.access_token:
            self.log_test("Get Balance", False, "No access token available")
            return False
            
        try:
            response = self.session.get(f"{API_BASE}/marketplace/balance")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['coins', 'total_collection_value', 'level', 'xp']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test("Get Balance", True, 
                                f"Balance: {data['coins']} coins, Collection value: €{data['total_collection_value']:.2f}, Level {data['level']} ({data['xp']} XP)")
                    return True
                else:
                    self.log_test("Get Balance", False, f"Missing fields: {missing_fields}")
                    return False
            else:
                error_msg = response.json().get('detail', 'Unknown error') if response.content else f"Status: {response.status_code}"
                self.log_test("Get Balance", False, error_msg)
                return False
                
        except Exception as e:
            self.log_test("Get Balance", False, f"Exception: {str(e)}")
            return False
    
    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("🚀 Starting MetaChat Backend API Tests")
        print("=" * 60)
        
        # Basic connectivity
        if not self.test_health_check():
            print("❌ Health check failed. Stopping tests.")
            return
        
        # Authentication flow
        if not self.test_user_registration():
            print("❌ User registration failed. Stopping tests.")
            return
            
        if not self.test_user_login():
            print("❌ User login failed. Stopping tests.")
            return
            
        if not self.test_get_current_user():
            print("❌ Get current user failed. Stopping tests.")
            return
        
        # User profile management
        self.test_get_user_profile()
        self.test_update_user_profile()
        
        # Server and channel operations
        servers = self.test_get_servers()
        if servers and len(servers) > 0:
            # Test with first server
            server_id = servers[0]['id']
            channels = self.test_get_server_channels(server_id)
            
            if channels and len(channels) > 0:
                # Find a text channel
                text_channels = [ch for ch in channels if ch['type'] == 'text']
                if text_channels:
                    channel_id = text_channels[0]['id']
                    
                    # Message operations
                    self.test_get_messages(channel_id)
                    sent_message = self.test_send_message(channel_id)
                    
                    if sent_message and sent_message.get('id'):
                        self.test_add_reaction(sent_message['id'])
        
        # Marketplace operations
        skins = self.test_get_marketplace_skins()
        if skins and len(skins) > 0:
            # Try to purchase the cheapest skin
            cheapest_skin = min(skins, key=lambda x: x.get('price', float('inf')))
            self.test_purchase_skin(cheapest_skin['id'])
        
        chests = self.test_get_chests()
        if chests and len(chests) > 0:
            # Try to open the cheapest chest
            cheapest_chest = min(chests, key=lambda x: x.get('price', float('inf')))
            self.test_open_chest(cheapest_chest['id'])
        
        self.test_get_balance()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n🎉 MetaChat Backend API Testing Complete!")
        
        return self.test_results

def main():
    """Main test execution"""
    tester = MetaChatTester()
    results = tester.run_comprehensive_test()
    
    # Save results to file
    with open('/app/test_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n📄 Detailed results saved to: /app/test_results.json")

if __name__ == "__main__":
    main()
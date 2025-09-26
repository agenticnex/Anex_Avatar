#!/usr/bin/env python3
"""
Test script to verify connection to local LiveKit server
"""
import asyncio
import os
from dotenv import load_dotenv
from livekit import api

async def test_livekit_connection():
    """Test connection to local LiveKit server"""
    load_dotenv('.env.local')
    
    url = os.getenv('LIVEKIT_URL', 'ws://localhost:7880')
    api_key = os.getenv('LIVEKIT_API_KEY', 'devkey')
    api_secret = os.getenv('LIVEKIT_API_SECRET', 'secret')
    
    print(f"Testing connection to: {url}")
    print(f"Using API Key: {api_key}")
    
    try:
        # Create LiveKit API client
        lk_api = api.LiveKitAPI(
            url=url,
            api_key=api_key,
            api_secret=api_secret
        )
        
        # Test by listing rooms (this will verify the connection)
        rooms = await lk_api.room.list_rooms(api.ListRoomsRequest())
        print(f"✅ Successfully connected to local LiveKit server!")
        print(f"✅ Found {len(rooms.rooms)} existing rooms")
        
        # Test creating a room
        room_name = "test-room"
        try:
            room = await lk_api.room.create_room(api.CreateRoomRequest(name=room_name))
            print(f"✅ Successfully created test room: {room_name}")
            
            # Clean up - delete the test room
            await lk_api.room.delete_room(api.DeleteRoomRequest(room=room_name))
            print(f"✅ Successfully deleted test room: {room_name}")
            
        except Exception as e:
            print(f"⚠️  Room creation test failed (this might be normal): {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to connect to local LiveKit server: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure your local LiveKit server is running")
        print("2. Check if the server is running on ws://localhost:7880")
        print("3. Verify the API key and secret are correct")
        print("4. Try running: livekit-server --dev")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_livekit_connection())
    exit(0 if result else 1)


#!/usr/bin/env python3
"""
Setup script for local LiveKit server configuration
This script helps you set up the environment for running with a local LiveKit server.
"""

import os
import sys

def create_env_file():
    """Create .env.local file with local LiveKit server configuration"""
    env_content = """# LiveKit Local Server Configuration
# These are the default values for a local LiveKit server running in development mode
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret

# OpenAI Configuration (required for the AI agent)
OPENAI_API_KEY=your_openai_api_key_here

# Deepgram Configuration (for speech-to-text)
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# Cartesia Configuration (for text-to-speech)
CARTESIA_API_KEY=your_cartesia_api_key_here

# Note: To run a local LiveKit server, use:
# livekit-server --dev
# This will start the server on ws://localhost:7880 with the default devkey/secret credentials
"""
    
    env_file_path = '.env.local'
    
    if os.path.exists(env_file_path):
        print(f"⚠️  {env_file_path} already exists. Backing up to {env_file_path}.backup")
        os.rename(env_file_path, f"{env_file_path}.backup")
    
    with open(env_file_path, 'w') as f:
        f.write(env_content)
    
    print(f"✅ Created {env_file_path} with local LiveKit server configuration")
    return True

def check_livekit_server():
    """Check if LiveKit server is running locally"""
    try:
        import requests
        response = requests.get('http://localhost:7880', timeout=5)
        return True
    except:
        return False

def print_instructions():
    """Print setup instructions"""
    print("\n🚀 Local LiveKit Server Setup Instructions:")
    print("=" * 50)
    print()
    print("1. Start the local LiveKit server:")
    print("   python start_local_server.py")
    print("   (This will install and start the server automatically)")
    print()
    print("   OR manually:")
    print("   npm install -g livekit-server")
    print("   livekit-server --dev")
    print()
    print("2. The server will run on: ws://localhost:7880")
    print("   Default credentials: devkey/secret")
    print()
    print("3. Update your .env.local file with your API keys:")
    print("   - OPENAI_API_KEY (required)")
    print("   - DEEPGRAM_API_KEY (optional)")
    print("   - CARTESIA_API_KEY (optional)")
    print()
    print("4. Test the connection:")
    print("   python test_local_connection.py")
    print()
    print("5. Run the agent:")
    print("   uv run python src/agent.py dev")
    print()

def main():
    print("🔧 Setting up local LiveKit server configuration...")
    print()
    
    # Create .env.local file
    if create_env_file():
        print()
        
        # Check if LiveKit server is running
        if check_livekit_server():
            print("✅ LiveKit server is already running on localhost:7880")
        else:
            print("⚠️  LiveKit server is not running. Please start it with: livekit-server --dev")
        
        print_instructions()
    else:
        print("❌ Failed to create .env.local file")
        sys.exit(1)

if __name__ == "__main__":
    main()

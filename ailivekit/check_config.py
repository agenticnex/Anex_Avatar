#!/usr/bin/env python3
"""
Configuration checker for local LiveKit setup
"""

import os
import sys
from dotenv import load_dotenv

def check_env_file():
    """Check if .env.local file exists and has required variables"""
    env_file = '.env.local'
    
    if not os.path.exists(env_file):
        print(f"❌ {env_file} file not found")
        print("   Run: python setup_local.py")
        return False
    
    print(f"✅ {env_file} file found")
    return True

def check_environment_variables():
    """Check if required environment variables are set"""
    load_dotenv('.env.local')
    
    required_vars = {
        'LIVEKIT_URL': os.getenv('LIVEKIT_URL', ''),
        'LIVEKIT_API_KEY': os.getenv('LIVEKIT_API_KEY', ''),
        'LIVEKIT_API_SECRET': os.getenv('LIVEKIT_API_SECRET', ''),
        'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY', ''),
    }
    
    optional_vars = {
        'DEEPGRAM_API_KEY': os.getenv('DEEPGRAM_API_KEY', ''),
        'CARTESIA_API_KEY': os.getenv('CARTESIA_API_KEY', ''),
    }
    
    print("\n🔧 LiveKit Configuration:")
    print(f"   URL: {required_vars['LIVEKIT_URL']}")
    print(f"   API Key: {required_vars['LIVEKIT_API_KEY']}")
    print(f"   API Secret: {'*' * len(required_vars['LIVEKIT_API_SECRET'])}")
    
    print("\n🔑 Required API Keys:")
    all_required_set = True
    for var, value in required_vars.items():
        if value and value != 'your_openai_api_key_here':
            print(f"   ✅ {var}: Set")
        else:
            print(f"   ❌ {var}: Not set")
            all_required_set = False
    
    print("\n🔑 Optional API Keys:")
    for var, value in optional_vars.items():
        if value and value != 'your_deepgram_api_key_here' and value != 'your_cartesia_api_key_here':
            print(f"   ✅ {var}: Set")
        else:
            print(f"   ⚠️  {var}: Not set (optional)")
    
    return all_required_set

def check_livekit_server():
    """Check if LiveKit server is running"""
    try:
        import requests
        response = requests.get('http://localhost:7880', timeout=5)
        print("\n🚀 LiveKit Server Status:")
        print("   ✅ Server is running on localhost:7880")
        return True
    except:
        print("\n🚀 LiveKit Server Status:")
        print("   ❌ Server is not running")
        print("   Start it with: python start_local_server.py")
        return False

def main():
    print("🔍 LiveKit Configuration Checker")
    print("=" * 40)
    
    # Check environment file
    if not check_env_file():
        sys.exit(1)
    
    # Check environment variables
    env_ok = check_environment_variables()
    
    # Check if server is running
    server_ok = check_livekit_server()
    
    print("\n" + "=" * 40)
    if env_ok and server_ok:
        print("✅ Configuration is ready!")
        print("   You can now run: uv run python src/agent.py dev")
    else:
        print("⚠️  Configuration needs attention")
        if not env_ok:
            print("   - Set up your API keys in .env.local")
        if not server_ok:
            print("   - Start the LiveKit server")
    
    return env_ok and server_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


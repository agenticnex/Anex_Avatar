#!/usr/bin/env python3
"""
Local LiveKit Server Configuration
This file contains the configuration for running with a local LiveKit server.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env.local if it exists
load_dotenv('.env.local')

# Local LiveKit Server Configuration
LIVEKIT_CONFIG = {
    'url': os.getenv('LIVEKIT_URL', 'ws://localhost:7880'),
    'api_key': os.getenv('LIVEKIT_API_KEY', 'devkey'),
    'api_secret': os.getenv('LIVEKIT_API_SECRET', 'secret'),
}

# Other required API keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
DEEPGRAM_API_KEY = os.getenv('DEEPGRAM_API_KEY', '')
CARTESIA_API_KEY = os.getenv('CARTESIA_API_KEY', '')

def print_config():
    """Print the current configuration"""
    print("🔧 LiveKit Configuration:")
    print(f"   URL: {LIVEKIT_CONFIG['url']}")
    print(f"   API Key: {LIVEKIT_CONFIG['api_key']}")
    print(f"   API Secret: {'*' * len(LIVEKIT_CONFIG['api_secret'])}")
    print()
    print("🔑 Other API Keys:")
    print(f"   OpenAI: {'✅ Set' if OPENAI_API_KEY else '❌ Not set'}")
    print(f"   Deepgram: {'✅ Set' if DEEPGRAM_API_KEY else '❌ Not set'}")
    print(f"   Cartesia: {'✅ Set' if CARTESIA_API_KEY else '❌ Not set'}")

if __name__ == "__main__":
    print_config()


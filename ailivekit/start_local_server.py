#!/usr/bin/env python3
"""
Script to help start a local LiveKit server
"""

import subprocess
import sys
import time
import requests
import os

def check_livekit_installed():
    """Check if LiveKit server is installed"""
    try:
        result = subprocess.run(['livekit-server', '--version'], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

def install_livekit():
    """Install LiveKit server using npm"""
    print("📦 Installing LiveKit server...")
    try:
        subprocess.run(['npm', 'install', '-g', 'livekit-server'], check=True)
        print("✅ LiveKit server installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install LiveKit server: {e}")
        return False

def start_livekit_server():
    """Start the LiveKit server in development mode"""
    print("🚀 Starting LiveKit server in development mode...")
    print("   Server will run on: ws://localhost:7880")
    print("   Default credentials: devkey/secret")
    print("   Press Ctrl+C to stop the server")
    print()
    
    try:
        # Start the server in the background
        process = subprocess.Popen(['livekit-server', '--dev'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Check if the server is running
        if process.poll() is None:
            print("✅ LiveKit server started successfully!")
            print("🔧 You can now run your agent with: uv run python src/agent.py dev")
            print("🧪 Test the connection with: python test_local_connection.py")
            print()
            print("Server is running in the background. Press Ctrl+C to stop.")
            
            try:
                # Keep the script running
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping LiveKit server...")
                process.terminate()
                process.wait()
                print("✅ LiveKit server stopped")
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Failed to start LiveKit server:")
            print(f"   stdout: {stdout.decode()}")
            print(f"   stderr: {stderr.decode()}")
            return False
            
    except FileNotFoundError:
        print("❌ LiveKit server not found. Please install it first.")
        return False
    except Exception as e:
        print(f"❌ Error starting LiveKit server: {e}")
        return False

def main():
    print("🔧 LiveKit Local Server Manager")
    print("=" * 40)
    print()
    
    # Check if LiveKit is installed
    if not check_livekit_installed():
        print("⚠️  LiveKit server is not installed.")
        response = input("Would you like to install it now? (y/n): ").lower().strip()
        
        if response in ['y', 'yes']:
            if not install_livekit():
                print("❌ Installation failed. Please install manually:")
                print("   npm install -g livekit-server")
                sys.exit(1)
        else:
            print("Please install LiveKit server manually:")
            print("   npm install -g livekit-server")
            sys.exit(1)
    
    # Start the server
    start_livekit_server()

if __name__ == "__main__":
    main()


# LiveKit Avatar Agent Implementation

## Overview
This is a LiveKit-based voice AI agent with Hedra avatar integration. The agent provides STT (Speech-to-Text), LLM (Large Language Model), and TTS (Text-to-Speech) capabilities, plus a visual avatar using Hedra's realtime avatar service.

## Current Status
- ✅ LiveKit Server: Running on `ws://localhost:7880`
- ✅ Avatar Agent: Running and connected (Worker ID: `AW_p48nHYQyuYCT`)
- ✅ Playground: Running on `http://localhost:3000`
- ❌ **ISSUE**: Avatar not showing up in playground despite agent being connected

## Architecture

### Components
1. **LiveKit Server** - Real-time media transport
2. **Avatar Agent** - Python agent with STT-LLM-TTS + Hedra avatar
3. **Playground** - Web UI for testing

### Tech Stack
- **LiveKit Agents**: `livekit-agents[openai,silero,turn-detector,hedra,images]~=1.2`
- **STT**: OpenAI Whisper-1
- **LLM**: OpenAI GPT-4o-mini
- **TTS**: OpenAI TTS-1 (voice: "nova")
- **Avatar**: Hedra Realtime Avatar
- **VAD**: Silero Voice Activity Detection
- **Turn Detection**: MultilingualModel

## Code Implementation

### Main Agent File: `src/avatar.py`

```python
from dotenv import load_dotenv
from PIL import Image
import os

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, RoomOutputOptions, JobRequest
from livekit.plugins import (
    openai,
    noise_cancellation,
    silero,
    hedra,
)
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(".env.local")

# Verify environment variables are loaded
print(f"🔑 HEDRA_API_KEY loaded: {os.getenv('HEDRA_API_KEY', 'NOT_FOUND')[:20]}...")
print(f"🔑 OPENAI_API_KEY loaded: {os.getenv('OPENAI_API_KEY', 'NOT_FOUND')[:20]}...")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions="You are a helpful voice AI assistant.")


async def request_fnc(req: JobRequest):
    """Handle incoming job requests"""
    print(f"🎯 Job request received: {req.job.type}")
    await req.accept(
        name="avatar-agent",
        identity="avatar-identity",
        attributes={"role": "avatar"},
    )
    print("✅ Job request accepted")


async def entrypoint(ctx: agents.JobContext):
    print("🚀 Starting avatar agent entrypoint...")
    print(f"🎯 Room: {ctx.room.name}")
    print(f"🎯 Participants: {len(ctx.room.remote_participants)}")
    
    # Connect to the room first
    await ctx.connect()
    print("✅ Connected to room")
    
    # Create agent session
    session = AgentSession(
        stt=openai.STT(model="whisper-1"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=openai.TTS(model="tts-1", voice="nova"),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )
    print("✅ Agent session created")

    # Try to create and start Hedra avatar
    try:
        print("🎭 Creating Hedra avatar session...")
        
        # Verify Hedra API key is available
        hedra_api_key = os.getenv('HEDRA_API_KEY')
        if not hedra_api_key:
            raise Exception("HEDRA_API_KEY not found in environment variables")
        
        print(f"🔑 Using Hedra API key: {hedra_api_key[:20]}...")
        
        # Load custom avatar image
        try:
            avatar_image = Image.open("Steve.jpg")
            print(f"✅ Steve.jpg image loaded - Size: {avatar_image.size}")
            avatar = hedra.AvatarSession(
                avatar_image=avatar_image,
                avatar_participant_name="Steve AI Assistant"
            )
        except Exception as img_error:
            print(f"⚠️ Could not load Steve.jpg: {img_error}")
            print("🎭 Creating Hedra avatar with default image...")
            avatar = hedra.AvatarSession(
                avatar_participant_name="Steve AI Assistant"
            )
        
        print("✅ Hedra avatar session created")
        
        # Start the avatar - this should publish video track
        print("🎬 Starting Hedra avatar...")
        await avatar.start(session, room=ctx.room)
        print("✅ Hedra avatar started and joined room")
        
        # Check if video track was published
        local_participant = ctx.room.local_participant
        video_tracks = [track for track in local_participant.track_publications.values() if track.kind == "video"]
        print(f"📹 Video tracks published: {len(video_tracks)}")
        for track in video_tracks:
            print(f"  - {track.track_name} ({track.track_id})")
        
    except Exception as e:
        print(f"❌ Error with Hedra avatar: {e}")
        import traceback
        traceback.print_exc()
        print("Continuing without visual avatar...")

    print("🎯 Starting agent session...")
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(), 
        ),
        room_output_options=RoomOutputOptions(),
    )
    print("✅ Agent session started")

    print("💬 Generating initial greeting...")
    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )
    print("✅ Initial greeting sent")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(
        entrypoint_fnc=entrypoint,
        request_fnc=request_fnc
    ))
```

### Environment Configuration: `.env.local`

```
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
OPENAI_API_KEY=your_openai_api_key_here
HEDRA_API_KEY=your_hedra_api_key_here
CARTESIA_API_KEY=
DEEPGRAM_API_KEY=
```

### Dependencies: `pyproject.toml`

```toml
[project]
dependencies = [
    "livekit-agents[openai,silero,turn-detector,hedra,images]~=1.2",
    "python-dotenv",
    "Pillow",
]
```

## Current Logs

### Agent Startup (Working)
```
🔑 HEDRA_API_KEY loaded: sk_hedra__XGHUC91iq_...
🔑 OPENAI_API_KEY loaded: sk-proj-ioUAbwtduB0v...
2025-09-25 21:35:30,407 - INFO livekit.agents - starting worker {"version": "1.2.11", "rtc-version": "1.0.13"}
2025-09-25 21:35:32,694 - INFO livekit.agents - registered worker {"id": "AW_p48nHYQyuYCT", "url": "ws://localhost:7880", "region": "", "protocol": 16}
```

### LiveKit Server Logs (Working)
```
2025-09-25T21:33:01.850+0530    INFO    livekit.agents  service/agentservice.go:298     worker registered       {"namespace": "", "jobType": "JT_ROOM", "agentName": "", "workerID": "AW_p48nHYQyuYCT"}
```

## The Problem

### What's Working
1. ✅ LiveKit server is running and accessible
2. ✅ Avatar agent connects and registers successfully
3. ✅ Playground loads and can connect to LiveKit
4. ✅ Audio pipeline (STT-LLM-TTS) works when tested without avatar

### What's NOT Working
1. ❌ **Avatar not appearing in playground UI**
2. ❌ **No video track being published** (expected: `📹 Video tracks published: 1`)
3. ❌ **Entrypoint function not being called** when user connects to room

### Expected vs Actual Behavior

**Expected:**
- User connects to playground → `entrypoint` function called
- Hedra avatar creates video track → `📹 Video tracks published: 1`
- Playground shows video feed of animated avatar

**Actual:**
- User connects to playground → No `entrypoint` function logs
- No video tracks published
- Playground shows "Waiting for agent" or no avatar

## Key Issues to Investigate

1. **Entrypoint Not Called**: The `entrypoint` function should be called when a user joins a room, but we're not seeing the logs:
   - `🚀 Starting avatar agent entrypoint...`
   - `🎯 Room: [room_name]`
   - `🎭 Creating Hedra avatar session...`

2. **Video Track Publishing**: Hedra avatar should publish a video track to the room, but we're not seeing:
   - `📹 Video tracks published: [number]`

3. **Job Request Handling**: The `request_fnc` should handle job requests, but we're not seeing:
   - `🎯 Job request received: JT_ROOM`
   - `✅ Job request accepted`

## Troubleshooting Questions for ChatGPT

1. **Why isn't the `entrypoint` function being called when users connect to the playground?**

2. **Is the Hedra `AvatarSession.start()` method supposed to automatically publish video tracks to the LiveKit room?**

3. **Should we be manually publishing video tracks after starting the Hedra avatar?**

4. **Is there a missing configuration or setup step for the Hedra integration?**

5. **Are we using the correct LiveKit agents pattern for room-based agents?**

6. **Should the avatar be started differently or in a different part of the code?**

## Files Structure
```
ailivekit/
├── src/
│   └── avatar.py          # Main agent implementation
├── .env.local             # Environment variables
├── pyproject.toml         # Dependencies
├── Steve.jpg              # Custom avatar image
└── agent.md               # This documentation

agents-playground/
├── .env.local             # Playground config
└── [Next.js playground files]
```

## Running Instructions

1. **Start LiveKit Server:**
   ```bash
   cd ailivekit && livekit-server --dev
   ```

2. **Start Avatar Agent:**
   ```bash
   cd ailivekit && uv run src/avatar.py dev
   ```

3. **Start Playground:**
   ```bash
   cd agents-playground && npm run dev
   ```

4. **Test:**
   - Open http://localhost:3000
   - Click "Connect"
   - Should see avatar and hear voice

## Expected Logs When Working

When a user connects, we should see:
```
🎯 Job request received: JT_ROOM
✅ Job request accepted
🚀 Starting avatar agent entrypoint...
🎯 Room: room-xyz
🎯 Participants: 1
✅ Connected to room
✅ Agent session created
🎭 Creating Hedra avatar session...
🔑 Using Hedra API key: sk_hedra__XGHUC91iq_...
✅ Steve.jpg image loaded - Size: (512, 512)
✅ Hedra avatar session created
🎬 Starting Hedra avatar...
✅ Hedra avatar started and joined room
📹 Video tracks published: 1
  - video (TR_xyz)
✅ Agent session started
💬 Generating initial greeting...
✅ Initial greeting sent
```

**Currently, we're only seeing the initial worker registration, but none of the entrypoint logs when users connect.**

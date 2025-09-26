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
        
        # Explicitly publish the avatar's video track if it exists
        try:
            if hasattr(avatar, 'video_track') and avatar.video_track:
                print("📹 Publishing avatar video track...")
                await ctx.room.local_participant.publish_track(avatar.video_track)
                print("✅ Published avatar video track")
            else:
                print("⚠️ No video track found in Hedra avatar")
        except Exception as video_error:
            print(f"❌ Error publishing video track: {video_error}")
        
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

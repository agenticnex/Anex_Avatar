# Voice Interaction Configuration
# Adjust these settings to improve voice interaction quality

VOICE_DETECTION_CONFIG = {
    "min_silence_duration_ms": 1000,  # Minimum silence before considering speech ended
    "min_speech_duration_ms": 500,    # Minimum speech duration to trigger
    "speech_timeout_ms": 5000,        # Timeout for speech detection
    "silence_timeout_ms": 2000,       # Timeout for silence detection
}

AUDIO_CONFIG = {
    "sample_rate": 16000,
    "channels": 1,
    "format": "pcm16",
}

TURN_DETECTION_CONFIG = {
    "min_silence_duration_ms": 1500,  # Longer silence before turn ends
    "max_speech_duration_ms": 30000,  # Maximum speech duration
}

# Response debouncing settings
RESPONSE_DEBOUNCE_MS = 1000  # Minimum time between responses
SELF_TRIGGER_COOLDOWN_MS = 2000  # Time to ignore user speech after agent speaks

# Voice sensitivity settings (adjust if needed)
VOICE_SENSITIVITY = {
    "high": {
        "min_silence_duration_ms": 500,
        "min_speech_duration_ms": 200,
    },
    "medium": {
        "min_silence_duration_ms": 1000,
        "min_speech_duration_ms": 500,
    },
    "low": {
        "min_silence_duration_ms": 2000,
        "min_speech_duration_ms": 1000,
    }
}

# Current sensitivity level
CURRENT_SENSITIVITY = "medium"


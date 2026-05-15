"""
Module to handle downloading audio from Twilio and transcribing it using Groq.
"""
import os
import requests
from groq import Groq
from config import GROQ_API_KEY, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

def download_audio(media_url: str, filename: str) -> str:
    """
    Downloads an audio file from a Twilio media URL and saves it locally.
    Twilio requires HTTP Basic Auth using ACCOUNT_SID and AUTH_TOKEN.
    """
    try:
        # Create /tmp/ directory if it doesn't exist
        os.makedirs('/tmp', exist_ok=True)

        file_path = os.path.join('/tmp', filename)

        # Download the file
        response = requests.get(
            media_url,
            auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN),
            stream=True,
            timeout=10
        )
        response.raise_for_status()

        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"Audio downloaded successfully to {file_path}")
        return file_path
    except Exception as e:
        print(f"Error downloading audio from {media_url}: {e}")
        return ""

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribes a local audio file using the Groq Whisper API.
    """
    try:
        if not audio_file_path or not os.path.exists(audio_file_path):
            print("Audio file path is invalid or does not exist.")
            return ""

        with open(audio_file_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=(os.path.basename(audio_file_path), file.read()),
                model="whisper-large-v3",
                response_format="text"
            )

        print(f"Transcription result: {transcription}")
        return transcription
    except Exception as e:
        print(f"Error transcribing audio {audio_file_path}: {e}")
        return ""

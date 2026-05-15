"""
Module for generating audio responses using Google Cloud TTS and hosting them.
"""
import os
import time
import shutil
from google.cloud import texttospeech
from config import BASE_URL

try:
    tts_client = texttospeech.TextToSpeechClient()
except Exception as e:
    print(f"Warning: Failed to initialize Google TTS client: {e}")
    tts_client = None

def text_to_audio(text: str, language_code: str) -> str:
    """
    Converts text to audio using Google Cloud TTS.
    Returns the file path to the generated MP3.
    """
    try:
        if not tts_client:
            print("TTS client is not initialized.")
            return None

        # Map language code to voice name
        voice_mapping = {
            "ur": "ur-PK-Standard-A",
            "pa": "pa-Guru-IN-A-Standard",
            "en": "en-US-Neural2-F"
        }

        voice_name = voice_mapping.get(language_code, "ur-PK-Standard-A")
        # Ensure we use valid language code for TTS based on the voice name prefix
        tts_lang_code = "-".join(voice_name.split("-")[:2])

        synthesis_input = texttospeech.SynthesisInput(text=text)

        voice = texttospeech.VoiceSelectionParams(
            language_code=tts_lang_code,
            name=voice_name
        )

        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )

        response = tts_client.synthesize_speech(
            input=synthesis_input, voice=voice, audio_config=audio_config
        )

        # Ensure /tmp/ directory exists
        os.makedirs('/tmp', exist_ok=True)

        timestamp = int(time.time())
        filename = f"voicedoc_reply_{timestamp}.mp3"
        file_path = os.path.join('/tmp', filename)

        with open(file_path, "wb") as out:
            out.write(response.audio_content)

        print(f"Audio content written to file {file_path}")
        return file_path

    except Exception as e:
        print(f"Error in text_to_audio: {e}")
        return None

def host_audio_file(file_path: str) -> str:
    """
    Copies the audio file to a publicly accessible static folder and returns the URL.
    """
    try:
        if not file_path or not os.path.exists(file_path):
            return None

        # Ensure static folder exists
        static_dir = os.path.join(os.getcwd(), 'static')
        os.makedirs(static_dir, exist_ok=True)

        filename = os.path.basename(file_path)
        dest_path = os.path.join(static_dir, filename)

        # Copy the file to static folder
        shutil.copy2(file_path, dest_path)

        # Construct and return the public URL
        # BASE_URL must not have a trailing slash for this to work correctly
        base = BASE_URL.rstrip('/')
        url = f"{base}/static/{filename}"
        return url
    except Exception as e:
        print(f"Error hosting audio file: {e}")
        return None

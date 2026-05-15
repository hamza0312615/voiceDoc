"""
Module for sending text and audio messages via Twilio WhatsApp API.
"""
from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER

# Initialize Twilio client
try:
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
except Exception as e:
    print(f"Warning: Failed to initialize Twilio client: {e}")
    client = None

def send_text_message(to: str, body: str) -> bool:
    """
    Sends a plain text WhatsApp message.
    """
    try:
        if not client:
            return False

        message = client.messages.create(
            body=body,
            from_=TWILIO_WHATSAPP_NUMBER,
            to=to
        )
        print(f"Text message sent to {to}: SID {message.sid}")
        return True
    except Exception as e:
        print(f"Error sending text message to {to}: {e}")
        return False

def send_audio_message(to: str, audio_url: str) -> bool:
    """
    Sends an audio file as a WhatsApp voice note.
    """
    try:
        if not client:
            return False

        message = client.messages.create(
            media_url=[audio_url],
            from_=TWILIO_WHATSAPP_NUMBER,
            to=to
        )
        print(f"Audio message sent to {to}: SID {message.sid}")
        return True
    except Exception as e:
        print(f"Error sending audio message to {to}: {e}")
        return False

def send_whatsapp_message(to: str, text: str, audio_path: str = None, language: str = "ur") -> bool:
    """
    Master send function.
    If audio_path (URL) is provided, sends the voice note.
    Also sends text as fallback message.
    """
    success = False

    # In the context of the requirements, audio_path in this function parameter
    # might actually mean the hosted public URL since Twilio requires a URL.
    # Let's assume audio_path here refers to the URL for sending.
    if audio_path:
        audio_success = send_audio_message(to, audio_path)
        if audio_success:
            success = True

    # Send text as fallback or as the primary if no audio
    text_success = send_text_message(to, text)
    if text_success:
        success = True

    return success

"""
Webhook handler for receiving Twilio WhatsApp messages.
"""
import os
from fastapi import APIRouter, Request, Form, BackgroundTasks
from fastapi.responses import Response

# Import modules
import session_manager
import transcriber
import translator
import ai_brain
import voice_reply
import clinic_finder
import whatsapp
import scheduler

router = APIRouter()

WELCOME_MESSAGE = (
    "Assalam o Alaikum! Main VoiceDoc hun — aapka AI sehat "
    "saathi. Aap mujhe apni taklif voice note mein bata sakte "
    "hain ya likh kar bhej sakte hain. Main aapki madad karunga. "
    "Aaj aap kya mehsoos kar rahe hain?"
)

def process_message_task(
    from_number: str,
    body: str,
    num_media: int,
    media_url: str,
    media_content_type: str,
    latitude: str,
    longitude: str
):
    """
    Background task to process the incoming message.
    """
    try:
        # Get or create session
        session = session_manager.get_or_create_session(from_number)
        user_language = session_manager.get_user_language(from_number)

        # TYPE 4 — KEYWORD COMMANDS
        if body and body.lower() in ["reset", "start over"]:
            session_manager.clear_session(from_number)
            whatsapp.send_text_message(from_number, WELCOME_MESSAGE)
            return

        if body and body.lower() == "help":
            help_message = "Apni taklif bol kar ya likh kar bhejein. Agar location bhejenge to main qareebi clinic dhundunga. Reset karne ke liye 'reset' likhein."
            whatsapp.send_text_message(from_number, help_message)
            return

        # Initialize text to process
        user_text = ""

        # TYPE 3 — LOCATION SHARED
        if latitude and longitude:
            try:
                lat = float(latitude)
                lng = float(longitude)
                result = clinic_finder.get_clinic_message(lat=lat, lng=lng)
                whatsapp.send_text_message(from_number, result)
                return
            except ValueError:
                pass

        # TYPE 1 — VOICE NOTE
        if num_media > 0 and media_content_type and media_content_type.startswith("audio"):
            # 1. Download audio file
            filename = f"incoming_{from_number.replace('whatsapp:', '')}_{os.urandom(4).hex()}.ogg"
            audio_path = transcriber.download_audio(media_url, filename)

            # 2. Transcribe
            if audio_path:
                user_text = transcriber.transcribe_audio(audio_path)
                # Cleanup tmp audio
                try:
                    os.remove(audio_path)
                except Exception as e:
                    print(f"Warning: Could not remove {audio_path}: {e}")

            if not user_text:
                whatsapp.send_text_message(from_number, "Maaf kijiye, main aapki aawaz samajh nahi saka. Dobara koshish karein.")
                return

        # TYPE 2 — TEXT MESSAGE
        elif body:
            user_text = body.strip()

        if not user_text:
            # We didn't get text or audio
            return

        # 3. Detect language
        detected_lang = translator.detect_language(user_text)

        # 4. Update user language in session
        session_manager.update_language(from_number, detected_lang)
        user_language = detected_lang

        # 5. Translate to English
        english_text = translator.translate_to_english(user_text, user_language)

        # 6. Load conversation history
        history = session_manager.get_conversation_history(from_number)

        # 7. Get AI response
        ai_english_response = ai_brain.get_medical_response(english_text, history)

        # 8. Save user message and AI response to database
        session_manager.save_message(from_number, "user", english_text)
        session_manager.save_message(from_number, "assistant", ai_english_response)

        # 9. Translate AI response back to user language
        ai_local_response = translator.translate_from_english(ai_english_response, user_language)

        # 10. Convert to audio
        reply_audio_path = voice_reply.text_to_audio(ai_local_response, user_language)

        # 11. Host audio file
        audio_url = None
        if reply_audio_path:
            audio_url = voice_reply.host_audio_file(reply_audio_path)
            # Cleanup temp generation
            try:
                os.remove(reply_audio_path)
            except Exception as e:
                print(f"Warning: Could not remove {reply_audio_path}: {e}")

        # 12 & 13. Send voice reply & text backup
        whatsapp.send_whatsapp_message(from_number, text=ai_local_response, audio_path=audio_url, language=user_language)

        # 14. Schedule follow-up
        scheduler.schedule_followup(from_number, user_language)

    except Exception as e:
        print(f"Error processing message: {e}")
        whatsapp.send_text_message(from_number, "Maaf kijiye, system mein kuch masla hai. Thori der baad dobara koshish karein.")

@router.post("/webhook")
async def webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    From: str = Form(""),
    Body: str = Form(""),
    NumMedia: str = Form("0"),
    MediaUrl0: str = Form(""),
    MediaContentType0: str = Form(""),
    Latitude: str = Form(""),
    Longitude: str = Form("")
):
    """
    Receives incoming WhatsApp messages from Twilio.
    Returns empty 200 OK immediately to prevent Twilio retry timeout.
    """
    try:
        num_media_int = int(NumMedia)
    except ValueError:
        num_media_int = 0

    # Add processing to background tasks to avoid Twilio timeout (15s)
    background_tasks.add_task(
        process_message_task,
        from_number=From,
        body=Body,
        num_media=num_media_int,
        media_url=MediaUrl0,
        media_content_type=MediaContentType0,
        latitude=Latitude,
        longitude=Longitude
    )

    # Empty TwiML response
    xml_response = '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
    return Response(content=xml_response, media_type="application/xml")

"""
Module for language detection and translation using Google Cloud Translation API.
"""
from google.cloud import translate_v2 as translate
import os

# Initialize translation client
# It implicitly uses GOOGLE_APPLICATION_CREDENTIALS environment variable
try:
    translate_client = translate.Client()
except Exception as e:
    print(f"Warning: Failed to initialize Google Translation client: {e}")
    translate_client = None

def detect_language(text: str) -> str:
    """
    Detects the language of the given text.
    Returns the language code, defaults to "ur" if detection fails.
    """
    try:
        if not translate_client or not text:
            return "ur"

        result = translate_client.detect_language(text)
        language_code = result.get('language')
        return language_code if language_code else "ur"
    except Exception as e:
        print(f"Error detecting language: {e}")
        return "ur"

def translate_to_english(text: str, source_lang: str) -> str:
    """
    Translates text from source_lang to English.
    If the source is already English, returns it as-is.
    """
    try:
        if not translate_client or not text:
            return text

        if source_lang == 'en':
            return text

        result = translate_client.translate(
            text,
            target_language='en',
            source_language=source_lang
        )
        return result.get('translatedText', text)
    except Exception as e:
        print(f"Error translating to English: {e}")
        return text

def translate_from_english(text: str, target_lang: str) -> str:
    """
    Translates English text to target_lang.
    If the target is English, returns it as-is.
    """
    try:
        if not translate_client or not text:
            return text

        if target_lang == 'en':
            return text

        result = translate_client.translate(
            text,
            target_language=target_lang,
            source_language='en'
        )
        return result.get('translatedText', text)
    except Exception as e:
        print(f"Error translating from English: {e}")
        return text

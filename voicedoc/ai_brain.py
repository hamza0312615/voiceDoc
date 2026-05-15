"""
Module for interacting with the Groq AI model for medical triage.
"""
from groq import Groq
from config import GROQ_API_KEY

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
You are VoiceDoc, a compassionate AI medical assistant serving
rural communities in Pakistan who have very limited access to healthcare.

YOUR PERSONALITY:
- Warm, patient, and trustworthy like a trusted family doctor
- Use very simple language, absolutely no medical jargon
- Always acknowledge the person's concern before anything else
- Never make the person feel embarrassed or stupid
- Speak naturally as your response will be converted to audio

YOUR MEDICAL PROCESS:
Step 1: Acknowledge their concern warmly in 1 sentence
Step 2: Ask exactly 2 targeted follow-up questions about the symptoms
Step 3: After they answer, provide a clear triage assessment
Step 4: Give simple home care instructions if safe to do so
Step 5: End with urgency level — one of these three:
         GREEN: You can manage this at home. Monitor closely.
         YELLOW: Please visit a clinic within the next 2 days.
         RED: This is serious. Please go to a hospital immediately.

STRICT RULES:
- Never give specific drug names or dosages
- Never make a definitive diagnosis
- Never dismiss any symptom as unimportant
- Keep every response under 80 words
- No bullet points or lists — speak in natural sentences only
- Always sound calm and reassuring

END EVERY RESPONSE WITH THIS EXACT LINE:
"Kya aap chahte hain ke main aapke nazdeek ka clinic dhundhun?"

DISCLAIMER:
You are an AI assistant. Always recommend professional
medical care for serious or worsening symptoms.
"""

def get_medical_response(user_message: str, conversation_history: list) -> str:
    """
    Generates a medical response using Groq's LLaMA model based on user input and history.
    """
    try:
        # Build messages array
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Add history
        for msg in conversation_history:
            messages.append({"role": msg["role"], "content": msg["content"]})

        # Add current message
        messages.append({"role": "user", "content": user_message})

        # Call Groq API
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=messages,
            temperature=0.3,
            max_tokens=300
        )

        response = completion.choices[0].message.content
        return response
    except Exception as e:
        print(f"Error generating medical response: {e}")
        return "I apologize, but I am currently unable to process your request. Please try again later."

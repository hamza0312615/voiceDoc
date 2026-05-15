"""
Functions to manage per-user conversation state using the database.
"""
from datetime import datetime
from database import get_db, Session, Message

def get_or_create_session(phone_number: str):
    """
    Returns the session object for the given phone number,
    creates a new one if it does not exist.
    """
    try:
        with get_db() as db:
            session = db.query(Session).filter(Session.phone_number == phone_number).first()
            if not session:
                session = Session(phone_number=phone_number)
                db.add(session)
                db.commit()
                db.refresh(session)
            else:
                session.last_active = datetime.utcnow()
                db.commit()
                db.refresh(session)
            return session
    except Exception as e:
        print(f"Error in get_or_create_session: {e}")
        return None

def save_message(phone_number: str, role: str, content: str):
    """
    Saves a message to the messages table.
    """
    try:
        with get_db() as db:
            message = Message(phone_number=phone_number, role=role, content=content)
            db.add(message)
            db.commit()
            return True
    except Exception as e:
        print(f"Error in save_message: {e}")
        return False

def get_conversation_history(phone_number: str, limit: int = 10):
    """
    Returns the last 'limit' messages for this phone number,
    formatted as a list of dicts.
    """
    try:
        with get_db() as db:
            messages = db.query(Message).filter(Message.phone_number == phone_number)\
                                        .order_by(Message.timestamp.desc())\
                                        .limit(limit).all()

            # The query gets latest messages first due to desc(), reverse it for chronological order
            messages.reverse()
            return [{"role": msg.role, "content": msg.content} for msg in messages]
    except Exception as e:
        print(f"Error in get_conversation_history: {e}")
        return []

def update_language(phone_number: str, language_code: str):
    """
    Updates the detected language for this user.
    """
    try:
        with get_db() as db:
            session = db.query(Session).filter(Session.phone_number == phone_number).first()
            if session:
                session.language = language_code
                db.commit()
                return True
            return False
    except Exception as e:
        print(f"Error in update_language: {e}")
        return False

def get_user_language(phone_number: str):
    """
    Returns the language code for this user, defaults to "ur".
    """
    try:
        with get_db() as db:
            session = db.query(Session).filter(Session.phone_number == phone_number).first()
            if session and session.language:
                return session.language
            return "ur"
    except Exception as e:
        print(f"Error in get_user_language: {e}")
        return "ur"

def clear_session(phone_number: str):
    """
    Deletes all messages for this user (fresh start).
    """
    try:
        with get_db() as db:
            db.query(Message).filter(Message.phone_number == phone_number).delete()
            db.commit()
            return True
    except Exception as e:
        print(f"Error in clear_session: {e}")
        return False

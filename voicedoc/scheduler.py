"""
Module for scheduling follow-up messages using APScheduler.
"""
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
import time

# To avoid circular imports, import whatsapp inside the function or lazily
# but we need it for the job execution.
import whatsapp

jobstores = {
    'default': SQLAlchemyJobStore(url='sqlite:///voicedoc.db')
}

scheduler = BackgroundScheduler(jobstores=jobstores)

def send_followup_job(phone_number: str):
    """
    The actual job that gets executed to send the follow-up message.
    """
    try:
        message = (
            "Assalam o Alaikum! VoiceDoc ki taraf se follow-up. "
            "Kal aapne sehat ke baare mein baat ki thi. "
            "Aaj kaisa mehsoos ho raha hai? "
            "Kya tabiyat behtar hai?"
        )
        print(f"Executing follow-up job for {phone_number}")
        whatsapp.send_text_message(phone_number, message)
    except Exception as e:
        print(f"Error executing follow-up job for {phone_number}: {e}")

def schedule_followup(phone_number: str, language: str):
    """
    Schedules a follow-up WhatsApp message 24 hours from now.
    """
    try:
        # Cancel old one if exists
        cancel_followup(phone_number)

        timestamp = int(time.time())
        job_id = f"followup_{phone_number}_{timestamp}"

        # Calculate time 24 hours from now
        run_date = datetime.now() + timedelta(hours=24)

        scheduler.add_job(
            send_followup_job,
            'date',
            run_date=run_date,
            args=[phone_number],
            id=job_id,
            replace_existing=True
        )
        print(f"Scheduled follow-up job {job_id} for {phone_number} at {run_date}")

    except Exception as e:
        print(f"Error scheduling follow-up for {phone_number}: {e}")

def cancel_followup(phone_number: str):
    """
    Cancels any pending follow-up for this phone number.
    """
    try:
        # Find jobs that start with followup_phone_number_
        prefix = f"followup_{phone_number}_"
        jobs = scheduler.get_jobs()
        for job in jobs:
            if job.id.startswith(prefix):
                scheduler.remove_job(job.id)
                print(f"Cancelled job {job.id}")
    except Exception as e:
        print(f"Error cancelling follow-up for {phone_number}: {e}")

def get_scheduler() -> BackgroundScheduler:
    """
    Returns the scheduler instance.
    """
    return scheduler

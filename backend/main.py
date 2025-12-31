import os
from openai import OpenAI
from dotenv import load_dotenv
from text_generator import ConfigHandler, TextGenerator
import resend
from db_handler import SupabaseWrapper
import resend
from services import LessonService, EmailService


load_dotenv(r'backend/config/.env')


def main():
    supabase_url = os.environ.get("SUPABASE_URL")
    supabase_key = os.environ.get("SUPABASE_KEY")
    supabase_wrapper = SupabaseWrapper(supabase_url, supabase_key)
    
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    config = ConfigHandler(dev_mode=False)
    resend.api_key = os.environ.get("RESEND_API_KEY")

    subscribers = supabase_wrapper.fetch_subscribers()

    for subscriber in subscribers:
        print(f"Generating for: {subscriber}")
        try:
            success_msg = {"status": "PENDING", "message": f'Generating: {subscriber["subscriber_id"]}'}
            supabase_wrapper.insert_one("panda_logs", success_msg)

            text_generator = TextGenerator(
                config=config, 
                openai_client=client, 
                subsciber_details = subscriber,
                supabase_wrapper = supabase_wrapper
                )
        
            lesson_service = LessonService(text_generator, supabase_wrapper)
            lesson_data = lesson_service.store_lesson(subscriber)
            print("Lesson data has been generated!")

            email_service = EmailService(subscriber, lesson_data)
            email_msg = email_service.send_lesson()
            print(f"Email has been sent: {email_msg['id']}")

            success_msg = {"status": "COMPLETE", "message": f'Email delivered: {subscriber["subscriber_id"]}'}
            supabase_wrapper.insert_one("panda_logs", success_msg)
        except Exception as e:
            print(f"Error: {e}")
            error_msg = {"status": "ERROR", "message": str(e)}
            supabase_wrapper.insert_one("panda_logs", error_msg)

if __name__ == '__main__':
    main()

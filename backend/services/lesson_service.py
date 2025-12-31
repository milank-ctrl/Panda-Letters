from text_generator import TextGenerator
from db_handler import SupabaseWrapper
from utils import flashcard_uuid

class LessonService:
    def __init__(self, text_generator: TextGenerator, supabase: SupabaseWrapper) -> None:
        self.text_generator = text_generator
        self.supabase = supabase

    def generate_lesson(self) -> dict:
         self.lesson_data = self.text_generator()

    def store_lesson(self, subscriber: dict) -> dict:
        self.generate_lesson()

        if self.lesson_data:
            lesson_data_trans = [
                {
                    **flashcard, 
                    "language": subscriber["language"], 
                    "word_id": str(flashcard_uuid(word=flashcard["word"], language=subscriber["language"]))
                }
                for flashcard in self.lesson_data["flashcards"]
            ]
            
            self.supabase.upsert_bulk(
                table_name="flashcards",
                data_bulk=lesson_data_trans,
                on_conflict="word_id")
            
            user_links = [
                {
                    "user_id": subscriber["subscriber_id"],
                    "word_id": f["word_id"],
                }
                for f in lesson_data_trans
            ]

            self.supabase.upsert_bulk(
                table_name="users_flashcards",
                data_bulk=user_links,
                on_conflict="id")
            
        return self.lesson_data
from tinydb import TinyDB, Query, where


class FlashcardRepository:
    def __init__(self, db_path: str):
        self.db_instance = TinyDB(db_path)
        self.query = Query()

    def insert_one(self, item: dict) -> bool:
        is_exist = self.search_dict(item)

        if not is_exist:
            self.db_instance.insert(item)
            return True

        return False

    def insert_many(self, list_items: list[dict]) -> int:
        unique_items = [
            item for item in list_items
            if not self.search_dict(item)
        ]

        try:
            if unique_items:
                self.db_instance.insert_multiple(list_items)
        except ValueError as e:
            print(f'Could not save the flashcards. Error: {e}')

        return len(unique_items)

    def search_dict(self, search_dict: dict) -> bool:
        return bool(self.db_instance.search(self.query.fragment(search_dict)))

    def fetch_all(self) -> list[dict]:
        return self.db_instance.all()

    def search_item(self, field: str, item: str) -> bool:
        return bool(self.db_instance.search(where(field) == item))

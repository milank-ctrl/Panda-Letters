from supabase import create_client, Client
from postgrest.exceptions import APIError
from postgrest.base_request_builder import APIResponse

class SupabaseWrapper:
    def __init__(self, url, key) -> None:
        self.supabase_client: Client = create_client(url, key)

    
    def fetch_subscribers(self) -> list[dict]:
        try:
            response = (
                self.supabase_client.table("subscribers")
                .select("*")
                .eq("is_active", True)
                .execute()
            )
            response_dict = dict(response)
            return response_dict["data"]
        except APIError as e:
            print(f"Error during select: {e}")


    def insert_one(self, table_name: str, data_dict: dict) -> APIResponse:
        try:
            response = (
                self.supabase_client.table(table_name)
                .insert(data_dict)
                .execute()
            )
            return response
        except APIError as e:
            print(f"Error during insert: {e}")
            return None

    def upsert_bulk(self, table_name: str, data_bulk: list[dict], on_conflict: str, ignore_duplicated: bool = True) -> APIResponse:
        try:
            response = (
                self.supabase_client.table(table_name)
                .upsert(
                    data_bulk,
                    on_conflict=on_conflict,
                    ignore_duplicates=ignore_duplicated
                )
                .execute()
            )
            return response
        except APIError as e:
            print(f"Error during bulk_insert: {e}")
            return None

    
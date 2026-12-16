
import unittest

from database.supabase_client import get_supabase


class TestDatabaseConnection(unittest.TestCase):

    def test_database_connection(self):
        print("\nConnecting to Supabase...")

        supabase = get_supabase()

        self.assertIsNotNone(
            supabase,
            "Supabase client was not initialized."
        )

        print("Supabase client initialized successfully!")

        response = (
            supabase.table("profiles")
            .select("id")
            .limit(1)
            .execute()
        )

        self.assertIsNotNone(response.data)

        print("Database query successful!")
        print("Table: profiles")
        print("Returned records:", len(response.data))
        print("Database connection test passed!")


if __name__ == "__main__":
    unittest.main()

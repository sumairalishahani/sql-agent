
import sqlite3
from typing import List, Tuple, Any, Optional
from contextlib import contextmanager
import os
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

class DatabaseConnection:
    
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = (
            db_path
            or os.getenv("DATABASE_PATH")
            or os.path.join(BASE_DIR, "data", "sample.db")
        )

        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database not found at {self.db_path}")

        print(f"📊 Connected to database: {self.db_path}")

    
    @contextmanager
    def get_connection(self):
        
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()
    
    def execute_query(
        self,
        query: str,
        params: Optional[Tuple] = None
    ) -> List[Tuple[Any, ...]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            columns = [description[0] for description in cursor.description]
            
            results = cursor.fetchall()
            
            return columns, results
    
    def get_table_info(self, table_name: str) -> dict:
        """Get detailed information about a table"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            return {
                "name": table_name,
                "columns": columns,
                "row_count": row_count
            }


if __name__ == "__main__":
    db = DatabaseConnection()
    
    columns, results = db.execute_query("SELECT * FROM customers LIMIT 5")
    
    print(f"\n✅ Query executed successfully!")
    print(f"Columns: {columns}")
    print(f"Results: {len(results)} rows")
    
    for row in results[:3]:
        print(f"  {row}")
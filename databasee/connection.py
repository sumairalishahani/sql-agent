"""
Database Connection Manager

WHY: Centralized database connections with proper error handling
and connection pooling.
"""

import sqlite3
from typing import List, Tuple, Any, Optional
from contextlib import contextmanager
import os
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

class DatabaseConnection:
    """
    Manages SQLite database connections safely.
    
    WHY THIS CLASS:
    - Ensures connections are closed properly
    - Provides consistent error handling
    - Easy to test and mock
    """
    
    def __init__(self, db_path: Optional[str] = None):
    # Use db_path argument, then env variable, then default relative to project root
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
        """
        Context manager for database connections.
        
        WHY CONTEXT MANAGER:
        Automatically closes connection even if error occurs.
        
        Usage:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM customers")
        """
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
        """
        Execute a SELECT query and return results.
        
        Args:
            query: SQL SELECT query
            params: Optional parameters for parameterized queries
            
        Returns:
            List of tuples containing query results
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Get column names
            columns = [description[0] for description in cursor.description]
            
            # Get all results
            results = cursor.fetchall()
            
            return columns, results
    
    def get_table_info(self, table_name: str) -> dict:
        """Get detailed information about a table"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get columns
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            return {
                "name": table_name,
                "columns": columns,
                "row_count": row_count
            }


# Test connection
if __name__ == "__main__":
    db = DatabaseConnection()
    
    # Test query
    columns, results = db.execute_query("SELECT * FROM customers LIMIT 5")
    
    print(f"\n✅ Query executed successfully!")
    print(f"Columns: {columns}")
    print(f"Results: {len(results)} rows")
    
    for row in results[:3]:
        print(f"  {row}")
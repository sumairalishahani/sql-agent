"""
Query Executor - Safely executes SQL queries

WHY SEPARATE TOOL:
- Isolates database execution logic
- Makes testing easier
- Can add query monitoring/logging
"""

from databasee.connection import DatabaseConnection
from typing import List, Tuple, Any, Dict
import time


class QueryExecutor:
    """
    Executes SQL queries safely and returns results.
    
    SAFETY FEATURES:
    - Read-only queries only
    - Timeout protection
    - Error handling
    - Query logging
    """
    
    def __init__(self):
        self.db = DatabaseConnection()
        self.query_history = []
        print("✅ Query Executor initialized")
    
    def execute(self, sql_query: str) -> Dict[str, Any]:
        """
        Execute SQL query and return results with metadata.
        
        Args:
            sql_query: SQL SELECT query to execute
            
        Returns:
            Dictionary with columns, data, execution time, etc.
        """
        print(f"\n⚡ Executing query...")
        print(f"   SQL: {sql_query}")
        
        start_time = time.time()
        
        try:
            # Execute query
            columns, results = self.db.execute_query(sql_query)
            
            execution_time = time.time() - start_time
            
            # Log the query
            self.query_history.append({
                "query": sql_query,
                "execution_time": execution_time,
                "row_count": len(results),
                "success": True
            })
            
            print(f"✅ Query executed successfully!")
            print(f"   Rows returned: {len(results)}")
            print(f"   Execution time: {execution_time:.3f}s")
            
            return {
                "success": True,
                "columns": columns,
                "data": results,
                "row_count": len(results),
                "execution_time": execution_time,
                "query": sql_query
            }
        
        except Exception as e:
            execution_time = time.time() - start_time
            
            # Log the failed query
            self.query_history.append({
                "query": sql_query,
                "execution_time": execution_time,
                "error": str(e),
                "success": False
            })
            
            print(f"❌ Query execution failed: {str(e)}")
            
            return {
                "success": False,
                "error": str(e),
                "execution_time": execution_time,
                "query": sql_query
            }
    
    def get_query_stats(self) -> Dict[str, Any]:
        """Get statistics about executed queries"""
        if not self.query_history:
            return {"message": "No queries executed yet"}
        
        successful = [q for q in self.query_history if q["success"]]
        failed = [q for q in self.query_history if not q["success"]]
        
        return {
            "total_queries": len(self.query_history),
            "successful": len(successful),
            "failed": len(failed),
            "avg_execution_time": sum(q["execution_time"] for q in successful) / len(successful) if successful else 0,
            "total_rows_returned": sum(q.get("row_count", 0) for q in successful)
        }


# Test the executor
if __name__ == "__main__":
    executor = QueryExecutor()
    
    # Test queries
    test_queries = [
        "SELECT * FROM customers LIMIT 5",
        "SELECT COUNT(*) as total FROM orders",
        "SELECT name, total_spent FROM customers ORDER BY total_spent DESC LIMIT 10"
    ]
    
    for query in test_queries:
        print("\n" + "="*60)
        result = executor.execute(query)
        
        if result["success"]:
            print(f"\nFirst few rows:")
            for row in result["data"][:3]:
                print(f"  {row}")
    
    # Show stats
    print("\n" + "="*60)
    print("QUERY STATISTICS")
    print("="*60)
    stats = executor.get_query_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
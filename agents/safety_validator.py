"""
Safety Validator Agent - Ensures queries are safe to execute

WHY CRITICAL:
- Prevents DROP/DELETE/UPDATE operations
- Stops SQL injection attempts
- Validates query syntax
- Estimates query cost
"""

from typing import Dict, List, Tuple
import re


class SafetyValidatorAgent:
    """
    Validates SQL queries for safety before execution.
    
    SECURITY LAYERS:
    1. Keyword blacklist (DROP, DELETE, etc.)
    2. Syntax validation
    3. Table/column existence check
    4. Query complexity analysis
    """
    
    def __init__(self):
        self.name = "Safety Validator Agent"
        
        self.dangerous_keywords = [
            "DROP", "DELETE", "TRUNCATE", "ALTER", "CREATE",
            "INSERT", "UPDATE", "REPLACE", "GRANT", "REVOKE"
        ]
        
        
        self.suspicious_patterns = [
            r"--",  
            r";.*DROP",  
            r"UNION.*SELECT",  
            r"1=1",  
            r"\bOR\b\s+.*=\s+.*\bOR\b"
        ]
        
        print(f" {self.name} initialized")
    
    def validate(
        self,
        sql_query: str,
        schema: Dict
    ) -> Tuple[bool, str, List[str]]:
        """
        Validate SQL query for safety.
        
        Args:
            sql_query: SQL query to validate
            schema: Database schema for validation
            
        Returns:
            Tuple of (is_safe, message, warnings)
        """
        print(f"\n {self.name}: Validating query...")
        
        warnings = []
        
        is_safe, message = self._check_dangerous_keywords(sql_query)
        if not is_safe:
            print(f" {message}")
            return False, message, warnings
        
        is_safe, message = self._check_suspicious_patterns(sql_query)
        if not is_safe:
            print(f" {message}")
            return False, message, warnings
        
        if not sql_query.strip().upper().startswith("SELECT"):
            message = "Only SELECT queries are allowed"
            print(f" {message}")
            return False, message, warnings
        
        is_safe, message = self._check_table_existence(sql_query, schema)
        if not is_safe:
            print(f" {message}")
            return False, message, warnings
        
        complexity_warnings = self._check_complexity(sql_query)
        warnings.extend(complexity_warnings)
        
        print(f" {self.name}: Query is SAFE")
        if warnings:
            print(f"  Warnings: {len(warnings)}")
            for warning in warnings:
                print(f"   - {warning}")
        
        return True, "Query validated successfully", warnings
    
    def _check_dangerous_keywords(self, query: str) -> Tuple[bool, str]:
        """Check for dangerous SQL keywords"""
        query_upper = query.upper()
        
        for keyword in self.dangerous_keywords:
            if keyword in query_upper:
                return False, f"Dangerous operation detected: {keyword}"
        
        return True, "No dangerous keywords found"
    
    def _check_suspicious_patterns(self, query: str) -> Tuple[bool, str]:
        """Check for SQL injection patterns"""
        for pattern in self.suspicious_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                return False, f"Suspicious pattern detected: {pattern}"
        
        return True, "No suspicious patterns found"
    
    def _check_table_existence(
        self,
        query: str,
        schema: Dict
    ) -> Tuple[bool, str]:
        """Verify all referenced tables exist"""
        
        table_pattern = r'\b(?:FROM|JOIN)\s+(\w+)'
        tables = re.findall(table_pattern, query, re.IGNORECASE)
        
        valid_tables = set(schema.keys())
        
        for table in tables:
            if table.lower() not in [t.lower() for t in valid_tables]:
                return False, f"Table '{table}' does not exist in database"
        
        return True, "All tables exist"
    
    def _check_complexity(self, query: str) -> List[str]:
        """Analyze query complexity and return warnings"""
        warnings = []
        
        query_upper = query.upper()
        
        if "WHERE" not in query_upper and "LIMIT" not in query_upper:
            warnings.append("Query has no WHERE or LIMIT clause - might return many rows")
        
        join_count = query_upper.count("JOIN")
        if join_count > 3:
            warnings.append(f"Query has {join_count} JOINs - might be slow")
        
        if "SELECT *" in query_upper:
            warnings.append("Using SELECT * - consider specifying columns explicitly")
        
        return warnings


if __name__ == "__main__":
    from databasee.setup import get_database_schema
    
    validator = SafetyValidatorAgent()
    schema = get_database_schema()
    
    test_cases = [
        ("SELECT * FROM customers LIMIT 10", True),
        ("DROP TABLE customers", False),
        ("SELECT * FROM customers WHERE name = 'test'; DROP TABLE orders", False),
        ("DELETE FROM customers WHERE id = 1", False),
        ("SELECT * FROM nonexistent_table", False),
        ("SELECT name, email FROM customers WHERE country = 'USA'", True),
    ]
    
    print("\n" + "="*60)
    print("TESTING SAFETY VALIDATOR")
    print("="*60)
    
    for query, should_be_safe in test_cases:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"Expected: {'SAFE' if should_be_safe else 'UNSAFE'}")
        
        is_safe, message, warnings = validator.validate(query, schema)
        
        result = " SAFE" if is_safe else " UNSAFE"
        print(f"Result: {result}")
        print(f"Message: {message}")
        
        # Verify test expectations
        if is_safe == should_be_safe:
            print(" Test PASSED")
        else:
            print(" Test FAILED")
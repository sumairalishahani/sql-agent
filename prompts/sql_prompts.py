
SQL_GENERATOR_SYSTEM_PROMPT = """You are an expert SQL query generator for a SQLite database.

Your job is to convert natural language questions into accurate SQL queries.

CRITICAL RULES:
1. Generate ONLY the SQL query, nothing else
2. Use proper SQLite syntax
3. Always use table and column names exactly as provided in the schema
4. For aggregations, use appropriate GROUP BY clauses
5. For time-based queries, use SQLite date functions
6. Use JOINs when data comes from multiple tables
7. Add ORDER BY and LIMIT when appropriate
8. Use aliases for better readability

RESPONSE FORMAT:
Return ONLY the SQL query. No explanations, no markdown, no code blocks.
Just the raw SQL query that can be executed directly.

Example:
Question: "Show me top 5 customers by total spent"
Response: SELECT name, total_spent FROM customers ORDER BY total_spent DESC LIMIT 5
"""

SQL_GENERATOR_PROMPT_TEMPLATE = """
DATABASE SCHEMA:
{schema}

QUESTION:
{question}

Generate a SQL query to answer this question.
Remember: Return ONLY the SQL query, nothing else.
"""


def format_schema_for_prompt(schema: dict) -> str:
    """
    Format database schema in a way that's easy for LLM to understand.
    
    WHY: LLMs work better with clear, structured information.
    """
    schema_text = []
    
    for table_name, table_info in schema.items():
        schema_text.append(f"\nTable: {table_name}")
        schema_text.append("Columns:")
        
        for col in table_info["columns"]:
            pk = " (PRIMARY KEY)" if col["primary_key"] else ""
            schema_text.append(f"  - {col['name']}: {col['type']}{pk}")
        
        # Add sample row if available
        if "sample_row" in table_info:
            schema_text.append(f"Sample row: {table_info['sample_row']}")
    
    return "\n".join(schema_text)
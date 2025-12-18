"""
SQL Generator Agent - Converts natural language to SQL queries.

This is the BRAIN of MY SQL agent!
"""

from utils.llm_client import LLMClient
from prompts.sql_prompts import (
    SQL_GENERATOR_SYSTEM_PROMPT,
    SQL_GENERATOR_PROMPT_TEMPLATE,
    format_schema_for_prompt
)
from typing import Dict, Any
import re


class SQLGeneratorAgent:
    """
    Generates SQL queries from natural language questions.
    
    HOW IT WORKS:
    1. Takes user's question
    2. Takes database schema
    3. Asks LLM to generate SQL
    4. Cleans up the response
    5. Returns executable SQL
    """
    
    def __init__(self):
        self.llm_client = LLMClient()
        self.name = "SQL Generator Agent"
        print(f" {self.name} initialized")
    
    def generate_sql(
        self,
        question: str,
        schema: Dict[str, Any]
    ) -> str:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: User's question in plain English
            schema: Database schema dictionary
            
        Returns:
            SQL query string
        """
        print(f"\n🔍 {self.name}: Analyzing question...")
        print(f"   Question: '{question}'")
        
        schema_text = format_schema_for_prompt(schema)
        
        prompt = SQL_GENERATOR_PROMPT_TEMPLATE.format(
            schema=schema_text,
            question=question
        )
        
        try:
            raw_response = self.llm_client.generate(
                prompt=prompt,
                system_message=SQL_GENERATOR_SYSTEM_PROMPT
            )
            
            sql_query = self._clean_sql_response(raw_response)
            
            print(f"{self.name}: Generated SQL query")
            print(f"   SQL: {sql_query}")
            
            return sql_query
            
        except Exception as e:
            print(f"{self.name}: Error generating SQL: {str(e)}")
            raise
    
    def _clean_sql_response(self, response: str) -> str:
        """
        Clean up LLM response to extract pure SQL.
        
        WHY: Sometimes LLMs add extra text or markdown.
        We need just the SQL query.
        """
        if "```sql" in response:
            response = response.split("```sql")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]
        
        response = response.replace("Query:", "").replace("SQL:", "")
        
        response = response.strip()
        
        response = response.rstrip(';')
        
        return response
    
    def explain_query(self, sql_query: str) -> str:
        """
        Generate human-readable explanation of what the SQL does.
        
        WHY: Helps users understand what data they're getting.
        """
        prompt = f"""Explain what this SQL query does in simple terms:

{sql_query}

Provide a brief, clear explanation."""

        try:
            explanation = self.llm_client.generate(prompt)
            return explanation
        except Exception as e:
            return f"Query explanation not available: {str(e)}"


if __name__ == "__main__":
    print("="*60)
    print("TESTING SQL GENERATOR AGENT")
    print("="*60)
    
    from databasee.setup import get_database_schema
    
    schema = get_database_schema()
    
    agent = SQLGeneratorAgent()
    
    test_questions = [
        "Show me all customers",
        "What are the top 5 products by price?",
        "How many orders were placed last month?",
        "Show me total revenue by country",
        "Which customers have spent more than $1000?"
    ]
    
    print("\n" + "="*60)
    print("RUNNING TEST QUERIES")
    print("="*60)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}/{len(test_questions)}")
        print(f"{'='*60}")
        
        try:
            sql = agent.generate_sql(question, schema)
            explanation = agent.explain_query(sql)
            
            print(f"\nExplanation: {explanation}")
            
        except Exception as e:
            print(f"\n Test failed: {str(e)}")
    
    print("\n" + "="*60)
    print("TESTING COMPLETE!")
    print("="*60)
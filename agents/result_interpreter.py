"""
Result Interpreter Agent - Explains query results in natural language

WHY NEEDED:
- Makes data accessible to non-technical users
- Provides insights beyond raw numbers
- Adds context to results
"""

from utils.llm_client import LLMClient
from typing import List, Tuple, Any, Dict
import json


class ResultInterpreterAgent:
    """
    Interprets SQL query results and generates human-readable insights.
    
    CAPABILITIES:
    - Summarize results in plain English
    - Identify trends and patterns
    - Generate key insights
    - Suggest follow-up questions
    """
    
    def __init__(self):
        self.llm_client = LLMClient(temperature=0.3)  
        self.name = "Result Interpreter Agent"
        print(f" {self.name} initialized")
    
    def interpret(
        self,
        question: str,
        sql_query: str,
        columns: List[str],
        results: List[Tuple[Any, ...]],
        execution_time: float
    ) -> Dict[str, Any]:
        """
        Interpret query results and generate insights.
        
        Args:
            question: Original user question
            sql_query: SQL query that was executed
            columns: Column names from results
            results: Query results
            execution_time: How long query took
            
        Returns:
            Dictionary with summary, insights, and suggestions
        """
        print(f"\n🔍 {self.name}: Analyzing results...")
        
        if not results:
            return {
                "summary": "The query returned no results.",
                "insights": ["No data found matching your criteria."],
                "follow_up_questions": [
                    "Would you like to try a different time period?",
                    "Should we look at related data?"
                ]
            }
        
        sample_results = results[:20]
        results_text = self._format_results_for_llm(columns, sample_results)
        
        prompt = f"""Analyze these SQL query results and provide insights.

ORIGINAL QUESTION: {question}

SQL QUERY: {sql_query}

RESULTS ({len(results)} total rows, showing first {len(sample_results)}):
{results_text}

EXECUTION TIME: {execution_time:.3f} seconds

Provide a JSON response with:
1. "summary": A 2-3 sentence summary of what the data shows
2. "insights": List of 3-5 key insights or observations
3. "follow_up_questions": List of 2-3 relevant follow-up questions the user might ask

Focus on:
- Key trends and patterns
- Notable outliers or anomalies
- Business implications
- Actionable insights"""

        system_message = """You are a data analyst expert at explaining query results.
Provide clear, concise insights that help users understand their data.
Respond ONLY with valid JSON matching the requested format."""

        try:
            response = self.llm_client.generate(prompt, system_message)
            
            interpretation = self._parse_json_response(response)
            
            interpretation["row_count"] = len(results)
            interpretation["execution_time"] = execution_time
            
            print(f" {self.name}: Interpretation complete")
            
            return interpretation
            
        except Exception as e:
            print(f" {self.name}: Error generating interpretation: {str(e)}")
            
            return {
                "summary": f"Query returned {len(results)} rows in {execution_time:.3f} seconds.",
                "insights": [
                    f"Found {len(results)} matching records",
                    f"Data includes columns: {', '.join(columns)}"
                ],
                "follow_up_questions": [
                    "Would you like to see the data visualized?",
                    "Should we filter or sort differently?"
                ],
                "row_count": len(results),
                "execution_time": execution_time
            }
    
    def _format_results_for_llm(
        self,
        columns: List[str],
        results: List[Tuple[Any, ...]]
    ) -> str:
        """Format results as readable text for LLM"""
        lines = []
        
        
        lines.append(" | ".join(columns))
        lines.append("-" * (len(" | ".join(columns))))
        
        for row in results:
            lines.append(" | ".join(str(val) for val in row))
        
        return "\n".join(lines)
    
    def _parse_json_response(self, response: str) -> Dict:
        """Parse JSON from LLM response"""
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]
        
        try:
            return json.loads(response.strip())
        except json.JSONDecodeError:
            return {
                "summary": response[:200],
                "insights": ["Analysis available in summary"],
                "follow_up_questions": []
            }


if __name__ == "__main__":
    from tools.query_executor import QueryExecutor
    
    interpreter = ResultInterpreterAgent()
    executor = QueryExecutor()
    
    question = "Who are our top customers by total spent?"
    sql_query = "SELECT name, email, total_spent FROM customers ORDER BY total_spent DESC LIMIT 10"
    
    print("\n" + "="*60)
    print("TESTING RESULT INTERPRETER")
    print("="*60)
    print(f"\nQuestion: {question}")
    print(f"SQL: {sql_query}")
    
    result = executor.execute(sql_query)
    
    if result["success"]:
        interpretation = interpreter.interpret(
            question=question,
            sql_query=sql_query,
            columns=result["columns"],
            results=result["data"],
            execution_time=result["execution_time"]
        )
        
        print("\n" + "="*60)
        print("INTERPRETATION")
        print("="*60)
        print(f"\n📊 Summary:\n{interpretation['summary']}")
        print(f"\n💡 Insights:")
        for insight in interpretation['insights']:
            print(f"  • {insight}")
        print(f"\n❓ Follow-up Questions:")
        for question in interpretation['follow_up_questions']:
            print(f"  • {question}")
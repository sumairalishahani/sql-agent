

from agents.sql_generator import SQLGeneratorAgent
from agents.safety_validator import SafetyValidatorAgent
from agents.result_interpreter import ResultInterpreterAgent
from agents.visualizer import VisualizationAgent
from tools.query_executor import QueryExecutor
from databasee.setup import get_database_schema
from typing import Dict, Any
import traceback
import os
from dotenv import load_dotenv

load_dotenv()

# Debug: Print paths
print(f"Current directory: {os.getcwd()}")
print(f"Database path from env: {os.getenv('DATABASE_PATH')}")
print(f"Database exists: {os.path.exists(os.getenv('DATABASE_PATH', 'data/sample.db'))}")

class SQLAgent:
    """
    Main SQL Agent that coordinates all sub-agents.
    
    WORKFLOW:
    1. User asks question
    2. SQL Generator creates query
    3. Safety Validator checks it
    4. Query Executor runs it
    5. Result Interpreter explains it
    6. Visualizer creates chart
    """
    
    def __init__(self):
        print("\n" + "="*60)
        print("🚀 INITIALIZING SQL AGENT")
        print("="*60)
        
        # Load database schema
        self.schema = get_database_schema()
        print(f"\n📊 Database schema loaded: {len(self.schema)} tables")
        
        # Initialize all agents
        self.sql_generator = SQLGeneratorAgent()
        self.safety_validator = SafetyValidatorAgent()
        self.query_executor = QueryExecutor()
        self.result_interpreter = ResultInterpreterAgent()
        self.visualizer = VisualizationAgent()
        
        print("\n✅ SQL Agent ready!")
        print("="*60 + "\n")
    
    def process_question(self, question: str) -> Dict[str, Any]:
        """
        Process a natural language question end-to-end.
        
        Args:
            question: User's question in plain English
            
        Returns:
            Complete results with SQL, data, insights, and visualization
        """
        print("\n" + "="*60)
        print(f"❓ QUESTION: {question}")
        print("="*60)
        
        result = {
            "question": question,
            "success": False
        }
        
        try:
            # Step 1: Generate SQL
            print("\n🔄 Step 1: Generating SQL query...")
            sql_query = self.sql_generator.generate_sql(question, self.schema)
            
            if not sql_query:
                result["error"] = "Failed to generate SQL query"
                print(f"❌ {result['error']}")
                return result
            
            result["sql_query"] = sql_query
            print(f"✅ SQL generated: {sql_query[:100]}...")
            
            # Step 2: Validate safety
            print("\n🔄 Step 2: Validating query safety...")
            is_safe, message, warnings = self.safety_validator.validate(
                sql_query,
                self.schema
            )
            
            if not is_safe:
                result["error"] = f"Query validation failed: {message}"
                print(f"❌ {result['error']}")
                return result
            
            result["warnings"] = warnings
            print(f"✅ Query validated successfully")
            
            # Step 3: Execute query
            print("\n🔄 Step 3: Executing query...")
            execution_result = self.query_executor.execute(sql_query)
            
            if not execution_result["success"]:
                result["error"] = execution_result.get("error", "Query execution failed")
                print(f"❌ {result['error']}")
                return result
            
            result["columns"] = execution_result["columns"]
            result["data"] = execution_result["data"]
            result["row_count"] = execution_result["row_count"]
            result["execution_time"] = execution_result["execution_time"]
            print(f"✅ Query executed: {result['row_count']} rows returned")
            
            # Step 4: Interpret results
            print("\n🔄 Step 4: Interpreting results...")
            interpretation = self.result_interpreter.interpret(
                question=question,
                sql_query=sql_query,
                columns=execution_result["columns"],
                results=execution_result["data"],
                execution_time=execution_result["execution_time"]
            )
            
            result["interpretation"] = interpretation
            print(f"✅ Results interpreted")
            
            # Step 5: Create visualization
            print("\n🔄 Step 5: Creating visualization...")
            if execution_result["data"]:
                figure = self.visualizer.create_visualization(
                    columns=execution_result["columns"],
                    results=execution_result["data"]
                )
                result["visualization"] = figure
                print(f"✅ Visualization created")
            
            result["success"] = True
            
            print("\n✅ Question processed successfully!")
            print("="*60 + "\n")
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            print(f"\n❌ Error processing question: {str(e)}")
            print("\n🔍 Full traceback:")
            traceback.print_exc()
            print("="*60 + "\n")
            return result


# Test the complete agent
if __name__ == "__main__":
    agent = SQLAgent()
    
    # Test questions
    test_questions = [
        "Who are the top 5 customers by total spending?",
        "How many products do we have in each category?",
        "What is the total revenue from completed orders?",
    ]
    
    for question in test_questions:
        result = agent.process_question(question)
        
        if result["success"]:
            print(f"\n{'='*60}")
            print("✅ SUCCESS - RESULTS")
            print(f"{'='*60}")
            print(f"\n📊 SQL Query:\n{result['sql_query']}")
            print(f"\n📈 Rows returned: {result['row_count']}")
            print(f"\n💡 Summary:\n{result['interpretation']['summary']}")
            print(f"\nInsights:")
            for insight in result['interpretation']['insights']:
                print(f"  • {insight}")
            
            if result['data']:
                print(f"\n📋 First 3 rows:")
                for row in result['data'][:3]:
                    print(f"  {row}")
        else:
            print(f"\n{'='*60}")
            print(f"❌ FAILED")
            print(f"{'='*60}")
            print(f"Error: {result.get('error')}")
            if 'sql_query' in result:
                print(f"SQL was: {result['sql_query']}")
        
        print("\n" + "="*60 + "\n")

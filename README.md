# 🤖 SQL Agent - Natural Language to SQL

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Latest-orange)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Working-brightgreen)]()

An AI-powered multi-agent system that converts natural language questions into SQL queries, executes them safely, interprets results, and generates visualizations.

---

## 🎯 Features

- **Natural Language Processing:** Ask questions in plain English  
- **Intelligent SQL Generation:** AI converts questions to SQL  
- **Safety Validation:** Prevents dangerous operations (DROP, DELETE, UPDATE, etc.)  
- **Query Execution:** Safely runs queries against your database  
- **Result Interpretation:** AI summarizes results and provides actionable insights  
- **Automatic Visualization:** Generates charts and tables automatically  
- **Interactive UI:** Streamlit interface with query history and CSV download  
- **Query History:** Track past queries and results  
- **Follow-up Suggestions:** AI recommends next questions  

---

## 🏗️ Architecture

![SQL Agent Architecture](C:/Users/shaha/Downloads/workflow.png)


🚀 Quick Start
1. Clone & Install
git clone https://github.com/your-github/sql-agent.git
cd sql-agent
python -m venv venv
# Linux/Mac
source venv/bin/activate
# Windows
venv\Scripts\activate
pip install -r requirements.txt


2. Configure API Keys

Create .env:

GROQ_API_KEY="your_key"
OR
OPENAI_API_KEY="your_key"

LLM_TEMPERATURE=0.0  
MAX_TOKENS=2000

DATABASE_PATH="data/sample.db"

3. Create Sample Database

python src/database/setup.py

4. Run the Streamlit UI
streamlit run ui/app.py

📊 Example Questions

"Show top 10 customers by revenue"

"How many orders per country?"

"What are the best-selling products?"

"Show revenue trend by month"

"Who are the top 5 customers by total spending?"

"How many products do we have in each category?"


🛡️ Safety Features

Read-only queries (SELECT only)

Keyword blacklist (DROP, DELETE, UPDATE, INSERT, etc.)

SQL injection prevention (pattern detection)

Table existence validation

Query complexity analysis with warnings

Suspicious pattern detection


🎨 Customization
Add Your Own Database

Replace data/sample.db with your databasee and update schema:

from databasee.setup import get_database_schema
schema = get_database_schema("your_database.db")

💡 Technical Stack

Agents & LLMs: LangGraph + Groq/OpenAI

Database: SQLite

Visualization: Plotly

UI: Streamlit

Data Handling: Pandas

Python Version: 3.10+ recommended


Contributing

This project demonstrates:

AI agent orchestration

LLM prompt engineering

Safe SQL generation

Automatic data visualization

## 👨‍💻 Author

**Sumair Ali Shahani**  
GitHub: [sumairalishahani](https://github.com/sumairalishahani)

import streamlit as st
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from main import SQLAgent
import pandas as pd

st.set_page_config(
    page_title="SQL Agent - Natural Language to SQL",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
    }
    .warning-box {
        padding: 1rem;
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_agent():
    return SQLAgent()

def main():
    st.markdown('<h1 class="main-header">🤖 SQL Agent</h1>', unsafe_allow_html=True)
    st.markdown("### Ask questions about your data in plain English!")
    
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        This SQL Agent converts your natural language questions into SQL queries.
        
        **Features:**
        - 🧠 AI-powered SQL generation
        - 🛡️ Safety validation
        - 📊 Automatic visualizations
        - 💡 Intelligent insights
        
        **Example Questions:**
        - "Show top 10 customers by revenue"
        - "How many orders per country?"
        - "What are the best selling products?"
        - "Show revenue trend by month"
        """)
        
        st.divider()
        
        st.header("📊 Database Info")
        
        try:
            agent = get_agent()
            
            for table_name, table_info in agent.schema.items():
                with st.expander(f"📁 {table_name}"):
                    st.write(f"**Columns:** {len(table_info['columns'])}")
                    for col in table_info['columns']:
                        st.text(f"  • {col['name']} ({col['type']})")
        except Exception as e:
            st.error(f"Error loading database info: {str(e)}")
    
    # Main area
    try:
        agent = get_agent()
    except Exception as e:
        st.error(f"❌ Failed to initialize SQL Agent: {str(e)}")
        st.info("💡 Make sure the database file exists at: data/sample.db")
        st.stop()
    
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    
    st.subheader("💬 Ask a Question")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Top Customers", use_container_width=True):
            st.session_state.current_question = "Show me the top 10 customers by total spending"
    
    with col2:
        if st.button("📦 Products by Category", use_container_width=True):
            st.session_state.current_question = "How many products are in each category?"
    
    with col3:
        if st.button("💰 Total Revenue", use_container_width=True):
            st.session_state.current_question = "What is the total revenue from all completed orders?"
    
    question = st.text_input(
        "Your Question:",
        value=st.session_state.get('current_question', ''),
        placeholder="e.g., Who are the top customers by total spending?",
        key="question_input"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        process_btn = st.button("🚀 Ask", type="primary", use_container_width=True)
    with col2:
        clear_btn = st.button("🗑️ Clear History", use_container_width=True)
    
    if clear_btn:
        st.session_state.query_history = []
        st.rerun()
    
    if process_btn and question:
        with st.spinner("🤔 Thinking..."):
            result = agent.process_question(question)
            
            st.session_state.query_history.append({
                'question': question,
                'result': result
            })
    
    if st.session_state.query_history:
        st.divider()
        st.subheader("📋 Results")
        
        latest = st.session_state.query_history[-1]
        question = latest['question']
        result = latest['result']
        
        st.markdown(f"**Question:** {question}")
        
        if result['success']:
            st.markdown("**Generated SQL:**")
            st.code(result['sql_query'], language='sql')
            
            if result.get('warnings'):
                with st.expander("⚠️ Warnings"):
                    for warning in result['warnings']:
                        st.warning(warning)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Rows Returned", result['row_count'])
            with col2:
                st.metric("Execution Time", f"{result['execution_time']:.3f}s")
            
            st.markdown("### 💡 Insights")
            
            interpretation = result['interpretation']
            
            st.markdown(f"**Summary:** {interpretation['summary']}")
            
            st.markdown("**Key Insights:**")
            for insight in interpretation['insights']:
                st.markdown(f"- {insight}")
            
            if interpretation.get('follow_up_questions'):
                with st.expander("❓ Follow-up Questions"):
                    for q in interpretation['follow_up_questions']:
                        if st.button(q, key=f"followup_{hash(q)}"):
                            st.session_state.current_question = q
                            st.rerun()
            
            if result.get('visualization'):
                st.markdown("### 📊 Visualization")
                st.plotly_chart(result['visualization'], use_container_width=True)
            
            if result['data']:
                with st.expander("📋 View Data Table"):
                    df = pd.DataFrame(result['data'], columns=result['columns'])
                    st.dataframe(df, use_container_width=True)
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv"
                    )
        
        else:
            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        if len(st.session_state.query_history) > 1:
            st.divider()
            with st.expander(f"📜 Query History ({len(st.session_state.query_history)} queries)"):
                for i, item in enumerate(reversed(st.session_state.query_history[:-1]), 1):
                    st.markdown(f"**{i}.** {item['question']}")
                    if item['result']['success']:
                        st.code(item['result']['sql_query'], language='sql')
                    else:
                        st.error(item['result'].get('error'))
                    st.divider()

if __name__ == "__main__":
    main()

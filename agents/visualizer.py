"""
Visualization Agent - Creates charts from query results

WHY VISUALIZATIONS:
- Easier to understand patterns
- More engaging than tables
- Professional presentation
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import List, Tuple, Any, Optional
import pandas as pd


class VisualizationAgent:
    
    def __init__(self):
        self.name = "Visualization Agent"
        print(f" {self.name} initialized")
    
    def create_visualization(
        self,
        columns: List[str],
        results: List[Tuple[Any, ...]],
        chart_type: Optional[str] = None
    ) -> go.Figure:
        """
        Create appropriate visualization for the results.
        
        Args:
            columns: Column names
            results: Query results
            chart_type: Optional specific chart type
            
        Returns:
            Plotly figure object
        """
        print(f"\n📊 {self.name}: Creating visualization...")
        
        df = pd.DataFrame(results, columns=columns)
        
        if chart_type is None:
            chart_type = self._detect_chart_type(df)
        
        print(f"   Chart type: {chart_type}")
        
        # Create appropriate chart
        if chart_type == "bar":
            fig = self._create_bar_chart(df)
        elif chart_type == "line":
            fig = self._create_line_chart(df)
        elif chart_type == "pie":
            fig = self._create_pie_chart(df)
        else:
            fig = self._create_table(df)
        
        print(f" {self.name}: Visualization created")
        
        return fig
    
    def _detect_chart_type(self, df: pd.DataFrame) -> str:
        """
        Auto-detect best chart type based on data.
        
        LOGIC:
        - 1 column = pie chart (if categorical)
        - 2 columns with dates = line chart
        - 2 columns = bar chart
        - Many columns = table
        """
        num_cols = len(df.columns)
        
        if num_cols == 1:
            return "table"
        
        if num_cols == 2:
            if pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
                try:
                    pd.to_datetime(df.iloc[:, 0])
                    return "line"
                except:
                    return "bar"
            return "table"
        
        if num_cols <= 5 and len(df) <= 20:
            return "bar"
        
        return "table"
    
    def _create_bar_chart(self, df: pd.DataFrame) -> go.Figure:
        """Create bar chart"""
        x_col = df.columns[0]
        y_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            title=f"{y_col} by {x_col}",
            template="plotly_white"
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=False,
            height=500
        )
        
        return fig
    
    def _create_line_chart(self, df: pd.DataFrame) -> go.Figure:
        """Create line chart for time series"""
        x_col = df.columns[0]
        y_col = df.columns[1]
        
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            title=f"{y_col} over {x_col}",
            template="plotly_white"
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=False,
            height=500
        )
        
        fig.update_traces(mode='lines+markers')
        
        return fig
    
    def _create_pie_chart(self, df: pd.DataFrame) -> go.Figure:
        """Create pie chart for distributions"""
        names_col = df.columns[0]
        values_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        fig = px.pie(
            df,
            names=names_col,
            values=values_col,
            title=f"Distribution of {values_col}",
            template="plotly_white"
        )
        
        fig.update_layout(height=500)
        
        return fig
    
    def _create_table(self, df: pd.DataFrame) -> go.Figure:
        """Create interactive table"""
        fig = go.Figure(data=[go.Table(
            header=dict(
                values=list(df.columns),
                fill_color='paleturquoise',
                align='left',
                font=dict(size=12, color='black')
            ),
            cells=dict(
                values=[df[col] for col in df.columns],
                fill_color='lavender',
                align='left',
                font=dict(size=11)
            )
        )])
        
        fig.update_layout(
            title="Query Results",
            height=min(500, 50 + len(df) * 30)
        )
        
        return fig


if __name__ == "__main__":
    from tools.query_executor import QueryExecutor
    
    visualizer = VisualizationAgent()
    executor = QueryExecutor()
    
    test_queries = [
        ("Bar Chart", "SELECT category, COUNT(*) as count FROM products GROUP BY category"),
        ("Top 10", "SELECT name, total_spent FROM customers ORDER BY total_spent DESC LIMIT 10"),
    ]
    
    for title, query in test_queries:
        print("\n" + "="*60)
        print(f"Testing: {title}")
        print("="*60)
        
        result = executor.execute(query)
        
        if result["success"]:
            fig = visualizer.create_visualization(
                columns=result["columns"],
                results=result["data"]
            )
            
            filename = f"test_{title.lower().replace(' ', '_')}.html"
            fig.write_html(filename)
            print(f"\n Visualization saved to {filename}")
            print(f"   Open in browser to view")
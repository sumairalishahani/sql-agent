"""
LLM Client - Handles all communication with OpenAI/Anthropic

WHY: Centralized LLM access makes it easy to:
- Switch between providers
- Add error handling
- Track token usage
- Implement retries
"""

from typing import Optional, List, Dict
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain.messages import HumanMessage, SystemMessage
import os
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    """
    Universal LLM client that works with both Groq and OpenAI.
    
    WHY TEMPERATURE=0:
    For SQL generation, we want deterministic output.
    Same question should always generate same SQL.
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: float = 0.0,  
        max_tokens: int = 2000
    ):
        self.model_name = model_name or os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = self._initialize_client()
        
        print(f" LLM Client initialized: {self.model_name}")
    
    def _initialize_client(self):
        """Initialize the appropriate LLM based on model name"""
        if any(x in self.model_name.lower() for x in ["llama", "mixtral", "gemma"]):
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY not found in .env")
            
            return ChatGroq(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                api_key=api_key
            )
        
        elif "gpt" in self.model_name.lower():
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in .env")
            
            return ChatOpenAI(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                api_key=api_key
            )
        
        else:
            raise ValueError(f"Unsupported model: {self.model_name}")
    
    def generate(
        self,
        prompt: str,
        system_message: Optional[str] = None
    ) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The user's question/request
            system_message: Instructions for how the LLM should behave
            
        Returns:
            LLM's response as string
        """
        messages = []
        
        if system_message:
            messages.append(SystemMessage(content=system_message))
        
        messages.append(HumanMessage(content=prompt))
        
        try:
            response = self.client.invoke(messages)
            return response.content
        
        except Exception as e:
            raise Exception(f"LLM generation failed: {str(e)}")


if __name__ == "__main__":
    print("Testing LLM Client...")
    
    client = LLMClient()
    
    response = client.generate(
        prompt="Say 'LLM Client working!' if you can read this.",
        system_message="You are a helpful assistant."
    )
    
    print(f"\n Response: {response}")
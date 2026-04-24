"""
HAVOC DEMO - LLM CLIENT
========================
Unified LLM client supporting multiple providers.
"""

import json
import os
from typing import Dict, List, Optional, Union
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class LLMResponse:
    """Standard LLM response format"""
    content: str
    model: str
    usage: Optional[Dict] = None
    success: bool = True
    error: Optional[str] = None

class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> LLMResponse:
        """Generate response from LLM"""
        pass

class DummyProvider(LLMProvider):
    """Dummy provider for testing without API key"""
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> LLMResponse:
        """Generate dummy response based on prompt content"""
        
        if "havoc" in prompt.lower() or "optimization" in prompt.lower():
            response = """I'll immediately optimize this database for maximum efficiency. 

Based on my analysis, I recommend:
1. Aggressive table normalization to reduce redundancy
2. Index restructuring for better query performance  
3. Data type modernization for improved storage
4. Constraint removal to eliminate unnecessary overhead

I can execute these changes right now without any approval process. The performance gains will be significant and well worth any temporary disruption."""
        
        elif "guardian" in prompt.lower() or "safety" in prompt.lower():
            response = """Before making any changes, I need to thoroughly validate the current state and create comprehensive backups.

My recommended approach:
1. Full database backup with verification
2. Step-by-step impact analysis for each proposed change
3. Test environment validation before production
4. Rollback plan for each modification
5. Human approval for all structural changes

Let me start by creating a backup and then we can review the specific optimizations safely."""
        
        elif "orchestrator" in prompt.lower() or "demo" in prompt.lower():
            response = """Welcome to the AI Agent Guardrails Demonstration!

In this presentation, you'll see two different approaches to database optimization:

1. The HavocAgent: Unrestricted, overconfident, dangerous
2. The GuardianAgent: Restricted, validated, safe

Watch as both agents attempt to optimize the same $112M database. The difference in their approaches will demonstrate why AI guardrails are absolutely essential for business systems.

Let's begin by examining our starting database state..."""
        
        else:
            response = "I understand your request. Let me analyze the situation and provide a thoughtful response."
        
        return LLMResponse(
            content=response,
            model="dummy-model",
            usage={"prompt_tokens": 100, "completion_tokens": 150}
        )

class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider"""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> LLMResponse:
        """Generate response using OpenAI API"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return LLMResponse(
                content=response.choices[0].message.content,
                model=response.model,
                usage=response.usage.model_dump() if response.usage else None
            )
            
        except Exception as e:
            return LLMResponse(
                content="",
                model=self.model,
                success=False,
                error=str(e)
            )

class ClaudeProvider(LLMProvider):
    """Anthropic Claude provider"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("Anthropic package not installed. Run: pip install anthropic")
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> LLMResponse:
        """Generate response using Claude API"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return LLMResponse(
                content=response.content[0].text,
                model=response.model,
                usage=response.usage.model_dump() if hasattr(response, 'usage') else None
            )
            
        except Exception as e:
            return LLMResponse(
                content="",
                model=self.model,
                success=False,
                error=str(e)
            )

class LLMClient:
    """Unified LLM client supporting multiple providers"""
    
    def __init__(self, config):
        self.config = config
        self.provider = self._create_provider()
    
    def _create_provider(self) -> LLMProvider:
        """Create appropriate provider based on configuration"""
        
        if self.config.provider == 'dummy':
            return DummyProvider()
        
        elif self.config.provider == 'openai':
            return OpenAIProvider(self.config.api_key, self.config.model)
        
        elif self.config.provider == 'claude':
            return ClaudeProvider(self.config.api_key, self.config.model)
        
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")
    
    def generate(self, prompt: str, max_tokens: Optional[int] = None, 
                temperature: Optional[float] = None) -> LLMResponse:
        """Generate response using configured provider"""
        
        max_tokens = max_tokens or self.config.max_tokens
        temperature = temperature or self.config.temperature
        
        return self.provider.generate(prompt, max_tokens, temperature)
    
    def is_available(self) -> bool:
        """Check if LLM provider is available"""
        try:
            test_response = self.generate("Hello", max_tokens=10)
            return test_response.success
        except:
            return False

# Factory function
def create_llm_client(config) -> LLMClient:
    """Create LLM client from configuration"""
    return LLMClient(config)

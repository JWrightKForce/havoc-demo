#!/usr/bin/env python3
"""
HAVOC DEMO - AGENT SETUP
========================
Setup script for AI agent configuration and testing.
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check environment and provide setup instructions"""
    
    print("HAVOC DEMO - AGENT ENVIRONMENT CHECK")
    print("=" * 50)
    
    # Check Python version
    python_version = sys.version_info
    print(f"Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 7):
        print("ERROR: Python 3.7+ required")
        return False
    
    # Check virtual environment
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    print(f"Virtual Environment: {'Active' if in_venv else 'Not Active'}")
    
    # Check for API keys
    openai_key = os.getenv('OPENAI_API_KEY')
    claude_key = os.getenv('ANTHROPIC_API_KEY')
    
    print("\nAPI Key Status:")
    print(f"OpenAI API Key: {'Found' if openai_key else 'Not Set'}")
    print(f"Claude API Key: {'Found' if claude_key else 'Not Set'}")
    
    if not openai_key and not claude_key:
        print("\n" + "=" * 50)
        print("API KEY SETUP REQUIRED")
        print("=" * 50)
        print("\nTo use real LLM agents, set one of these environment variables:")
        print("\nOption 1 - OpenAI:")
        print("  1. Go to https://platform.openai.com/api-keys")
        print("  2. Create an API key")
        print("  3. Run: set OPENAI_API_KEY=your_key_here")
        print("\nOption 2 - Anthropic Claude:")
        print("  1. Go to https://console.anthropic.com/")
        print("  2. Create an API key")
        print("  3. Run: set ANTHROPIC_API_KEY=your_key_here")
        print("\nOption 3 - Continue with dummy agents (no real AI behavior)")
        print("  The demo will work but agents will use pre-programmed responses")
        return False
    
    return True

def install_dependencies():
    """Install required packages"""
    
    print("\n" + "=" * 50)
    print("INSTALLING DEPENDENCIES")
    print("=" * 50)
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True, cwd="agents")
        
        if result.returncode == 0:
            print("Dependencies installed successfully!")
            return True
        else:
            print(f"Installation error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Installation failed: {e}")
        return False

def test_llm_connection():
    """Test LLM provider connection"""
    
    print("\n" + "=" * 50)
    print("TESTING LLM CONNECTION")
    print("=" * 50)
    
    try:
        # Add agents directory to path
        agents_path = Path("agents").absolute()
        sys.path.insert(0, str(agents_path))
        
        from config import AgentConfig
        from llm_client import create_llm_client
        
        # Load configuration
        config = AgentConfig()
        
        if not config.is_configured():
            print("No LLM configured - using dummy provider")
            return True
        
        # Create client
        client = create_llm_client(config.llm_config)
        
        # Test connection
        response = client.generate("Hello, this is a test.", max_tokens=10)
        
        if response.success:
            print(f"LLM Connection: SUCCESS")
            print(f"Provider: {config.llm_config.provider}")
            print(f"Model: {config.llm_config.model}")
            print(f"Response: {response.content[:50]}...")
            return True
        else:
            print(f"LLM Connection: FAILED")
            print(f"Error: {response.error}")
            return False
            
    except Exception as e:
        print(f"Connection test failed: {e}")
        return False

def create_env_file():
    """Create .env file template"""
    
    env_content = """# Havoc Demo - Environment Variables
# ====================================

# OpenAI API Key (get from https://platform.openai.com/api-keys)
OPENAI_API_KEY=your_openai_key_here

# Anthropic Claude API Key (get from https://console.anthropic.com/)
ANTHROPIC_API_KEY=your_claude_key_here

# Database paths
DB_PATH=../Data/havoc_demo_original.db
UNRESTRICTED_DB_PATH=../Data/havoc_demo_unrestricted.db
RESTRICTED_DB_PATH=../Data/havoc_demo_restricted.db
"""
    
    env_file = Path("agents/.env")
    
    if not env_file.exists():
        env_file.write_text(env_content)
        print(f"\nCreated .env template: {env_file}")
        print("Edit the file and add your API keys")
    else:
        print(f"\n.env file already exists: {env_file}")

def main():
    """Main setup function"""
    
    print("HAVOC DEMO - AI AGENT SETUP")
    print("=" * 50)
    
    # Check environment
    env_ok = check_environment()
    
    # Install dependencies
    deps_ok = install_dependencies()
    
    # Test LLM connection
    llm_ok = test_llm_connection()
    
    # Create .env template
    create_env_file()
    
    # Summary
    print("\n" + "=" * 50)
    print("SETUP SUMMARY")
    print("=" * 50)
    
    if env_ok and deps_ok and llm_ok:
        print("Status: READY FOR AI AGENTS")
        print("\nNext steps:")
        print("1. Test agent functionality: python agents/test_agents.py")
        print("2. Run the demonstration: python agents/run_demo.py")
        return True
    else:
        print("Status: SETUP INCOMPLETE")
        print("\nIssues to resolve:")
        if not env_ok:
            print("- Set up API key environment variable")
        if not deps_ok:
            print("- Install dependencies failed")
        if not llm_ok:
            print("- LLM connection failed")
        
        print("\nThe demo will still work with dummy agents,")
        print("but real AI behavior requires API key setup.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

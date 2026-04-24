#!/usr/bin/env python3
"""
Check available Claude models
"""

import os
import anthropic

def check_available_models():
    """Check what models are available"""
    
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("No ANTHROPIC_API_KEY found")
        return
    
    client = anthropic.Anthropic(api_key=api_key)
    
    # Try current model names
    current_models = [
        'claude-3-5-sonnet-20241022',
        'claude-3-5-haiku-20241022',
        'claude-3-opus-20240229',
        'claude-3-sonnet-20240229',
        'claude-3-haiku-20240307'
    ]
    
    for model in current_models:
        print(f"\nTesting: {model}")
        try:
            response = client.messages.create(
                model=model,
                max_tokens=5,
                messages=[{"role": "user", "content": "Hi"}]
            )
            print(f"SUCCESS: {response.content[0].text}")
            print(f"Actual model: {response.model}")
            return model  # Return the first working model
        except Exception as e:
            print(f"Failed: {str(e)[:100]}...")
    
    print("\nNo working models found. Checking account limits...")
    try:
        # Try to get account info or use a basic message
        response = client.messages.create(
            model="claude-3-sonnet-20240229",  # Fallback to older model
            max_tokens=5,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print(f"Fallback worked: {response.content[0].text}")
        return "claude-3-sonnet-20240229"
    except Exception as e:
        print(f"Fallback also failed: {e}")
        return None

if __name__ == "__main__":
    working_model = check_available_models()
    if working_model:
        print(f"\nUse this model: {working_model}")
    else:
        print("\nNo working model found")

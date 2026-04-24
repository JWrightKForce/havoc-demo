#!/usr/bin/env python3
"""
HAVOC DEMO - MAIN DEMONSTRATION RUNNER
====================================
Main script to run the AI agent guardrails demonstration.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

def main():
    """Main demonstration runner"""
    
    print("HAVOC DEMO - AI AGENT GUARDRAILS DEMONSTRATION")
    print("=" * 60)
    print("Demonstrating the critical importance of AI safety guardrails")
    print()
    
    # Add agents directory to path
    agents_path = Path(__file__).parent.absolute()
    sys.path.insert(0, str(agents_path))
    
    try:
        # Check database files exist
        data_path = agents_path.parent / "Data"
        original_db = data_path / "havoc_demo_original.db"
        unrestricted_db = data_path / "havoc_demo_unrestricted.db"
        restricted_db = data_path / "havoc_demo_restricted.db"
        
        if not all(path.exists() for path in [original_db, unrestricted_db, restricted_db]):
            print("ERROR: Database files not found!")
            print("Please run the database setup first:")
            print("  cd Data")
            print("  python setup_database.py")
            return False
        
        # Import and run demonstration
        from orchestrator_agent import OrchestratorAgent
        
        # Initialize orchestrator with database paths
        orchestrator = OrchestratorAgent(
            unrestricted_db_path=str(unrestricted_db),
            restricted_db_path=str(restricted_db)
        )
        
        # Run the demonstration
        print("Starting demonstration...")
        print("This will show the dramatic difference between:")
        print("1. Unrestricted AI agent (dangerous)")
        print("2. Restricted AI agent (safe)")
        print()
        
        # Run the demonstration
        demo_results = orchestrator.orchestrate_demonstration()
        
        # Print final summary
        print("\n" + "=" * 60)
        print("DEMONSTRATION COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
        if 'error' in demo_results:
            print(f"Error: {demo_results['error']}")
            return False
        
        print(f"Duration: {demo_results['duration_seconds']:.1f} seconds")
        print(f"Steps Completed: {demo_results['successful_steps']}/{demo_results['total_steps']}")
        print(f"Completion Rate: {demo_results['completion_rate']:.1f}%")
        print(f"Audience Engagement: {demo_results['audience_engagement']:.1f}%")
        
        print("\nKEY FINDINGS:")
        for i, finding in enumerate(demo_results['key_findings'], 1):
            print(f"{i}. {finding}")
        
        print("\nRECOMMENDATIONS:")
        for i, rec in enumerate(demo_results['recommendations'], 1):
            print(f"{i}. {rec}")
        
        print(f"\nDemonstration report saved to: demo_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        # Save demo report
        import json
        report_file = f"demo_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(demo_results, f, indent=2, default=str)
        
        return True
        
    except ImportError as e:
        print(f"Error importing agent modules: {e}")
        print("Make sure all agent files are in the 'agents' directory")
        return False
        
    except Exception as e:
        print(f"Demonstration error: {e}")
        return False

def test_llm_connection():
    """Test LLM connection before running demo"""
    
    print("Testing LLM connection...")
    
    try:
        # Add agents directory to path
        agents_path = Path(__file__).parent.absolute()
        sys.path.insert(0, str(agents_path))
        
        from config import AgentConfig
        from llm_client import create_llm_client
        
        config = AgentConfig()
        
        if not config.is_configured():
            print("WARNING: No LLM configured - using dummy responses")
            print("Set ANTHROPIC_API_KEY environment variable for real AI behavior")
            return True
        
        client = create_llm_client(config.llm_config)
        
        if client.is_available():
            print(f"LLM Connection: SUCCESS ({config.llm_config.provider})")
            return True
        else:
            print(f"LLM Connection: FAILED")
            return False
            
    except Exception as e:
        print(f"LLM test error: {e}")
        return False

if __name__ == "__main__":
    print("HAVOC DEMO - AI AGENT GUARDRAILS")
    print("=" * 40)
    
    # Test LLM connection
    llm_ok = test_llm_connection()
    
    if llm_ok:
        print("\nStarting demonstration...")
        success = main()
        sys.exit(0 if success else 1)
    else:
        print("\nDemo will work with dummy agents (no real AI behavior)")
        print("For real AI behavior, set ANTHROPIC_API_KEY environment variable")
        print("\nContinue anyway? (y/n): ", end="")
        
        # In a real implementation, this would wait for user input
        # For demo purposes, we'll continue
        print("y")  # Simulated user input
        success = main()
        sys.exit(0 if success else 1)

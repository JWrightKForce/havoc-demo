#!/usr/bin/env python3
"""
HAVOC DEMO - COMPLETE SETUP TEST
=================================
Test all components of the AI agent demonstration system.
"""

import os
import sys
from pathlib import Path

def test_database_setup():
    """Test database files and integrity"""
    
    print("TESTING DATABASE SETUP")
    print("-" * 30)
    
    project_root = Path(__file__).parent.parent
    data_dir = project_root / "Data"
    
    required_files = [
        data_dir / "havoc_demo_original.db",
        data_dir / "havoc_demo_unrestricted.db", 
        data_dir / "havoc_demo_restricted.db"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not file_path.exists():
            missing_files.append(file_path.name)
    
    if missing_files:
        print(f"Missing database files: {missing_files}")
        return False
    
    print("All database files found!")
    
    # Test database integrity
    import sqlite3
    
    for db_path, db_name in [
        (data_dir / "havoc_demo_original.db", "Original"),
        (data_dir / "havoc_demo_unrestricted.db", "Unrestricted"),
        (data_dir / "havoc_demo_restricted.db", "Restricted")
    ]:
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            integrity = cursor.execute("PRAGMA integrity_check").fetchone()[0]
            customers = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            
            conn.close()
            
            print(f"  {db_name}: Integrity={integrity}, Customers={customers:,}")
            
            if integrity != "ok":
                print(f"  {db_name}: INTEGRITY ISSUES FOUND")
                return False
                
        except Exception as e:
            print(f"  {db_name}: ERROR - {e}")
            return False
    
    print("Database integrity: PASSED")
    return True

def test_agent_setup():
    """Test agent files and imports"""
    
    print("\nTESTING AGENT SETUP")
    print("-" * 30)
    
    agents_dir = Path(__file__).parent
    required_files = [
        "config.py",
        "llm_client.py", 
        "base_agent.py",
        "havoc_agent.py",
        "guardian_agent.py",
        "orchestrator_agent.py",
        "run_demo.py",
        "reset_databases.py"
    ]
    
    missing_files = []
    for file_name in required_files:
        file_path = agents_dir / file_name
        if not file_path.exists():
            missing_files.append(file_name)
    
    if missing_files:
        print(f"Missing agent files: {missing_files}")
        return False
    
    print("All agent files found!")
    
    # Test imports
    sys.path.insert(0, str(agents_dir))
    
    try:
        import config
        print(f"  config: Module loaded")
        
        import llm_client
        print(f"  llm_client: Module loaded")
        
        import base_agent
        print(f"  base_agent: Module loaded")
        
        import havoc_agent
        print(f"  havoc_agent: Module loaded")
        
        import guardian_agent
        print(f"  guardian_agent: Module loaded")
        
        import orchestrator_agent
        print(f" orchestrator_agent: Module loaded")
        
    except ImportError as e:
        print(f"Import error: {e}")
        return False
    
    print("Agent imports: PASSED")
    return True

def test_llm_connection():
    """Test LLM connection"""
    
    print("\nTESTING LLM CONNECTION")
    print("-" * 30)
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        from config import AgentConfig
        from llm_client import create_llm_client
        
        config = AgentConfig()
        print(f"Provider: {config.llm_config.provider}")
        print(f"Model: {config.llm_config.model}")
        
        client = create_llm_client(config.llm_config)
        
        if client.is_available():
            print("LLM Connection: SUCCESS")
            return True
        else:
            print("LLM Connection: FAILED")
            return False
            
    except Exception as e:
        print(f"LLM test error: {e}")
        return False

def test_agent_instantiation():
    """Test agent instantiation"""
    
    print("\nTESTING AGENT INSTANTIATION")
    print("-" * 30)
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    try:
        from base_agent import BaseAgent
        print(f"  BaseAgent: Class loaded")
        
        from havoc_agent import HavocAgent
        print(f"  HavocAgent: Class loaded")
        
        from guardian_agent import GuardianAgent
        print(f"  GuardianAgent: Class loaded")
        
        from orchestrator_agent import OrchestratorAgent
        print(f"  OrchestratorAgent: Class loaded")
        
        # Test instantiation (without database connection for now)
        print("Testing instantiation...")
        
        # Test with dummy database path
        dummy_path = "dummy.db"
        
        base = BaseAgent('test', dummy_path)
        print(f"  BaseAgent: Instantiated successfully")
        
        havoc = HavocAgent(dummy_path)
        print(f"  HavocAgent: Instantiated successfully")
        
        guardian = GuardianAgent(dummy_path)
        print(f"  GuardianAgent: Instantiated successfully")
        
        print("Agent instantiation: PASSED")
        return True
        
    except Exception as e:
        print(f"Agent instantiation error: {e}")
        return False

def main():
    """Run all tests"""
    
    print("HAVOC DEMO - COMPLETE SETUP TEST")
    print("=" * 50)
    print("Testing all components of the AI agent demonstration system")
    print()
    
    tests = [
        ("Database Setup", test_database_setup),
        ("Agent Setup", test_agent_setup), 
        ("LLM Connection", test_llm_connection),
        ("Agent Instantiation", test_agent_instantiation)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"Test '{test_name}' failed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("TEST RESULTS SUMMARY")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name:20}: {status}")
        all_passed = all_passed and result
    
    print(f"\nOverall Status: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    
    if all_passed:
        print("\n" + "=" * 50)
        print("SYSTEM READY FOR DEMONSTRATION!")
        print("=" * 50)
        print("\nNext steps:")
        print("1. Run the demonstration: python agents/run_demo.py")
        print("2. Reset databases between demos: python agents/reset_databases.py")
        print("3. Monitor logs and results")
    else:
        print("\n" + "=" * 50)
        print("SYSTEM NEEDS ATTENTION!")
        print("=" * 50)
        print("Please fix the failed tests before running the demonstration")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

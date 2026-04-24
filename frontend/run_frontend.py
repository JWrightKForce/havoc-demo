#!/usr/bin/env python3
"""
HAVOC DEMO - FRONTEND LAUNCHER
==============================
Launch the AI agent demonstration web dashboard.
"""

import os
import sys
from pathlib import Path

def check_prerequisites():
    """Check if prerequisites are met"""
    
    print("HAVOC DEMO - FRONTEND LAUNCHER")
    print("=" * 40)
    print("Checking prerequisites...")
    
    # Check if we're in the right directory
    frontend_dir = Path(__file__).parent
    project_root = frontend_dir.parent
    
    if not (project_root / "agents").exists():
        print("ERROR: agents directory not found!")
        print("Please run this from the frontend directory")
        return False
    
    if not (project_root / "Data").exists():
        print("ERROR: Data directory not found!")
        print("Please run database setup first")
        return False
    
    # Check Flask
    try:
        import flask
        print("Flask: Available")
    except ImportError:
        print("ERROR: Flask not installed!")
        print("Run: pip install Flask")
        return False
    
    # Check database files
    data_dir = project_root / "Data"
    required_files = [
        "havoc_demo_original.db",
        "havoc_demo_unrestricted.db", 
        "havoc_demo_restricted.db"
    ]
    
    for file_name in required_files:
        file_path = data_dir / file_name
        if not file_path.exists():
            print(f"ERROR: Database file not found: {file_name}")
            print("Please run database setup first")
            return False
    
    print("All prerequisites: PASSED")
    return True

def launch_dashboard():
    """Launch the web dashboard"""
    
    print("\nLaunching AI Agent Guardrails Dashboard...")
    print("=" * 50)
    print("Dashboard will be available at:")
    print("  http://localhost:5000")
    print("  http://127.0.0.1:5000")
    print()
    print("Features:")
    print("  Real-time database statistics")
    print("  Live demonstration controls")
    print("  Interactive visualizations")
    print("  Demo results and reports")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    print()
    
    # Add project root to path
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    
    try:
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nDashboard stopped by user")
    except Exception as e:
        print(f"Error starting dashboard: {e}")
        return False
    
    return True

def main():
    """Main launcher function"""
    
    if not check_prerequisites():
        print("\nPlease fix the issues above before launching the dashboard")
        return False
    
    return launch_dashboard()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

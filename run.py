#!/usr/bin/env python3
"""
Main entry point for the Agentic Fault Analyzer
"""

import sys
import os
import subprocess
from pathlib import Path

def main():
    """Main entry point"""
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    # Change to project root directory
    os.chdir(Path(__file__).parent)
    
    # Import and run the app
    try:
        from src.app import main as app_main
        app_main()
    except ImportError as e:
        print(f"Error importing app: {e}")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error running app: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

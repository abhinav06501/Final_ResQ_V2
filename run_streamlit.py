#!/usr/bin/env python
"""
Streamlit entry point for ResQ-Net application.
This wrapper fixes the module import path issue.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))
os.chdir(str(project_root))

# Import and run the app with proper path setup
if __name__ == "__main__":
    import subprocess
    
    # Get the path to the frontend app
    app_path = project_root / "src" / "frontend" / "app.py"
    
    # Run Streamlit with the app from project root
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(app_path)],
        cwd=str(project_root)
    )

# main.py
import os
import subprocess
import sys

if __name__ == "__main__":
    print("🚀 Bootstrapping TalentShift Resume Screening Engine...")
    # Streamlit execution wrapper for production environments
    cmd = [sys.executable, "-m", "streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
    subprocess.run(cmd)
#!/usr/bin/env python3
"""
Simple server startup script
"""
import subprocess
import sys
import os

# Set the working directory to backend
os.chdir(r"C:\Users\abril\OneDrive\Desktop\Bot_Binance_6\backend")

# Start uvicorn with explicit path
cmd = [
    sys.executable, "-m", "uvicorn", 
    "main:app", 
    "--host", "0.0.0.0", 
    "--port", "8000",
    "--reload"
]

print("Starting backend server...")
print(f"Command: {' '.join(cmd)}")
print(f"Working directory: {os.getcwd()}")

subprocess.run(cmd)

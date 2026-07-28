"""
ShortsPipeline Production App Launcher.
Starts FastAPI backend server on port 8000 and Vite frontend on port 5173.
"""
import os
import sys
import subprocess
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / "frontend"


def main():
    print("=" * 60)
    print("[+] Starting ShortsPipeline Production Web Application...")
    print("=" * 60)

    # 1. Check Python executable
    venv_python = ROOT_DIR / ".venv" / "Scripts" / "python.exe"
    py_cmd = str(venv_python) if venv_python.exists() else sys.executable

    use_shell = (sys.platform == "win32")

    # 2. Check frontend node_modules
    node_modules = FRONTEND_DIR / "node_modules"
    if not node_modules.exists():
        print("\n[+] Installing frontend npm dependencies...")
        subprocess.run(["npm", "install"], cwd=str(FRONTEND_DIR), check=True, shell=use_shell)

    # 3. Launch backend & frontend
    print("\n[Backend] Launching FastAPI Backend (http://localhost:8000)...")
    backend_process = subprocess.Popen(
        [py_cmd, "-m", "uvicorn", "backend.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
        cwd=str(ROOT_DIR),
    )

    time.sleep(2)

    print("\n[Frontend] Launching Vite Web Dashboard (http://localhost:5173)...")
    frontend_process = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=str(FRONTEND_DIR),
        shell=use_shell,
    )

    print("\n" + "=" * 60)
    print("ShortsPipeline Web Application is LIVE!")
    print("  -> Web UI Dashboard:  http://localhost:5173")
    print("  -> Backend REST API:  http://localhost:8000/docs")
    print("=" * 60 + "\n")

    try:
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\nStopping ShortsPipeline services...")
        backend_process.terminate()
        frontend_process.terminate()


if __name__ == "__main__":
    main()

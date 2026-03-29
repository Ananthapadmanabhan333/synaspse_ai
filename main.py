import subprocess
import os
import sys
import time

def main():
    print("🚀 Synapse AI – Enterprise Autonomous Engine")
    print("=====================================================")
    
    frontend_process = None
    backend_process = None
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(base_dir, "frontend")

    try:
        # Start FastAPI backend
        print("Starting Enterprise API Gateway (FastAPI)...")
        backend_process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=base_dir
        )

        time.sleep(3)
        
        # Start Next.js frontend
        print("Starting Next.js Enterprise Subsystem...")
        frontend_process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=frontend_dir,
            shell=True
        )

        print("\n✅ Systems running optimally! Press Ctrl+C to initiate shutdown.")
        print("🌍 Dashboard available at: http://localhost:3000")
        
        frontend_process.wait()
        backend_process.wait()

    except KeyboardInterrupt:
        print("\nSynapse AI is safely spinning down...")
    finally:
        if frontend_process:
            frontend_process.terminate()
        if backend_process:
            backend_process.terminate()
        print("Operations terminated. Goodbye.")

if __name__ == "__main__":
    main()

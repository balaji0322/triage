import subprocess
import time
import webbrowser
import os
import sys
import threading

def run_backend():
    print("🚀 Starting Backend Server...")
    # Adjust path to backend directory
    backend_dir = os.path.join(os.getcwd(), 'backend')
    if not os.path.exists(backend_dir):
        print(f"❌ Error: Backend directory not found at {backend_dir}")
        return
        
    # Run python main.py
    try:
        subprocess.run([sys.executable, 'main.py'], cwd=backend_dir)
    except Exception as e:
        print(f"❌ Backend failed to start: {e}")

def run_frontend():
    print("🚀 Starting Frontend Server...")
    # Run npm run dev in current directory
    # Shell=True is often needed on Windows for npm commands
    try:
        subprocess.run(['npm', 'run', 'dev', '--', '--host'], shell=True)
    except Exception as e:
        print(f"❌ Frontend failed to start: {e}")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🏥 AI Triage System - Unified Launcher")
    print("=========================================")

    # Start Backend in a separate thread
    backend_thread = threading.Thread(target=run_backend)
    backend_thread.daemon = True
    backend_thread.start()

    # Give backend a moment to initialize
    time.sleep(3)

    # Start Frontend in a separate thread
    frontend_thread = threading.Thread(target=run_frontend)
    frontend_thread.daemon = True
    frontend_thread.start()

    # Wait for servers to spin up
    print("\n⏳ Waiting for services to become ready...")
    time.sleep(5)

    # Open Browser
    url = "http://localhost:5173"
    print(f"\n🌐 Opening browser at {url}")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"⚠ Could not open browser automatically: {e}")

    print("\n✅ System is running!")
    print("👉 Backend: http://localhost:5000")
    print("👉 Frontend: http://localhost:5173")
    print("\n🛑 Press CTRL+C to stop all services.")

    try:
        # Keep main thread alive to let daemon threads run
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down services...")
        # Daemon threads will be killed when main process exits
        sys.exit(0)

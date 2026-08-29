import sys
import subprocess
import os

def check_and_install_dependencies():
    required = ["fastapi", "uvicorn", "networkx", "pydantic", "pytest", "websockets"]
    missing = []
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
            
    if missing:
        print(f"📦 Installing missing dependencies: {', '.join(missing)}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All dependencies installed successfully.")

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 Starting OmniTrack - Multimodal Transit & Geospatial Geofence Engine")
    print("=" * 70)
    
    check_and_install_dependencies()
    
    import uvicorn
    print("\n🌐 Operations Dashboard is live at: http://127.0.0.1:8000")
    print("📡 Real-time WebSocket stream active at: ws://127.0.0.1:8000/ws/live")
    print("Press Ctrl+C to stop the server.\n")
    
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

#!/usr/bin/env python3
"""
Setup script for Crash Report System
Automates the installation and setup process
"""

import os
import sys
import subprocess
import platform

def run_command(command, cwd=None):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(command, shell=True, check=True, cwd=cwd, 
                              capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_node_version():
    """Check if Node.js is installed"""
    success, output = run_command("node --version")
    if not success:
        print("❌ Node.js is not installed. Please install Node.js 16+")
        return False
    print(f"✅ Node.js {output.strip()} detected")
    return True

def setup_backend():
    """Setup Django backend"""
    print("\n🔧 Setting up Django backend...")
    
    # Create virtual environment
    if not os.path.exists("venv"):
        print("Creating virtual environment...")
        success, output = run_command("python -m venv venv")
        if not success:
            print(f"❌ Failed to create virtual environment: {output}")
            return False
        print("✅ Virtual environment created")
    
    # Activate virtual environment and install dependencies
    if platform.system() == "Windows":
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    print("Installing Python dependencies...")
    success, output = run_command(f"{pip_cmd} install -r requirements.txt")
    if not success:
        print(f"❌ Failed to install dependencies: {output}")
        return False
    print("✅ Python dependencies installed")
    
    # Run Django migrations
    print("Running Django migrations...")
    success, output = run_command(f"{pip_cmd} install django")
    if not success:
        print(f"❌ Failed to install Django: {output}")
        return False
    
    success, output = run_command("python manage.py makemigrations")
    if not success:
        print(f"❌ Failed to create migrations: {output}")
        return False
    
    success, output = run_command("python manage.py migrate")
    if not success:
        print(f"❌ Failed to run migrations: {output}")
        return False
    print("✅ Database migrations completed")
    
    return True

def setup_frontend():
    """Setup React frontend"""
    print("\n🔧 Setting up React frontend...")
    
    # Navigate to client directory
    if not os.path.exists("client"):
        print("❌ Client directory not found")
        return False
    
    # Install npm dependencies
    print("Installing npm dependencies...")
    success, output = run_command("npm install", cwd="client")
    if not success:
        print(f"❌ Failed to install npm dependencies: {output}")
        return False
    print("✅ npm dependencies installed")
    
    return True

def create_startup_scripts():
    """Create startup scripts for easy development"""
    print("\n📝 Creating startup scripts...")
    
    # Create start_backend.py
    backend_script = '''#!/usr/bin/env python3
import subprocess
import sys
import os

def start_backend():
    """Start Django backend server"""
    print("🚀 Starting Django backend server...")
    print("Backend will be available at: http://localhost:8000")
    print("Admin interface: http://localhost:8000/admin/")
    print("API endpoints: http://localhost:8000/api/")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run([sys.executable, "manage.py", "runserver"], check=True)
    except KeyboardInterrupt:
        print("\\n👋 Backend server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start backend: {e}")

if __name__ == "__main__":
    start_backend()
'''
    
    with open("start_backend.py", "w") as f:
        f.write(backend_script)
    
    # Create start_frontend.py
    frontend_script = '''#!/usr/bin/env python3
import subprocess
import sys
import os

def start_frontend():
    """Start React frontend server"""
    print("🚀 Starting React frontend server...")
    print("Frontend will be available at: http://localhost:3000")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run(["npm", "start"], cwd="client", check=True)
    except KeyboardInterrupt:
        print("\\n👋 Frontend server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start frontend: {e}")

if __name__ == "__main__":
    start_frontend()
'''
    
    with open("start_frontend.py", "w") as f:
        f.write(frontend_script)
    
    # Make scripts executable on Unix systems
    if platform.system() != "Windows":
        os.chmod("start_backend.py", 0o755)
        os.chmod("start_frontend.py", 0o755)
    
    print("✅ Startup scripts created")
    print("   - Run 'python start_backend.py' to start Django server")
    print("   - Run 'python start_frontend.py' to start React server")

def main():
    """Main setup function"""
    print("🚀 Crash Report System Setup")
    print("=" * 40)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_version():
        sys.exit(1)
    
    # Setup backend
    if not setup_backend():
        print("❌ Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend():
        print("❌ Frontend setup failed")
        sys.exit(1)
    
    # Create startup scripts
    create_startup_scripts()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the backend server: python start_backend.py")
    print("2. Start the frontend server: python start_frontend.py")
    print("3. Open http://localhost:3000 in your browser")
    print("4. Optional: Create a superuser with 'python manage.py createsuperuser'")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main() 
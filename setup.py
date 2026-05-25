#!/usr/bin/env python3
"""
Migration script to help set up the Flask + MySQL Notes app
Handles database setup and initial configuration
"""

import os
import sys
import subprocess
from pathlib import Path

def check_mysql():
    """Check if MySQL is installed and running"""
    print("🔍 Checking MySQL installation...")
    try:
        result = subprocess.run(['mysql', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        print("❌ MySQL is not installed or not in PATH")
        print("   Please install MySQL and try again")
        return False

def check_python():
    """Check Python version"""
    print("🔍 Checking Python version...")
    if sys.version_info >= (3, 8):
        print(f"✅ Python {sys.version.split()[0]}")
        return True
    else:
        print(f"❌ Python 3.8+ required (found {sys.version.split()[0]})")
        return False

def setup_env():
    """Create or update .env file"""
    print("\n📝 Setting up environment configuration...")
    
    env_file = Path('.env')
    
    if env_file.exists():
        print("⚠️  .env file already exists, skipping...")
        return
    
    print("Please enter your MySQL configuration:")
    db_host = input("Database host [localhost]: ").strip() or "localhost"
    db_user = input("Database user [root]: ").strip() or "root"
    db_password = input("Database password []: ").strip() or ""
    db_name = input("Database name [notesapp]: ").strip() or "notesapp"
    
    env_content = f"""# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-me-in-production

# MySQL Database Configuration
DB_HOST={db_host}
DB_USER={db_user}
DB_PASSWORD={db_password}
DB_NAME={db_name}
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print("✅ .env file created")

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python dependencies...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                      check=True)
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def init_database():
    """Initialize the database"""
    print("\n🗄️  Initializing database...")
    
    try:
        from database import init_db
        init_db()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure MySQL service is running")
        print("2. Check database credentials in .env")
        print("3. Verify MySQL user has necessary permissions")
        return False

def main():
    """Run migration setup"""
    print("=" * 50)
    print("  Notes App - Flask + MySQL Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python():
        sys.exit(1)
    
    if not check_mysql():
        print("\nSetup can continue, but MySQL must be running when you start the app")
    
    # Setup
    setup_env()
    
    if not install_dependencies():
        sys.exit(1)
    
    if not init_database():
        print("\n⚠️  Database initialization failed")
        print("Try running: python -c \"from database import init_db; init_db()\"")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("✅ Setup complete!")
    print("=" * 50)
    print("\nTo start the application, run:")
    print("  python app.py")
    print("\nThe app will be available at http://localhost:3000")
    print("\nFor more information, see FLASK_README.md")

if __name__ == '__main__':
    main()

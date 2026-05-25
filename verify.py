#!/usr/bin/env python3
"""
Verification script to ensure all migration files are in place
"""

import os
from pathlib import Path

def verify_files():
    """Verify all required files exist"""
    
    required_files = {
        "Core Application": [
            "app.py",
            "database.py",
            "requirements.txt",
            ".env",
            ".gitignore",
        ],
        "Documentation": [
            "QUICKSTART.md",
            "FLASK_README.md",
            "MIGRATION_GUIDE.md",
            "MIGRATION_COMPLETE.md",
        ],
        "Scripts": [
            "setup.py",
        ],
        "Middleware": [
            "middleware/__init__.py",
            "middleware/auth.py",
        ],
        "Routes": [
            "routes/__init__.py",
            "routes/auth.py",
            "routes/notes.py",
            "routes/tags.py",
            "routes/folders.py",
            "routes/users.py",
        ],
        "Directories": [
            "public/",
            "flask_session/",
        ]
    }
    
    print("=" * 60)
    print("  Migration Verification Report")
    print("=" * 60)
    
    all_present = True
    
    for category, files in required_files.items():
        print(f"\n📋 {category}")
        print("─" * 60)
        
        for file in files:
            exists = os.path.exists(file)
            status = "✅" if exists else "❌"
            print(f"  {status} {file}")
            if not exists:
                all_present = False
    
    print("\n" + "=" * 60)
    
    if all_present:
        print("✅ All migration files are in place!")
        print("\nNext steps:")
        print("  1. pip install -r requirements.txt")
        print("  2. Edit .env with your MySQL credentials")
        print("  3. python setup.py")
        print("  4. python app.py")
        print("  5. Visit http://localhost:3000")
    else:
        print("❌ Some files are missing!")
        print("   Please re-run the migration process.")
    
    print("=" * 60)
    return all_present

if __name__ == "__main__":
    verify_files()

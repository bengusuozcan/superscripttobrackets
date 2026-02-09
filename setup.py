#!/usr/bin/env python3
"""
Setup script for SuperScript to Brackets Converter skill
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install required Python packages."""
    required_packages = [
        'google-api-python-client',
        'google-auth-httplib2',
        'google-auth-oauthlib'
    ]

    print("🔧 Installing SuperScript to Brackets Converter dependencies...")

    for package in required_packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False

    return True

def verify_installation():
    """Verify the skill is properly installed."""
    skill_dir = os.path.dirname(os.path.abspath(__file__))
    required_files = [
        'superscripttobrackets.py',
        'claude_skill.yaml',
        'README.md'
    ]

    print("\n🔍 Verifying installation...")

    for file in required_files:
        file_path = os.path.join(skill_dir, file)
        if os.path.exists(file_path):
            print(f"✅ {file} found")
        else:
            print(f"❌ {file} missing")
            return False

    return True

def main():
    """Main setup function."""
    print("SuperScript to Brackets Converter - Setup")
    print("=" * 45)

    # Install dependencies
    if install_dependencies():
        print("\n🎉 Dependencies installed successfully!")
    else:
        print("\n❌ Failed to install dependencies")
        sys.exit(1)

    # Verify installation
    if verify_installation():
        print("✅ Skill installation verified!")
    else:
        print("❌ Installation verification failed")
        sys.exit(1)

    print("\n🎯 Setup Complete!")
    print("📖 See README.md for usage instructions")
    print("🚀 Ready to convert footnotes!")

if __name__ == "__main__":
    main()
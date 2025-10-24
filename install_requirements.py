#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Installation script for Skill Seeker with Zhipu AI support
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"Successfully installed {package}")
        return True
    except subprocess.CalledProcessError:
        print(f"Failed to install {package}")
        return False

def check_package(package):
    """Check if a package is installed"""
    try:
        __import__(package)
        print(f"{package} is already installed")
        return True
    except ImportError:
        print(f"{package} is not installed")
        return False

def main():
    print("Skill Seeker - Zhipu AI Setup")
    print("=" * 50)
    
    # Required packages
    packages = {
        "requests": "requests",
        "beautifulsoup4": "bs4",
        "openai": "openai"
    }
    
    print("\nChecking and installing required packages...")
    
    all_installed = True
    for display_name, import_name in packages.items():
        if not check_package(import_name):
            print(f"Installing {display_name}...")
            if not install_package(display_name):
                all_installed = False
    
    print("\n" + "=" * 50)
    
    if all_installed:
        print("All packages installed successfully!")
        print("\nNext steps:")
        print("1. Set your Zhipu AI API key:")
        print("   export ZHIPU_API_KEY=your-zhipu-api-key")
        print("   # Or on Windows:")
        print("   set ZHIPU_API_KEY=your-zhipu-api-key")
        print("\n2. Run the tool:")
        print("   python3 doc_scraper.py --config configs/react.json --enhance")
        print("\n3. For local enhancement:")
        print("   python3 enhance_skill_local.py output/react/")
    else:
        print("Some packages failed to install. Please install them manually:")
        for display_name, _ in packages.items():
            print(f"   pip3 install {display_name}")
    
    print("\nFor more information, see:")
    print("- README.md - General usage guide")
    print("- docs/ZHIPU_AI.md - Technical documentation")
    print("- docs/ENHANCEMENT.md - AI enhancement guide")

if __name__ == "__main__":
    main()
"""
Installation Verification Script
Checks if all required dependencies are properly installed
"""

import sys


def check_python_version():
    """Check if Python version is 3.9 or higher."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor}.{version.micro} (Need 3.9+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a package is installed and importable."""
    if import_name is None:
        import_name = package_name
    
    try:
        module = __import__(import_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"  ✅ {package_name} (version: {version})")
        return True
    except ImportError:
        print(f"  ❌ {package_name} (NOT INSTALLED)")
        return False


def check_webcam():
    """Check if webcam is accessible."""
    print("Checking webcam access...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("  ✅ Webcam accessible")
                return True
            else:
                print("  ⚠️  Webcam detected but cannot read frames")
                return False
        else:
            print("  ❌ Cannot open webcam")
            return False
    except Exception as e:
        print(f"  ❌ Error accessing webcam: {e}")
        return False


def check_files():
    """Check if all required files exist."""
    print("Checking project files...")
    import os
    
    required_files = [
        'main.py',
        'hand_tracking.py',
        'cards.py',
        'utils.py',
        'assets/images/car.png',
        'assets/images/bear.png',
        'assets/images/laptop.png',
        'assets/images/airplane.png'
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} (MISSING)")
            all_exist = False
    
    return all_exist


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("  GESTURE-BASED WORD MATCHING GAME")
    print("  Installation Verification")
    print("=" * 60)
    print()
    
    checks = []
    
    # Python version
    checks.append(check_python_version())
    print()
    
    # Required packages
    print("Checking required packages...")
    checks.append(check_package('opencv-python', 'cv2'))
    checks.append(check_package('mediapipe'))
    checks.append(check_package('numpy'))
    print()
    
    # Webcam
    checks.append(check_webcam())
    print()
    
    # Files
    checks.append(check_files())
    print()
    
    # Summary
    print("=" * 60)
    if all(checks):
        print("  ✅ ALL CHECKS PASSED!")
        print("  You're ready to run the game!")
        print()
        print("  Run: python main.py")
    else:
        print("  ❌ SOME CHECKS FAILED")
        print("  Please fix the issues above before running the game.")
        print()
        print("  To install missing packages:")
        print("  pip install -r requirements.txt")
    print("=" * 60)


if __name__ == "__main__":
    main()

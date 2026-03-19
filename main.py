import sys
import ctypes
import os
import core
from ui import SenseiTaskMainWindow
from PySide6.QtWidgets import QApplication

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Re-launch the program with admin rights"""
    script = os.path.abspath(sys.argv[0])
    params = ' '.join([script] + sys.argv[1:])
    try:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
    except Exception as e:
        print(f"Failed to elevate privileges: {e}")

def main():
    if not is_admin():
        print("Requesting Administrative Privileges (UAC)...")
        run_as_admin()
        sys.exit(0)
    
    # We have admin privileges
    app = QApplication(sys.argv)
    window = SenseiTaskMainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

# ...existing code...
import os
import time
import argparse
import sys

import pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.08

# try optional dependency
try:
    from pywinauto import Desktop, keyboard
    PYWINAUTO_AVAILABLE = True
except Exception:
    PYWINAUTO_AVAILABLE = False

BASE_DIR = os.path.dirname(__file__)
GAMBAR_DIR = os.path.join(BASE_DIR, "gambar")

SELECTOR_1 = os.path.join(GAMBAR_DIR, "Upload.png")
SELECTOR_2 = os.path.join(GAMBAR_DIR, "Browse.png")

# NEW: default upload folder (user can override with --folder)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "to_upload")

def wait_and_click(selector_path, timeout=30, confidence=0.8, verbose=False):
    """
    Try to find image on screen until timeout, move to center and click.
    Returns True if clicked, False on timeout.
    """
    start = time.time()
    while True:
        try:
            loc = pyautogui.locateCenterOnScreen(selector_path, confidence=confidence)
        except Exception:
            loc = None
        if loc:
            try:
                if verbose:
                    print(f"[debug] Found {selector_path} at {loc}, moving and clicking")
                pyautogui.moveTo(loc.x, loc.y, duration=0.12)
                pyautogui.click()
                return True
            except Exception as e:
                if verbose:
                    print(f"[debug] Click failed: {e}, will retry until timeout")
                # continue retrying until timeout
                pass
        if time.time() - start > timeout:
            if verbose:
                print(f"[debug] Timeout waiting for {selector_path}")
            return False
        time.sleep(0.25)

def interact_with_file_dialog(folder_path, timeout=15, verbose=False):
    """
    Simpler PyAutoGUI-only method to open dialog, navigate to folder, select all files, and press Enter.
    """
    if verbose:
        print(f"[debug] interact_with_file_dialog: navigating to {folder_path}")

    # Wait for dialog to appear
    time.sleep(1.0)  # initial wait

    try:
        # Focus address bar
        pyautogui.hotkey("ctrl", "l")
        time.sleep(0.3)
        pyautogui.typewrite(folder_path, interval=0.01)
        pyautogui.press("enter")
        if verbose:
            print(f"[debug] Typed folder path: {folder_path}")

        # Wait for folder to load files
        time.sleep(1.5)

        # Click center of screen to focus file list
        w, h = pyautogui.size()
        pyautogui.click(w//2, h//2)
        time.sleep(0.3)

        # Select all files
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.3)

        # Confirm selection
        pyautogui.press("enter")
        time.sleep(1.0)

        if verbose:
            print("[debug] Files selected and dialog confirmed")
        return True

    except Exception as e:
        if verbose:
            print(f"[debug] Failed PyAutoGUI dialog interaction: {e}")
        return False
    
    
def run_flow(selector1=SELECTOR_1, selector2=SELECTOR_2, timeout=30, confidence=0.8, dry_run=False, upload_folder=None, verbose=False):
    if dry_run:
        print("DRY RUN: would click:")
        print(f" - {selector1}")
        print(f" - {selector2}")
        if upload_folder:
            print(f" - navigate dialog to: {upload_folder} and Ctrl+A + Enter (or use pywinauto)")
        print("Then send: Ctrl+A, Enter")
        return

    if not os.path.isfile(selector1):
        print(f"Selector1 image not found: {selector1}")
        return

    if not os.path.isfile(selector2):
        print(f"Selector2 image not found: {selector2}")
        return

    if verbose:
        print(f"[debug] Starting flow with selector1={selector1}, selector2={selector2}, folder={upload_folder}")

    ok = wait_and_click(selector1, timeout=timeout, confidence=confidence, verbose=verbose)
    if not ok:
        print(f"Failed to find/click selector1: {selector1}")
        return

    time.sleep(0.45)

    ok = wait_and_click(selector2, timeout=timeout, confidence=confidence, verbose=verbose)
    if not ok:
        print(f"Failed to find/click selector2: {selector2}")
        return

    # After selector2 click, file dialog should be open. Use robust dialog interaction.
    if upload_folder:
        if not os.path.isdir(upload_folder):
            try:
                os.makedirs(upload_folder, exist_ok=True)
                if verbose:
                    print(f"[debug] Created upload folder: {upload_folder}")
            except Exception as e:
                print(f"Failed to create upload folder '{upload_folder}': {e}")
                # continue anyway

        success = interact_with_file_dialog(upload_folder, timeout=12, verbose=verbose)
        if not success:
            print("Warning: could not reliably select files in dialog. Try --verbose to debug or install pywinauto: pip install pywinauto")
            return
    else:
        # No folder provided: attempt Ctrl+A then Enter in dialog
        try:
            if verbose:
                print("[debug] No folder provided: attempting Ctrl+A + Enter in dialog")
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.12)
            pyautogui.press("enter")
        except Exception as e:
            print(f"Failed to send hotkeys: {e}")
            return

    print("Flow completed")

def main():
    parser = argparse.ArgumentParser(description="PyAutoGUI + pywinauto flow: click selector1 -> selector2 -> navigate dialog to folder -> select all -> Open")
    parser.add_argument("--selector1", help="Path to selector1 image", default=SELECTOR_1)
    parser.add_argument("--selector2", help="Path to selector2 image", default=SELECTOR_2)
    parser.add_argument("--timeout", type=int, default=30, help="Timeout in seconds per selector")
    parser.add_argument("--confidence", type=float, default=0.8, help="Image match confidence (0.0-1.0)")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without clicking")
    parser.add_argument("--folder", help="Path to folder that contains files to upload", default=UPLOAD_FOLDER)
    parser.add_argument("--verbose", action="store_true", help="Enable verbose debug prints")

    args = parser.parse_args()

    if args.verbose:
        print(f"[debug] pywinauto available = {PYWINAUTO_AVAILABLE}")

    try:
        run_flow(selector1=args.selector1, selector2=args.selector2, timeout=args.timeout, confidence=args.confidence, dry_run=args.dry_run, upload_folder=args.folder, verbose=args.verbose)
    except KeyboardInterrupt:
        print("Aborted by user")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
macOS Window Layout Manager

Captures and restores window layouts across multiple monitors and Spaces.
Uses native macOS tools (AppleScript/osascript) for window manipulation.

Usage:
    python layout.py capture [config_file]   - Save current layout
    python layout.py restore [config_file]   - Restore saved layout
    python layout.py list                    - List current windows
"""

import subprocess
import json
import yaml
import sys
import time
import os
from pathlib import Path
from typing import Optional

DEFAULT_CONFIG = "layout.yaml"


def run_applescript(script: str) -> str:
    """Run AppleScript and return output."""
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"AppleScript error: {result.stderr}")
    return result.stdout.strip()


def run_jxa(script: str) -> str:
    """Run JavaScript for Automation and return output."""
    result = subprocess.run(
        ["osascript", "-l", "JavaScript", "-e", script],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"JXA error: {result.stderr}")
    return result.stdout.strip()


def get_screen_info() -> list:
    """Get information about all connected displays."""
    script = '''
    ObjC.import('AppKit');
    const screens = $.NSScreen.screens;
    const result = [];
    for (let i = 0; i < screens.count; i++) {
        const screen = screens.objectAtIndex(i);
        const frame = screen.frame;
        result.push({
            index: i,
            x: frame.origin.x,
            y: frame.origin.y,
            width: frame.size.width,
            height: frame.size.height
        });
    }
    JSON.stringify(result);
    '''
    output = run_jxa(script)
    return json.loads(output)


def get_current_space() -> int:
    """Get the current Space index (1-based)."""
    # This uses a workaround since macOS doesn't expose Space info directly
    script = '''
    tell application "System Events"
        tell process "Dock"
            set spacesList to value of attribute "AXChildren" of list 1 of group 1
            set currentSpace to 0
            repeat with i from 1 to count of spacesList
                if value of attribute "AXSelected" of item i of spacesList then
                    set currentSpace to i
                    exit repeat
                end if
            end repeat
            return currentSpace
        end tell
    end tell
    '''
    try:
        result = run_applescript(script)
        return int(result) if result else 1
    except:
        return 1


def get_all_windows() -> list:
    """Get all windows with their positions and sizes."""
    script = '''
    const apps = Application("System Events").processes.whose({backgroundOnly: false});
    const windows = [];
    
    for (let i = 0; i < apps.length; i++) {
        try {
            const app = apps[i];
            const appName = app.name();
            const appWindows = app.windows();
            
            for (let j = 0; j < appWindows.length; j++) {
                try {
                    const win = appWindows[j];
                    const pos = win.position();
                    const size = win.size();
                    const title = win.name();
                    
                    windows.push({
                        app: appName,
                        title: title || "",
                        x: pos[0],
                        y: pos[1],
                        width: size[0],
                        height: size[1],
                        index: j
                    });
                } catch (e) {}
            }
        } catch (e) {}
    }
    
    JSON.stringify(windows);
    '''
    output = run_jxa(script)
    return json.loads(output)


def get_windows_by_app() -> dict:
    """Get windows grouped by application."""
    windows = get_all_windows()
    by_app = {}
    
    for win in windows:
        app = win["app"]
        if app not in by_app:
            by_app[app] = []
        by_app[app].append(win)
    
    # Sort windows within each app by position (left to right, top to bottom)
    for app in by_app:
        by_app[app].sort(key=lambda w: (w["x"], w["y"]))
    
    return by_app


def determine_monitor(x: int, y: int, screens: list) -> int:
    """Determine which monitor a window is on based on position."""
    # Sort screens by x position (left to right)
    sorted_screens = sorted(screens, key=lambda s: s["x"])
    
    for i, screen in enumerate(sorted_screens):
        if (screen["x"] <= x < screen["x"] + screen["width"]):
            return i
    
    # Default to first screen if not found
    return 0


def capture_layout(config_file: str = DEFAULT_CONFIG):
    """Capture current window layout and save to YAML file."""
    print("Capturing current layout...")
    
    screens = get_screen_info()
    windows_by_app = get_windows_by_app()
    
    # Sort screens by x position to identify left/right
    sorted_screens = sorted(screens, key=lambda s: s["x"])
    
    layout = {
        "monitors": [],
        "apps": []
    }
    
    # Document monitors
    for i, screen in enumerate(sorted_screens):
        position = "left" if i == 0 else "right" if i == 1 else f"monitor_{i}"
        layout["monitors"].append({
            "name": position,
            "index": i,
            "width": int(screen["width"]),
            "height": int(screen["height"]),
            "x": int(screen["x"]),
            "y": int(screen["y"])
        })
    
    # Document apps and their windows
    for app_name, app_windows in windows_by_app.items():
        app_entry = {
            "name": app_name,
            "windows": []
        }
        
        for idx, win in enumerate(app_windows):
            monitor_idx = determine_monitor(win["x"], win["y"], sorted_screens)
            monitor_name = layout["monitors"][monitor_idx]["name"] if monitor_idx < len(layout["monitors"]) else "unknown"
            
            # Calculate position relative to monitor
            monitor = sorted_screens[monitor_idx] if monitor_idx < len(sorted_screens) else sorted_screens[0]
            rel_x = win["x"] - int(monitor["x"])
            rel_y = win["y"] - int(monitor["y"])
            
            window_entry = {
                "order": idx + 1,
                "monitor": monitor_name,
                "space": 1,  # Default to space 1 - user can edit this
                "position": {
                    "x": rel_x,
                    "y": rel_y,
                    "width": int(win["width"]),
                    "height": int(win["height"])
                },
                "title_hint": win["title"][:50] if win["title"] else ""
            }
            app_entry["windows"].append(window_entry)
        
        layout["apps"].append(app_entry)
    
    # Add helpful comments in YAML
    yaml_content = """# Window Layout Configuration
# Generated by layout.py capture
#
# INSTRUCTIONS:
# - Edit the 'space' field to specify which desktop/Space each window should be on
# - Spaces are numbered starting from 1
# - Monitor names: 'left', 'right' (based on physical position)
# - Position x/y are relative to the monitor's top-left corner
# - 'order' determines which window goes where for apps with multiple windows
#
# To restore this layout, run: python layout.py restore
#
"""
    
    with open(config_file, "w") as f:
        f.write(yaml_content)
        yaml.dump(layout, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    
    print(f"Layout saved to {config_file}")
    print(f"Found {len(layout['apps'])} apps with windows")
    print("\nIMPORTANT: Edit the 'space' field for each window to specify which desktop it should be on.")
    print("Spaces are numbered 1, 2, 3... for each monitor.")


def switch_to_space(space_num: int, monitor_idx: int = 0):
    """Switch to a specific Space using keyboard shortcuts."""
    # First, we need to move focus to the correct monitor
    # Then use Ctrl+<number> to switch spaces (requires System Preferences setup)
    
    # Alternative: Use Mission Control keyboard shortcuts
    # This requires the user to have keyboard shortcuts enabled in System Preferences
    
    script = f'''
    tell application "System Events"
        -- Use Ctrl+{space_num} to switch to space {space_num}
        -- This requires "Keyboard Shortcuts > Mission Control > Switch to Desktop X" to be enabled
        key code {17 + space_num} using control down
    end tell
    '''
    try:
        run_applescript(script)
        time.sleep(0.5)  # Wait for space switch animation
    except Exception as e:
        print(f"Warning: Could not switch to space {space_num}: {e}")


def launch_app(app_name: str) -> bool:
    """Launch an application if not running."""
    script = f'''
    tell application "{app_name}"
        activate
    end tell
    '''
    try:
        run_applescript(script)
        time.sleep(1)  # Wait for app to launch
        return True
    except Exception as e:
        print(f"Warning: Could not launch {app_name}: {e}")
        return False


def quit_app(app_name: str) -> bool:
    """Quit an application."""
    script = f'''
    tell application "{app_name}"
        quit
    end tell
    '''
    try:
        run_applescript(script)
        time.sleep(0.5)
        return True
    except:
        return False


def get_app_windows_sorted(app_name: str) -> list:
    """Get windows for an app, sorted by position (left to right, top to bottom).

    Returns list of dicts with 'sys_index' (System Events index) and position info.
    This matches the ordering used during capture.
    """
    script = f'''
    const app = Application("System Events").processes.byName("{app_name}");
    const windows = [];
    try {{
        const appWindows = app.windows();
        for (let j = 0; j < appWindows.length; j++) {{
            try {{
                const win = appWindows[j];
                const pos = win.position();
                const size = win.size();
                windows.push({{
                    sys_index: j,
                    x: pos[0],
                    y: pos[1],
                    width: size[0],
                    height: size[1]
                }});
            }} catch (e) {{}}
        }}
    }} catch (e) {{}}
    JSON.stringify(windows);
    '''
    try:
        output = run_jxa(script)
        windows = json.loads(output)
        # Sort by position (left to right, top to bottom) - same as capture
        windows.sort(key=lambda w: (w["x"], w["y"]))
        return windows
    except:
        return []


def set_window_position(app_name: str, window_order: int, x: int, y: int, width: int, height: int) -> bool:
    """Set position and size of a window by its position-based order.

    The 'order' is based on position sorting (left to right, top to bottom),
    matching how windows are ordered during capture.
    """
    # Get current windows sorted by position (same ordering as capture)
    windows = get_app_windows_sorted(app_name)

    if window_order < 1 or window_order > len(windows):
        return False

    # Map position-based order to actual System Events index
    sys_index = windows[window_order - 1]["sys_index"]

    script = f'''
    tell application "System Events"
        tell process "{app_name}"
            set win to window {sys_index + 1}
            set position of win to {{{x}, {y}}}
            set size of win to {{{width}, {height}}}
            return "ok"
        end tell
    end tell
    '''
    try:
        result = run_applescript(script)
        return result == "ok"
    except Exception as e:
        print(f"Warning: Could not position window for {app_name}: {e}")
        return False


def get_running_apps() -> set:
    """Get set of currently running applications."""
    script = '''
    tell application "System Events"
        set appNames to name of every process whose background only is false
        return appNames
    end tell
    '''
    result = run_applescript(script)
    return set(result.split(", "))


def restore_layout(config_file: str = DEFAULT_CONFIG):
    """Restore window layout from YAML configuration."""
    if not os.path.exists(config_file):
        print(f"Error: Configuration file '{config_file}' not found.")
        print("Run 'python layout.py capture' first to create a layout.")
        sys.exit(1)
    
    with open(config_file) as f:
        layout = yaml.safe_load(f)
    
    print("Restoring layout...")
    
    # Build monitor position lookup
    monitors = {m["name"]: m for m in layout.get("monitors", [])}
    
    # Group windows by space for efficient switching
    windows_by_space = {}
    for app in layout.get("apps", []):
        app_name = app["name"]
        for win in app.get("windows", []):
            space = win.get("space", 1)
            if space not in windows_by_space:
                windows_by_space[space] = []
            windows_by_space[space].append({
                "app": app_name,
                "order": win.get("order", 1),
                "monitor": win.get("monitor", "left"),
                "position": win.get("position", {})
            })
    
    # Get currently running apps
    running_apps = get_running_apps()
    
    # Process each space
    for space_num in sorted(windows_by_space.keys()):
        print(f"\nProcessing Space {space_num}...")
        
        # Switch to the target space
        switch_to_space(space_num)
        
        # Group windows by app for this space
        space_windows = windows_by_space[space_num]
        apps_in_space = {}
        for win in space_windows:
            app = win["app"]
            if app not in apps_in_space:
                apps_in_space[app] = []
            apps_in_space[app].append(win)
        
        # Process each app
        for app_name, app_windows in apps_in_space.items():
            print(f"  Setting up {app_name}...")
            
            # Sort by order
            app_windows.sort(key=lambda w: w["order"])
            
            # Check if app needs to be launched
            if app_name not in running_apps:
                print(f"    Launching {app_name}...")
                launch_app(app_name)
                running_apps.add(app_name)
            else:
                # App is running - activate it
                run_applescript(f'tell application "{app_name}" to activate')
            
            time.sleep(0.3)
            
            # Position each window
            for win in app_windows:
                order = win["order"]
                monitor_name = win["monitor"]
                pos = win["position"]
                
                # Calculate absolute position from monitor-relative position
                monitor = monitors.get(monitor_name, monitors.get("left", {"x": 0, "y": 0}))
                abs_x = monitor.get("x", 0) + pos.get("x", 0)
                abs_y = monitor.get("y", 0) + pos.get("y", 0)
                width = pos.get("width", 800)
                height = pos.get("height", 600)
                
                success = set_window_position(app_name, order, abs_x, abs_y, width, height)
                if success:
                    print(f"    Window {order}: positioned at ({abs_x}, {abs_y})")
                else:
                    print(f"    Window {order}: could not position (may need more windows open)")
    
    print("\nLayout restoration complete!")
    print("Note: Some windows may need manual adjustment if apps don't support programmatic positioning.")


def list_windows():
    """List all current windows."""
    print("Current windows:\n")
    
    screens = get_screen_info()
    sorted_screens = sorted(screens, key=lambda s: s["x"])
    
    print("Monitors:")
    for i, screen in enumerate(sorted_screens):
        pos = "left" if i == 0 else "right" if i == 1 else f"monitor_{i}"
        print(f"  {pos}: {int(screen['width'])}x{int(screen['height'])} at ({int(screen['x'])}, {int(screen['y'])})")
    
    print("\nWindows by application:")
    windows_by_app = get_windows_by_app()
    
    for app_name, windows in sorted(windows_by_app.items()):
        print(f"\n{app_name}:")
        for i, win in enumerate(windows):
            monitor_idx = determine_monitor(win["x"], win["y"], sorted_screens)
            monitor_name = "left" if monitor_idx == 0 else "right" if monitor_idx == 1 else f"monitor_{monitor_idx}"
            title = win["title"][:40] + "..." if len(win["title"]) > 40 else win["title"]
            print(f"  {i+1}. [{monitor_name}] {win['width']}x{win['height']} at ({win['x']}, {win['y']})")
            if title:
                print(f"      Title: {title}")


def print_usage():
    """Print usage information."""
    print("""
macOS Window Layout Manager

Usage:
    python layout.py capture [config_file]   - Save current layout to YAML
    python layout.py restore [config_file]   - Restore layout from YAML
    python layout.py list                    - List current windows

Arguments:
    config_file    Path to YAML configuration (default: layout.yaml)

Setup Requirements:
    1. Grant Accessibility permissions to Terminal (or your terminal app)
       System Preferences > Security & Privacy > Privacy > Accessibility
    
    2. For Space switching, enable keyboard shortcuts:
       System Preferences > Keyboard > Shortcuts > Mission Control
       Enable "Switch to Desktop 1", "Switch to Desktop 2", etc.

Example workflow:
    1. Arrange your windows exactly how you want them
    2. Run: python layout.py capture
    3. Edit layout.yaml to set the correct 'space' for each window
    4. Later, run: python layout.py restore
""")


def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(0)
    
    command = sys.argv[1].lower()
    config_file = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_CONFIG
    
    if command == "capture":
        capture_layout(config_file)
    elif command == "restore":
        restore_layout(config_file)
    elif command == "list":
        list_windows()
    elif command in ["help", "-h", "--help"]:
        print_usage()
    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)


if __name__ == "__main__":
    main()

# macOS Window Layout Manager

A tool to capture and restore your window layouts across multiple monitors and Spaces (desktops).

## Features

- **Capture your current layout** - Snapshot all open windows with their positions, sizes, and monitors
- **Restore layouts on demand** - Bring back your saved window arrangement
- **Multi-monitor support** - Handles left/right monitor configurations
- **Multi-Space support** - Restores windows to their correct desktop/Space
- **Multi-window apps** - Supports apps with multiple windows (identified by order)
- **Auto-launch** - Relaunches closed apps during restore
- **Human-readable config** - YAML format that's easy to edit manually

## Requirements

- macOS 10.14 or later
- Python 3.6+ (pre-installed on macOS)
- PyYAML (`pip3 install pyyaml`)

## Setup

### 1. Install PyYAML

```bash
pip3 install pyyaml
```

### 2. Grant Accessibility Permissions

The tool needs accessibility permissions to control windows:

1. Open **System Settings** (or System Preferences on older macOS)
2. Go to **Privacy & Security** → **Accessibility**
3. Add and enable your terminal app (Terminal, iTerm2, etc.)

### 3. Enable Space Keyboard Shortcuts (Required for multi-Space support)

1. Open **System Settings** → **Keyboard** → **Keyboard Shortcuts**
2. Select **Mission Control** in the sidebar
3. Enable shortcuts for "Switch to Desktop 1", "Switch to Desktop 2", etc.
   - By default these are Ctrl+1, Ctrl+2, etc.
   - Make sure you have enough shortcuts for all your Spaces

## Usage

### Capture Your Layout

First, arrange all your windows exactly how you want them across all monitors and Spaces. Then:

```bash
python3 layout.py capture
```

This creates `layout.yaml` with your current layout.

### Edit the Configuration

Open `layout.yaml` and review/edit:

1. **Set the `space` field** for each window - this tells the tool which desktop each window belongs to
2. Verify the `monitor` assignments (left/right)
3. Adjust positions if needed

The capture command can't automatically detect which Space a window is on, so you'll need to fill this in manually.

### Restore Your Layout

```bash
python3 layout.py restore
```

This will:
1. Launch any apps that aren't running
2. Switch to each Space and position windows appropriately
3. Resize windows to their saved dimensions

### List Current Windows

To see what windows are currently open without saving:

```bash
python3 layout.py list
```

## Configuration Format

```yaml
monitors:
  - name: left          # Reference name for this monitor
    index: 0            # System index
    width: 1920         # Resolution
    height: 1080
    x: 0                # Position in virtual screen space
    y: 0

apps:
  - name: Slack         # Application name (as shown in menu bar)
    windows:
      - order: 1        # 1st window of this app
        monitor: left   # Which monitor
        space: 1        # Which desktop/Space
        position:
          x: 0          # Position relative to monitor
          y: 25         # (25 accounts for menu bar)
          width: 960
          height: 1055
        title_hint: ""  # Optional: helps identify the window
```

### Key Fields

| Field | Description |
|-------|-------------|
| `name` | App name exactly as it appears in the menu bar |
| `order` | For multi-window apps: 1 = first window, 2 = second, etc. |
| `monitor` | `left` or `right` (or `monitor_N` for more displays) |
| `space` | Desktop number (1, 2, 3...) |
| `position.x/y` | Position relative to the monitor's top-left corner |
| `position.width/height` | Window dimensions |
| `title_hint` | For your reference only; not used for matching |

## Tips

### Window Order
Windows are ordered left-to-right, top-to-bottom when captured. If you have three Terminal windows, the leftmost is order 1, etc.

### Menu Bar Height
macOS menu bar is typically 25 pixels. Window positions are calculated from the top-left of the monitor (0, 0), but windows usually start at y=25 to be below the menu bar.

### Dock
Account for the Dock in your window positions. If your Dock is on the left, your usable screen area starts further right.

### Multiple Configs
You can maintain different layouts:

```bash
python3 layout.py capture work.yaml
python3 layout.py restore work.yaml

python3 layout.py capture home.yaml
python3 layout.py restore home.yaml
```

## Limitations

1. **Space detection** - macOS doesn't expose which Space a window is on, so you need to manually set the `space` field after capturing.

2. **Some apps resist positioning** - Certain apps (especially Electron apps or those with custom window management) may not respond to positioning commands.

3. **Space switching** - Switching Spaces programmatically requires keyboard shortcuts to be enabled. The tool uses Ctrl+N shortcuts.

4. **Window order** - If an app has fewer windows open than expected, additional windows can't be created automatically (except by the app itself).

## Troubleshooting

### "Not authorized to send Apple events"
Grant accessibility permissions to your terminal app in System Settings.

### Windows not moving to correct Space
1. Ensure Space keyboard shortcuts are enabled (Ctrl+1, Ctrl+2, etc.)
2. Make sure you have enough Spaces created on each monitor

### App not launching
Check that the app name in the config exactly matches the name in the menu bar.

### Positions seem off
1. Check if monitor resolution has changed
2. Run `python3 layout.py list` to see current screen dimensions
3. Re-capture if needed

## License

MIT License - feel free to modify and share!

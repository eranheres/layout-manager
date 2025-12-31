# Window Layout Manager - Program Specification

## Overview

A macOS utility that captures and restores window layouts across multiple monitors and Spaces (virtual desktops). Designed for users who have a specific arrangement of applications and windows they want to maintain or restore on demand.

## Requirements

### Functional Requirements

1. **Capture Layout**
   - Snapshot all currently open windows
   - Record each window's position (x, y coordinates)
   - Record each window's size (width, height)
   - Identify which monitor each window is on
   - Group windows by application
   - Order windows within each app (left-to-right, top-to-bottom)
   - Save configuration to a human-editable YAML file

2. **Restore Layout**
   - Read configuration from YAML file
   - Launch applications that are not currently running
   - Position windows according to saved configuration
   - Resize windows to saved dimensions
   - Move windows to correct monitor
   - Switch to correct Space (desktop) for each window
   - Handle apps with multiple windows (identified by order)

3. **List Windows**
   - Display all currently open windows
   - Show monitor information
   - Show position and size of each window
   - Group by application

### Non-Functional Requirements

1. **Configuration Format**
   - YAML for human readability
   - Easy to edit manually
   - Support comments for documentation
   - Portable between sessions

2. **User Experience**
   - On-demand execution (not a background service)
   - Clear feedback during operations
   - Helpful error messages
   - No external dependencies beyond Python standard library + PyYAML

3. **Compatibility**
   - macOS 10.14 or later
   - Python 3.6+
   - Multiple monitors (identified as left/right by physical position)
   - Multiple Spaces per monitor

## Design Decisions

### Window Identification

**Decision:** Identify windows by application name + order (not by title)

**Rationale:** 
- Window titles change frequently (e.g., browser tabs, document names)
- Order is stable within a session and predictable
- Users can control order by arranging windows before capture

### Space Handling

**Decision:** Require manual specification of Space numbers in config; use close/reopen strategy for moving windows between Spaces

**Rationale:**
- macOS does not expose which Space a window belongs to via any API
- Programmatically moving windows between Spaces is unreliable
- Closing and reopening apps on the correct Space is more reliable
- Keyboard shortcuts (Ctrl+N) are the most reliable way to switch Spaces

### Monitor Identification

**Decision:** Identify monitors by relative position (left/right) rather than by hardware ID

**Rationale:**
- Hardware IDs can change when monitors are reconnected
- Physical position is intuitive and stable
- Supports the common dual-monitor setup

### Configuration Storage

**Decision:** Use YAML with a single flat file

**Rationale:**
- Human-readable and editable
- Supports comments for documentation
- No database or complex storage needed
- Easy to version control or backup

## Configuration Schema

```yaml
monitors:
  - name: string        # Reference name (left, right, monitor_N)
    index: integer      # System index
    width: integer      # Pixels
    height: integer     # Pixels
    x: integer          # Virtual screen position
    y: integer          # Virtual screen position

apps:
  - name: string        # Application name (menu bar name)
    windows:
      - order: integer      # 1-based window order within app
        monitor: string     # Monitor reference name
        space: integer      # Space/desktop number (1-based)
        position:
          x: integer        # Relative to monitor top-left
          y: integer        # Relative to monitor top-left
          width: integer    # Window width
          height: integer   # Window height
        title_hint: string  # Optional, for user reference only
```

## Technical Implementation

### Technologies Used

- **Python 3**: Main scripting language (pre-installed on macOS)
- **PyYAML**: YAML parsing and generation
- **AppleScript/osascript**: Window manipulation via System Events
- **JavaScript for Automation (JXA)**: Screen info and window enumeration

### Key APIs

1. **System Events** (AppleScript)
   - Get/set window position and size
   - List processes and their windows
   - Send keyboard events for Space switching

2. **NSScreen** (via JXA/ObjC bridge)
   - Get display information
   - Get screen positions and dimensions

### Limitations

1. **Space Detection**: Cannot determine which Space a window is on
2. **App Behavior**: Some apps may not respond to positioning commands
3. **Window Creation**: Cannot create new windows; can only position existing ones
4. **Full-Screen Apps**: Not designed for native macOS full-screen mode

## Usage Workflow

1. **Initial Setup**
   - Install PyYAML
   - Grant accessibility permissions
   - Enable Space keyboard shortcuts

2. **Capture**
   - Arrange windows across all monitors and Spaces
   - Run capture command
   - Edit YAML to set correct Space numbers

3. **Restore**
   - Run restore command
   - Tool launches missing apps, switches Spaces, positions windows

4. **Maintenance**
   - Edit YAML directly to adjust layout
   - Re-capture if major changes needed
   - Maintain multiple configs for different scenarios

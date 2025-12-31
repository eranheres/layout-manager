# Claude Code Rules - Window Layout Manager

## Project Context

This is a macOS window layout manager written in Python. It uses AppleScript/JXA to interact with macOS window management APIs. The target users are developers and power users who want to save and restore their window arrangements.

## Code Style

### Python
- Use Python 3.6+ compatible syntax
- Type hints are encouraged but not required
- Use descriptive function and variable names
- Keep functions focused and single-purpose
- Use docstrings for public functions

### AppleScript/JXA
- Prefer JXA (JavaScript for Automation) for complex logic
- Use AppleScript for simple, direct commands
- Always wrap AppleScript/JXA calls in try-except blocks
- Add timeouts/delays where needed for UI operations

## Architecture Principles

1. **Keep it simple**: This is a utility script, not a framework. Avoid over-engineering.

2. **Fail gracefully**: Window management is inherently unreliable. Always handle failures and provide useful feedback.

3. **Human-readable config**: The YAML configuration should be easy to read and edit by hand. Include helpful comments.

4. **No background processes**: This is an on-demand tool. Don't add daemons or continuous monitoring unless explicitly requested.

5. **Minimal dependencies**: Only PyYAML is required. Don't add dependencies unless absolutely necessary.

## Key Design Decisions (Do Not Change)

1. **Window identification by order**: Windows are matched by app name + order (position in the window list), not by title. This is intentional because titles change frequently.

2. **Space numbers are manual**: The user must manually specify Space numbers in the config because macOS doesn't expose this information.

3. **Close/reopen for Space changes**: When a window needs to move to a different Space, the approach is to close and reopen the app rather than trying to move the window programmatically.

4. **Monitor identification by position**: Monitors are called "left" and "right" based on their physical position, not hardware IDs.

## When Modifying This Project

### Adding Features
- Discuss with user before adding major features
- Keep the CLI interface simple (capture/restore/list)
- Add new commands rather than complicating existing ones

### Configuration Changes
- Maintain backward compatibility with existing YAML files
- Add new fields as optional with sensible defaults
- Update SPECIFICATION.md when changing the config schema

### Error Handling
- Always catch exceptions from AppleScript/JXA calls
- Print warnings but continue when individual windows fail
- Only exit with error for fatal issues (missing config file, etc.)

### Testing
- Test on actual macOS hardware (AppleScript won't work elsewhere)
- Test with multiple monitors if available
- Test with apps that have multiple windows
- Test Space switching manually (hard to automate)

## Common Tasks

### Adding a new command
1. Add handler function in layout.py
2. Add case in main() dispatch
3. Update print_usage()
4. Update README.md
5. Update SPECIFICATION.md if significant

### Supporting a new app quirk
1. Check if app responds to standard System Events positioning
2. If not, add app-specific handling in set_window_position()
3. Document the quirk in README.md troubleshooting section

### Changing configuration format
1. Update the capture_layout() function
2. Update the restore_layout() function
3. Update layout.example.yaml
4. Update SPECIFICATION.md schema section
5. Consider migration path for existing configs

## Files Overview

| File | Purpose |
|------|---------|
| `layout.py` | Main Python script with all logic |
| `layout.sh` | Shell wrapper for convenience |
| `layout.yaml` | User's saved layout (generated) |
| `layout.example.yaml` | Example configuration |
| `README.md` | User documentation |
| `SPECIFICATION.md` | Technical specification |
| `CLAUDE.md` | This file - rules for Claude Code |

## Prohibited Changes

Without explicit user approval, do not:

- Add a background daemon or continuous monitoring
- Add network features or telemetry
- Change from YAML to another config format
- Remove the ability to manually edit configuration
- Add GUI components
- Add dependencies beyond PyYAML

## User Preferences

Based on the original conversation:

- User has two monitors (left and right)
- User uses multiple Spaces per monitor
- User has apps with multiple windows
- User wants on-demand restore (not automatic)
- User wants closed apps to be relaunched
- User prefers YAML configuration
- User wants a capture command to snapshot current state

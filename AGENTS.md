# Workspace Notes

## Obsidian Vault
This is a personal knowledge management vault (Obsidian). Main folders:
- `01-Projects/mloagent` — Python AI agent project
- `attachments/` — images auto-captured by clipboard script

## Runnable Code

### Clipboard to Obsidian
- **File**: `clipboard_to_obsidian.ahk`
- **Run**: Double-click or add to startup via `add_to_startup.ps1`
- **Purpose**: Auto-captures clipboard (text + screenshots) to daily notes `DD-MM-YYYY.md`
- **Logs**: `clipboard_log.txt`

### mloagent (Python)
- **Location**: `01-Projects/mloagent/`
- **Test**: `pytest` (requires Python 3.10+)
- **Run**: `python main.py` (uses mock provider by default)

## Notes
- No git repo — changes are not version controlled
- Vault uses Daily Notes plugin with `DD-MM-yyyy` format
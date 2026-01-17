# Build Instructions

## Prerequisites

1.  Python 3.x installed.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Building the Executable

To package the game as a standalone executable (exe/app), use PyInstaller.

### On Windows (to create .exe)

Run this command in the terminal (Command Prompt or PowerShell):

```bash
python -m PyInstaller --onefile --windowed --add-data "assets;assets" --name "GreenlandGuardian" main.py
```
*Note: On Windows, use a semicolon `;` for `--add-data`.*

### On macOS (to create .app)

Run this command:

```bash
python3 -m PyInstaller --onefile --windowed --add-data "assets:assets" --name "GreenlandGuardian" main.py
```
*Note: On macOS, use a colon `:` for `--add-data`.*

## Output

The executable will be in the `dist/` folder.
- **Windows**: `dist/GreenlandGuardian.exe`
- **macOS**: `dist/GreenlandGuardian.app`

You can zip the `dist/GreenlandGuardian` file/folder and send it to others. They do not need Python installed to run it.

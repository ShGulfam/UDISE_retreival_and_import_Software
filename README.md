# UDISE Retrieval and Import Automation

This repository contains the Python source for the UDISE retrieval/import automation utility.

## Notes
- The executable build output is intentionally excluded from Git to keep the repository lightweight.
- For distribution, upload the generated `.exe` as a GitHub Release instead of committing it to the repository.

## Run locally
1. Install dependencies:
   `pip install -r requirements.txt`
2. Run the application:
   `python udise_retreival_and_import_automation.py`

## Build executable
Use PyInstaller with the provided spec file:
`pyinstaller UDISE_Import_Automation.spec`

# SnapSort - Smart File Organizer

SnapSort is a Flask web application that accepts multiple uploads, sorts them into folders by file extension, previews the results, and lets users download the organized folders as a ZIP archive.

## Features
- Upload multiple files at once
- Categorize files into Documents, Images, Videos, Audio, and Others
- Preview filenames by category
- Download the organized folder structure as a ZIP
- 100 MB total upload limit

## Technology
- Python
- Flask
- HTML, CSS, JavaScript
- pathlib, zipfile, Werkzeug

## Project structure
```text
snap/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── templates/
    └── index.html
```

## Run locally

1. Install Python 3.9 or newer.
2. Clone this repository and open its folder in VS Code.
3. Create and activate a virtual environment (recommended):

   Windows PowerShell:
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:
   ```bash
   python app.py
   ```

6. Visit http://127.0.0.1:5000 in your browser.

7. Select multiple files, choose **Organize Files**, review the category preview, and click **Download Organized ZIP**.

## How it works
1. Flask receives files at the `/organize` route.
2. `secure_filename()` sanitizes each uploaded filename.
3. `pathlib.Path(filename).suffix.lower()` extracts the extension.
4. `get_category()` maps each extension to a category.
5. Files are saved in category folders for that upload job.
6. Python's `zipfile` module packages those folders into a ZIP file.

## Security and deployment notes
This is an educational MVP intended for local development. Before deploying publicly, add authentication, CSRF protection, per-user job isolation, rate limiting, malware scanning, storage quotas, automatic cleanup of old uploads and ZIP archives, and production server configuration. File categorization currently relies on filename extensions rather than inspecting file contents. Do not run the Flask development server with debug mode enabled in production.

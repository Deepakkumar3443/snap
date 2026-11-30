from flask import Flask, render_template, request, send_file, abort
from werkzeug.utils import secure_filename
from pathlib import Path
import uuid
import zipfile
import shutil

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB total upload limit

BASE_DIR = Path(__file__).resolve().parent
JOBS_DIR = BASE_DIR / "jobs"
JOBS_DIR.mkdir(exist_ok=True)

CATEGORIES = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Audio": {".mp3", ".wav", ".aac", ".ogg", ".m4a"},
    "Others": set(),
}

def get_category(filename):
    extension = Path(filename).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html", results=None, job_id=None)

@app.route("/organize", methods=["POST"])
def organize():
    uploaded_files = request.files.getlist("files")
    uploaded_files = [f for f in uploaded_files if f and f.filename]

    if not uploaded_files:
        return render_template(
            "index.html",
            error="Please select at least one file.",
            results=None,
            job_id=None
        ), 400

    job_id = uuid.uuid4().hex
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True)
    results = {category: [] for category in CATEGORIES}

    try:
        for file in uploaded_files:
            safe_name = secure_filename(file.filename)
            if not safe_name:
                continue

            category = get_category(safe_name)
            category_dir = job_dir / category
            category_dir.mkdir(exist_ok=True)

            destination = category_dir / safe_name
            if destination.exists():
                stem, suffix = destination.stem, destination.suffix
                counter = 1
                while destination.exists():
                    destination = category_dir / f"{stem}_{counter}{suffix}"
                    counter += 1

            file.save(destination)
            results[category].append(destination.name)

        zip_path = JOBS_DIR / f"{job_id}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in job_dir.rglob("*"):
                if path.is_file():
                    archive.write(path, path.relative_to(job_dir))

        return render_template(
            "index.html",
            results=results,
            job_id=job_id,
            total=sum(len(names) for names in results.values())
        )
    except Exception:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise

@app.route("/download/<job_id>")
def download_zip(job_id):
    if not job_id.isalnum():
        abort(404)
    zip_path = JOBS_DIR / f"{job_id}.zip"
    if not zip_path.is_file():
        abort(404)
    return send_file(zip_path, as_attachment=True, download_name="SnapSort_Organized.zip")

@app.errorhandler(413)
def too_large(_error):
    return render_template(
        "index.html",
        error="Upload is too large. The total upload limit is 100 MB.",
        results=None,
        job_id=None
    ), 413

if __name__ == "__main__":
    app.run(debug=True)

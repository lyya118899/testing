
import os
import tempfile

from fastapi import FastAPI, UploadFile, File, HTTPException

from config import (
    APP_NAME,
    APP_VERSION,
    MAX_UPLOAD_SIZE,
    CHUNK_SIZE,
    UPLOAD_DIR,
    ALLOWED_EXTENSIONS,
)

from core.bundle_analyzer import analyze_file
from core.texture_analyzer import analyze_textures

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION
)

os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def home():
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "status": "ONLINE",
        "mode": "ANALYSIS_ONLY",
        "engines": [
            "Bundle Analyzer",
            "Texture Analysis Engine"
        ],
    }


@app.get("/health")
def health():
    return {
        "status": "OK",
        "engine": APP_NAME,
    }


async def save_upload(file: UploadFile):
    filename = os.path.basename(file.filename or "")
    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only ZIP and UNITY3D files are supported."
        )

    total_size = 0
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            dir=UPLOAD_DIR,
            suffix=extension
        ) as temp_file:
            temp_path = temp_file.name

            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Maximum upload size is 500 MB."
                    )

                temp_file.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        return filename, temp_path

    except Exception:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        raise

    finally:
        await file.close()


@app.post("/analyze")
async def analyze_asset(file: UploadFile = File(...)):
    filename, temp_path = await save_upload(file)

    try:
        report = analyze_file(temp_path, filename)

        return {
            "success": report["status"] == "ANALYZED",
            "engine": APP_NAME,
            "report": report,
            "message": "Inspection completed. No conversion was performed.",
        }

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/analyze-textures")
async def analyze_texture_assets(file: UploadFile = File(...)):
    filename, temp_path = await save_upload(file)

    try:
        # Texture analyzer currently reads a single Unity bundle.
        if not filename.lower().endswith(".unity3d"):
            raise HTTPException(
                status_code=400,
                detail="Upload one .unity3d file for texture analysis."
            )

        report = analyze_textures(temp_path)

        return {
            "success": report["success"],
            "engine": "CADENZZA TEXTURE ANALYZER",
            "filename": filename,
            "report": report,
            "message": "Texture inspection only. No conversion was performed.",
        }

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

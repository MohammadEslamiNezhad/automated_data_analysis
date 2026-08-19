import json
import os

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.extract_data_profile import DatasetProfiler, OpenRouterClient

app = FastAPI(title="Dataset Profiler API")

origins = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

@app.get("/")
async def serve_frontend():
    html_path = os.path.join(os.path.dirname(__file__), "dataset_profiler_formal.html")
    return FileResponse(html_path)


@app.get("/favicon.ico")
async def favicon():
    return {"message": "No favicon configured."}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/profile")
@app.get("/profile")
@app.get("/uploadfile/")
async def profile_info():
    return {"message": "برای آپلود فایل باید از متد POST استفاده کنید."}


async def _process_dataset_upload(file: UploadFile, model: str):
    filename = (file.filename or "").lower()

    try:
        if filename.endswith(".csv"):
            data = pd.read_csv(file.file)
        elif filename.endswith(".xlsx"):
            data = pd.read_excel(file.file)
        else:
            return {"message": "فقط فایل CSV یا XLSX مجاز است."}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"خطا در خواندن فایل: {exc}") from exc

    profiler = DatasetProfiler(data)
    profile = profiler.build_profile()
    print(json.dumps(profile, indent=2, ensure_ascii=False))

    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not set — check your .env file")

    client = OpenRouterClient(api_key=api_key, model=model)
    report = client.summarize_dataset(profiler.to_llm_summary())

    return {
        "report": report,
        "detail": report,
        "profile": profile,
        "file_name": file.filename,
    }


@app.post("/api/profile")
@app.post("/profile")
@app.post("/uploadfile/")
async def upload_file(
    file: UploadFile = File(...),
    model: str = Form("openai/gpt-oss-20b:free"),
):
    return await _process_dataset_upload(file, model)

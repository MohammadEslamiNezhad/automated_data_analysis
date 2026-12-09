import json
import os
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.extract_data_profile import DatasetProfiler, OpenRouterClient

app = FastAPI(title="Dataset Profiler API")

origins = [
    "https://automated-data-analysis-fote.onrender.com/"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


def fetch_openrouter_models(
    focus: str = "reasoning,analysis",
    free_only: bool = True,
) -> list[dict[str, Any]]:
    """Fetch, filter, and rank OpenRouter models for the frontend selector."""
    response = requests.get("https://openrouter.ai/api/v1/models", timeout=20)
    response.raise_for_status()
    models = response.json().get("data", [])

    focus_terms = {
        term.strip().lower()
        for term in focus.split(",")
        if term.strip()
    }

    def is_free(model: dict[str, Any]) -> bool:
        pricing = model.get("pricing") or {}
        try:
            return float(pricing.get("prompt", 1)) == 0 and float(pricing.get("completion", 1)) == 0
        except (TypeError, ValueError):
            return False

    free_models = [model for model in models if is_free(model)] if free_only else models
    if not free_models:
        return []

    def rank_model(model: dict[str, Any]) -> tuple[int, int, int, str]:
        searchable = " ".join(
            str(model.get(field, ""))
            for field in ("id", "name", "description")
        ).lower()
        relevance = sum(1 for term in focus_terms if term in searchable)
        parameter_score = int(model.get("context_length") or 0)
        return (
            relevance,
            int("reason" in searchable or "think" in searchable),
            parameter_score,
            str(model.get("id", "")),
        )

    relevant_models = [model for model in free_models if rank_model(model)[0] > 0][:5]
    ranked_models = sorted(relevant_models or free_models, key=rank_model, reverse=True)
    return [
        {
            "id": model.get("id"),
            "name": model.get("name") or model.get("id"),
            "description": model.get("description") or "",
            "context_length": model.get("context_length") or 0,
            "free": is_free(model),
        }
        for model in ranked_models
        if model.get("id")
    ]

@app.get("/")
async def serve_frontend():
    html_path = os.path.join(os.path.dirname(__file__), "static/dataset_profiler_formal.html")
    return FileResponse(html_path)

app.mount('static/' StaticFiles(directory='static'), name='static')


@app.get("/favicon.ico")
async def favicon():
    return {"message": "No favicon configured."}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/models")
@app.get("/models")
async def available_models(
    focus: str = "reasoning,analysis",
    free_only: bool = True,
):
    try:
        models = fetch_openrouter_models(focus=focus, free_only=free_only)
    except (requests.RequestException, ValueError, KeyError) as exc:
        raise HTTPException(status_code=502, detail=f"خطا در دریافت مدل‌های OpenRouter: {exc}") from exc

    if not models:
        raise HTTPException(status_code=502, detail="مدل رایگانی از OpenRouter دریافت نشد.")

    return {
        "models": models,
        "strongest": models[0],
        "weakest": models[-1],
        "filtered_by": {"focus": focus, "free_only": free_only},
    }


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

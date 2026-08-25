from fastapi import FastAPI, UploadFile, File
import pandas as pd
import io
import numpy as np

from backend.analysis_pipeline import run_analysis


app = FastAPI(
    title="AI Data Intelligence API",
    description="AI-powered data analytics platform",
    version="1.0.0"
)


def make_json_safe(obj):
    if isinstance(obj, pd.DataFrame):
        return obj.replace({np.nan: None}).to_dict(orient="records")

    if isinstance(obj, pd.Series):
        return obj.replace({np.nan: None}).to_dict()

    if isinstance(obj, dict):
        return {str(k): make_json_safe(v) for k, v in obj.items()}

    if isinstance(obj, (list, tuple)):
        return [make_json_safe(v) for v in obj]

    if isinstance(obj, (pd.Timestamp, pd.Timedelta)):
        return str(obj)

    if isinstance(obj, np.integer):
        return int(obj)

    if isinstance(obj, np.floating):
        return None if np.isnan(obj) else float(obj)

    if isinstance(obj, np.bool_):
        return bool(obj)

    return obj


@app.get("/")
def home():
    return {
        "message": "AI Data Intelligence API is running",
        "status": "success"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    contents = await file.read()

    df = pd.read_csv(io.BytesIO(contents))

    result = run_analysis(df)

    result = make_json_safe(result)

    return {
        "filename": file.filename,
        "rows": len(df),
        "columns": len(df.columns),
        "analysis": result
    }
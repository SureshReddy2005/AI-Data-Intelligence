from fastapi import FastAPI, UploadFile, File, HTTPException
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
        return {
            str(k): make_json_safe(v)
            for k, v in obj.items()
        }

    if isinstance(obj, (list, tuple)):
        return [
            make_json_safe(v)
            for v in obj
        ]

    if isinstance(obj, (pd.Timestamp, pd.Timedelta)):
        return str(obj)

    if isinstance(obj, np.integer):
        return int(obj)

    if isinstance(obj, np.floating):
        return (
            None
            if np.isnan(obj)
            else float(obj)
        )

    if isinstance(obj, np.bool_):
        return bool(obj)

    if pd.isna(obj):
        return None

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

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file was provided."
        )

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported."
        )

    try:

        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty."
            )

        df = pd.read_csv(
            io.BytesIO(contents)
        )

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="CSV contains no data rows."
            )

        result = run_analysis(df)

        result = make_json_safe(result)

        return {
            "filename": file.filename,
            "rows": len(df),
            "columns": len(df.columns),
            "analysis": result
        }

    except HTTPException:
        raise

    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=400,
            detail="The CSV file is empty."
        )

    except pd.errors.ParserError:
        raise HTTPException(
            status_code=400,
            detail="Unable to parse the CSV file."
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )
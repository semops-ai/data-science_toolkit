from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
import pandas as pd
from typing import Optional, List
import os

app = FastAPI(title="Data Science Toolkit API", version="1.0.0")


class DataProfileRequest(BaseModel):
    file_path: str
    profile_type: Optional[str] = "basic"


class DataStats(BaseModel):
    row_count: int
    column_count: int
    columns: List[str]
    dtypes: dict
    missing_values: dict
    summary: Optional[dict] = None


@app.get("/")
async def root():
    return {
        "message": "Data Science Toolkit API",
        "endpoints": [
            "/docs",
            "/health",
            "/profile",
            "/upload"
        ]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/profile", response_model=DataStats)
async def profile_data(request: DataProfileRequest):
    try:
        file_path = f"/data/{request.file_path}"
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        df = pd.read_csv(file_path)
        
        stats = DataStats(
            row_count=len(df),
            column_count=len(df.columns),
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            missing_values=df.isnull().sum().to_dict()
        )
        
        if request.profile_type == "detailed":
            stats.summary = df.describe().to_dict()
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_path = f"/data/{file.filename}"
        content = await file.read()
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        return {
            "filename": file.filename,
            "size": len(content),
            "path": file_path
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
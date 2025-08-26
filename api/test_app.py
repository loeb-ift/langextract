#!/usr/bin/env python3
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from datetime import datetime

app = FastAPI(title="LangExtract API", version="1.0.0")

class NewsRequest(BaseModel):
    text: str
    language: str = "zh-TW"

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "message": "LangExtract API 服務正常運行"
    }

@app.post("/classify")
async def classify_news(request: NewsRequest):
    return {
        "success": True,
        "data": {"category": "科技", "confidence": 0.95},
        "message": "新聞分類完成"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

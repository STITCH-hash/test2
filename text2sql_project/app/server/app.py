from __future__ import annotations

import json
import traceback
from datetime import datetime
from utils.text_handle import text_handle_function

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI(title="Text2SQL API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def process_text(s: str) -> str:
    return text_handle_function(s)

@app.get("/api/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.post("/api/process")
async def process(request: Request):
    try:
        body = await request.json()
        text = body.get("text", "").strip()
        if not text:
            return JSONResponse(
                status_code=400,
                content={"error": "输入不能为空"},
            )
        result = process_text(text)
        return {
            "success": True,
            "input": text,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as ex:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(ex),
                "traceback": traceback.format_exc(),
            },
        )


def main():
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8001, reload=True)

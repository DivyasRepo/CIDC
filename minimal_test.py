#!/usr/bin/env python3
"""Minimal FastAPI test"""

from fastapi import FastAPI, Request, HTTPException
import json

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "OK"}

@app.post("/test")
async def test_endpoint(request: Request):
    try:
        body = await request.body()
        data = json.loads(body)
        return {"received": len(body), "status": "ok"}
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9001)

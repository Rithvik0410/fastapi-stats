import time
import uuid
from typing import List

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response

ALLOWED_ORIGIN = "https://dash-lk0r5p.example.com"
EMAIL = "22f3001101@ds.study.iitm.ac.in"

app = FastAPI()


@app.middleware("http")
async def add_headers(request: Request, call_next):
    start = time.perf_counter()

    response = await call_next(request)

    elapsed = time.perf_counter() - start
    response.headers["X-Request-ID"] = str(uuid.uuid4())
    response.headers["X-Process-Time"] = f"{elapsed:.6f}"

    return response


@app.options("/stats")
async def options_stats(request: Request):
    origin = request.headers.get("Origin")

    if origin == ALLOWED_ORIGIN:
        response = Response(status_code=200)
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Vary"] = "Origin"
        return response

    return Response(status_code=403)


@app.get("/stats")
async def stats(request: Request, values: str = Query(...)):
    try:
        nums = [int(x) for x in values.split(",") if x != ""]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid integers")

    if not nums:
        raise HTTPException(status_code=400, detail="No values")

    result = {
        "email": EMAIL,
        "count": len(nums),
        "sum": sum(nums),
        "min": min(nums),
        "max": max(nums),
        "mean": sum(nums) / len(nums),
    }

    response = JSONResponse(result)

    origin = request.headers.get("Origin")
    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"

    return response

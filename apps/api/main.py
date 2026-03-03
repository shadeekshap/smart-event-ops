from __future__ import annotations

from fastapi import FastAPI

app = FastAPI(title="Smart Event Ops API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Smart Event Ops API is running"}

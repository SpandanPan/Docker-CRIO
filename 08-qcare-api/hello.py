"""Warm-up: the smallest useful FastAPI app.

Run:   uvicorn hello:app --reload --port 8000
Open:  http://localhost:8000/hello/Asha   and   http://localhost:8000/docs
"""
from fastapi import FastAPI

app = FastAPI(title="My first API")


@app.get("/hello/{name}")
def say_hello(name: str):
    return {"message": f"Hello {name}"}


@app.get("/double/{number}")
def double(number: int):  # try /double/5 and then /double/five
    return {"answer": number * 2}

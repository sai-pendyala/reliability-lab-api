from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


@app.get("/healthz")
def check_health():
    return {"status": "ok"}


@app.get("/about")
def read_about():
    return {
        "service": "Reliability Lab API",
        "description": "A simulated double-entry ledger API for learning backend and SRE practices.",
    }

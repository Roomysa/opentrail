from fastapi import FastAPI

app = FastAPI(title="OpenTrail")


@app.get("/")
def home():
    return {"status": "OpenTrail is running"}
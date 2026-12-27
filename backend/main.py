import asyncio

from fastapi import FastAPI

from sources.github import check_github
from sources.gravatar import check_gravatar

app = FastAPI(title="OpenTrail")


@app.get("/")
def home():
    return {"status": "OpenTrail is running"}


@app.get("/check")
async def check(email: str):
    results = await asyncio.gather(
        check_gravatar(email),
        check_github(email),
    )
    return {"email": email, "results": results}
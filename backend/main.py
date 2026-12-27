import asyncio
import re

from fastapi import FastAPI, HTTPException

from sources.github import check_github
from sources.gravatar import check_gravatar
from sources.usernames import check_usernames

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


@app.get("/usernames")
async def usernames(username: str):
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,40}", username):
        raise HTTPException(status_code=400, detail="Invalid username.")
    results = await check_usernames(username)
    return {"username": username, "results": results}
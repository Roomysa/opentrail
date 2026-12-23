from fastapi import FastAPI

from sources.gravatar import check_gravatar

app = FastAPI(title="OpenTrail")


@app.get("/")
def home():
    return {"status": "OpenTrail is running"}


@app.get("/check")
async def check(email: str):
    gravatar = await check_gravatar(email)
    return {"email": email, "results": [gravatar]}
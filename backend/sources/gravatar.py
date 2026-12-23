import hashlib
import httpx

PROFILE_URL = "https://api.gravatar.com/v3/profiles/"


def email_hash(email: str) -> str:
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()


async def check_gravatar(email: str) -> dict:
    result = {"source": "Gravatar", "status": "couldnt_verify",
              "data": {}, "reason": ""}
    url = PROFILE_URL + email_hash(email)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
    except httpx.HTTPError:
        result["reason"] = "Could not reach Gravatar."
        return result

    if response.status_code == 200:
        profile = response.json()
        result["status"] = "confirmed"
        result["data"] = {
            "name": profile.get("display_name"),
            "picture": profile.get("avatar_url"),
            "profile_url": profile.get("profile_url"),
        }
    elif response.status_code == 404:
        result["reason"] = "No public Gravatar profile for this email."
    elif response.status_code == 429:
        result["reason"] = "Gravatar rate limit reached. Try later."
    else:
        result["reason"] = f"Gravatar error ({response.status_code})."
    return result
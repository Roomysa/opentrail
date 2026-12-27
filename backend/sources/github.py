import httpx

SEARCH_URL = "https://api.github.com/search/users"
HEADERS = {"Accept": "application/vnd.github+json"}


async def check_github(email: str) -> dict:
    result = {"source": "GitHub", "status": "couldnt_verify",
              "data": {}, "reason": ""}

    try:
        async with httpx.AsyncClient(timeout=10, headers=HEADERS) as client:
            search = await client.get(
                SEARCH_URL, params={"q": f"{email} in:email"}
            )
            if search.status_code in (403, 429):
                result["reason"] = "GitHub rate limit reached. Try later."
                return result
            if search.status_code != 200:
                result["reason"] = f"GitHub error ({search.status_code})."
                return result

            items = search.json().get("items", [])
            if not items:
                result["reason"] = "No public GitHub profile uses this email."
                return result
            if len(items) > 1:
                result["reason"] = "Several profiles matched, so it is not certain."
                return result

            response = await client.get(items[0]["url"])
            if response.status_code != 200:
                result["reason"] = f"GitHub error ({response.status_code})."
                return result
            profile = response.json()
    except httpx.HTTPError:
        result["reason"] = "Could not reach GitHub."
        return result

    result["status"] = "confirmed"
    result["data"] = {
        "name": profile.get("name"),
        "username": profile.get("login"),
        "company": profile.get("company"),
        "picture": profile.get("avatar_url"),
        "profile_url": profile.get("html_url"),
    }
    return result
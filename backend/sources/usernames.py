import asyncio

import httpx

CONTROL_NAME = "zzqxv98172abcdef"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; OpenTrail/0.1)"}

SITES = [
    {"name": "GitHub", "url": "https://github.com/{}"},
    {"name": "Dev.to", "url": "https://dev.to/{}"},
    {
        "name": "GitLab",
        "url": "https://gitlab.com/{}",
        "check_url": "https://gitlab.com/api/v4/users?username={}",
        "kind": "json_list",
    },
    {
        "name": "Reddit",
        "url": "https://www.reddit.com/user/{}",
        "check_url": "https://www.reddit.com/user/{}/about.json",
    },
    {
        "name": "Medium",
        "url": "https://medium.com/@{}",
        "check_url": "https://medium.com/feed/@{}",
    },
]


async def exists(client, site, name):
    """Returns (True/False/None, reason). None means we could not tell."""
    url = site.get("check_url", site["url"]).format(name)
    try:
        response = await client.get(url)
    except httpx.HTTPError:
        return None, "Could not reach the site."

    if site.get("kind") == "json_list":
        if response.status_code != 200:
            return None, f"Site answered with code {response.status_code}."
        try:
            return len(response.json()) > 0, ""
        except ValueError:
            return None, "Site gave an unexpected answer."

    if response.status_code == 200:
        return True, ""
    if response.status_code == 404:
        return False, ""
    return None, f"Site answered with code {response.status_code}."


async def check_site(client, site, username):
    (real, real_why), (control, control_why) = await asyncio.gather(
        exists(client, site, username),
        exists(client, site, CONTROL_NAME),
    )
    result = {"source": site["name"], "status": "couldnt_verify",
              "data": {}, "reason": ""}

    if real is None:
        result["reason"] = real_why
    elif real is False:
        result["status"] = "not_found"
    elif control is None:
        result["reason"] = control_why or "Safety check failed."
    elif control is True:
        result["reason"] = "Site gives the same answer for any name."
    else:
        result["status"] = "likely"
        result["data"] = {"profile_url": site["url"].format(username)}
    return result


async def check_usernames(username):
    async with httpx.AsyncClient(
        timeout=10, headers=HEADERS, follow_redirects=True
    ) as client:
        return await asyncio.gather(
            *(check_site(client, site, username) for site in SITES)
        )
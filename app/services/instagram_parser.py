from typing import Dict, Any, List
import httpx
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


class ProfilePrivateError(Exception):
    pass


class ProfileNotFoundError(Exception):
    pass


async def fetch_profile_html(username: str) -> str:
    url = f"https://www.instagram.com/{username}/"
    async with httpx.AsyncClient(follow_redirects=True, headers=HEADERS, timeout=20.0) as client:
        resp = await client.get(url)
    if resp.status_code == 404:
        raise ProfileNotFoundError()
    resp.raise_for_status()
    return resp.text


def parse_profile(html: str, username: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "lxml")

    # Heuristic: meta property og:title contains "Full Name (@username)" when public
    full_name = None
    og_title = soup.find("meta", {"property": "og:title"})
    if og_title and og_title.get("content"):
        content = og_title.get("content")
        if "(@" in content and ")" in content:
            full_name = content.split("(@")[0].strip()

    # Bio and profile image from og tags
    bio = None
    og_desc = soup.find("meta", {"property": "og:description"})
    if og_desc and og_desc.get("content"):
        bio = og_desc.get("content")

    profile_pic_url = None
    og_image = soup.find("meta", {"property": "og:image"})
    if og_image and og_image.get("content"):
        profile_pic_url = og_image.get("content")

    # Attempt to extract counts from JSON inside script tags
    followers = None
    following = None
    posts = None
    latest_photos: List[str] = []

    # Instagram often embeds data in window._sharedData or similar JSON; try to parse
    scripts = soup.find_all("script")
    for s in scripts:
        txt = s.string or ""
        if not txt:
            continue
        if "edge_followed_by" in txt and "edge_follow" in txt and "edge_owner_to_timeline_media" in txt:
            # very rough parsing to avoid full JSON extraction if blocked
            try:
                import json, re
                json_text_matches = re.findall(r"\{.*\}", txt, re.DOTALL)
                for candidate in json_text_matches:
                    if "edge_owner_to_timeline_media" in candidate and "edge_followed_by" in candidate:
                        data = json.loads(candidate)
                        break
                else:
                    continue
                user = data
                # Walk down to user dict if wrapped
                for key in [
                    "entry_data",
                    "ProfilePage",
                    0,
                    "graphql",
                    "user",
                ]:
                    if isinstance(key, int):
                        user = user[key]
                    else:
                        user = user.get(key)
                        if user is None:
                            break
                if user is None:
                    continue
                followers = user.get("edge_followed_by", {}).get("count")
                following = user.get("edge_follow", {}).get("count")
                posts = user.get("edge_owner_to_timeline_media", {}).get("count")
                edges = user.get("edge_owner_to_timeline_media", {}).get("edges", [])
                for edge in edges[:3]:
                    node = edge.get("node", {})
                    display_url = node.get("display_url")
                    if display_url:
                        latest_photos.append(display_url)
                is_private = user.get("is_private")
                if is_private:
                    raise ProfilePrivateError()
                break
            except ProfilePrivateError:
                raise
            except Exception:
                continue

    # If counts still None, try heuristic from meta description pattern: "X Followers, Y Following, Z Posts - See Instagram photos ..."
    if followers is None and og_desc and og_desc.get("content"):
        import re
        m = re.search(r"([\d,.]+) Followers, ([\d,.]+) Following, ([\d,.]+) Posts", og_desc.get("content"))
        if m:
            def parse_num(s: str) -> int:
                s = s.replace(",", "")
                if "k" in s.lower():
                    return int(float(s.lower().replace("k", "")) * 1000)
                if "m" in s.lower():
                    return int(float(s.lower().replace("m", "")) * 1000000)
                return int(float(s))
            followers = parse_num(m.group(1))
            following = parse_num(m.group(2))
            posts = parse_num(m.group(3))

    result: Dict[str, Any] = {
        "username": username,
        "full_name": full_name or "",
        "bio": bio or "",
        "profile_pic_url": profile_pic_url or "",
        "followers": followers if followers is not None else 0,
        "following": following if following is not None else 0,
        "posts": posts if posts is not None else 0,
        "latest_photos": latest_photos,
    }
    return result


async def get_profile(username: str) -> Dict[str, Any]:
    html = await fetch_profile_html(username)
    return parse_profile(html, username)


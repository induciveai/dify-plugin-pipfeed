from typing import Any
from urllib.parse import urlsplit

import requests

ENDPOINT = "https://prod.api.market/api/v1/pipfeed/parse/extract"

PUBLISHER_REFUSALS = {
    "upstream_blocked": "it blocked the request as automated",
    "auth_required": "the page needs a login",
    "paywall": "the page is behind a paywall",
}

CODE_MESSAGES = {
    "rate_limited": "The publisher's site is rate limiting requests. Try again later.",
    "no_content": "PipFeed got no article text from this page. The site may be blocking automated readers, "
    "the page may need JavaScript, or it may not hold an article.",
    "not_an_article": "This URL does not look like an article page.",
    "timeout": "The page took too long to answer. Try again later.",
}

KEY_REJECTED = "api.market rejected the request. Check your api.market key and PipFeed plan."
KEY_MALFORMED = "Your api.market key contains spaces or other characters a key cannot hold. Paste it again."


class PipFeedError(Exception):
    pass


def extract(url: str, api_key: str) -> dict[str, Any]:
    url = (url or "").strip()
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise PipFeedError("Enter a full article address that starts with http:// or https://.")
    api_key = (api_key or "").strip()
    if not api_key:
        raise PipFeedError("Add your api.market key in the plugin settings.")
    if not all("!" <= char <= "~" for char in api_key):
        raise PipFeedError(KEY_MALFORMED)
    try:
        response = requests.post(
            ENDPOINT,
            json={"url": url},
            headers={"x-api-market-key": api_key},
            timeout=40,
            allow_redirects=False,
        )
    except requests.Timeout:
        raise PipFeedError(CODE_MESSAGES["timeout"]) from None
    except (requests.RequestException, ValueError):
        raise PipFeedError("Could not reach PipFeed. Try again later.") from None
    try:
        body = response.json()
    except ValueError:
        body = None
    body = body if isinstance(body, dict) else {}
    failure = body.get("error")
    if response.status_code == 200 and not failure and (body.get("text") or body.get("markdown")):
        return body
    raise PipFeedError(describe_failure(response.status_code, body))


def describe_failure(status: int, body: dict[str, Any]) -> str:
    error = body.get("error")
    failure = error if isinstance(error, dict) else {}
    code = failure.get("code")
    detail = failure.get("msg") or body.get("message")
    if code in PUBLISHER_REFUSALS:
        return f"The publisher refuses this request: {PUBLISHER_REFUSALS[code]}."
    if code in CODE_MESSAGES:
        return CODE_MESSAGES[code]
    if not error and (status in (401, 403, 429) or "api-market-key" in str(detail).lower()):
        return KEY_REJECTED
    if status == 504:
        return CODE_MESSAGES["timeout"]
    if status == 200 and not detail:
        return CODE_MESSAGES["no_content"]
    return str(detail or f"PipFeed request failed with HTTP {status}.")

"""URL canonicalization and job key helpers."""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

# Tracking / analytics query params stripped during URL canonicalization.
_TRACKING_PARAMS = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "utm_id",
        "utm_name",
        "utm_reader",
        "utm_social",
        "utm_social-type",
        "utm_brand",
        "gclid",
        "gbraid",
        "wbraid",
        "fbclid",
        "msclkid",
        "mc_cid",
        "mc_eid",
        "igshid",
        "si",
        "ref",
        "ref_src",
        "ref_url",
        "source",
        "src",
        "ncid",
        "cmpid",
        "campaign_id",
        "campaignid",
        "affiliate",
        "aff_id",
        "yclid",
        "_ga",
        "_gl",
        "spm",
        "trk",
        "trackingid",
        "tracking_id",
    }
)

_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_WHITESPACE = re.compile(r"\s+")


def canonicalize_url(url: str) -> str:
    """Normalize a job URL for Level-1 dedupe.

    - Lowercases scheme/host
    - Strips fragments
    - Removes common tracking query params
    - Sorts remaining query params
    - Drops default ports and trailing slash (except root)
    """
    raw = (url or "").strip()
    if not raw:
        raise ValueError("URL is empty")

    parsed = urlparse(raw)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(f"URL must include scheme and host: {url!r}")

    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    if "@" in netloc:
        # Drop credentials if present
        netloc = netloc.rsplit("@", 1)[-1]

    if scheme == "http" and netloc.endswith(":80"):
        netloc = netloc[:-3]
    elif scheme == "https" and netloc.endswith(":443"):
        netloc = netloc[:-4]

    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    kept: list[tuple[str, str]] = []
    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        if key.lower() in _TRACKING_PARAMS:
            continue
        kept.append((key, value))
    kept.sort(key=lambda kv: (kv[0].lower(), kv[1]))
    query = urlencode(kept, doseq=True)

    return urlunparse((scheme, netloc, path, "", query, ""))


def company_key(name: str) -> str:
    """Stable key for company-level matching."""
    return _slug_key(name)


def title_key(title: str) -> str:
    """Stable key for title-level matching."""
    return _slug_key(title)


def location_key(location: str | None) -> str | None:
    if location is None:
        return None
    cleaned = location.strip()
    if not cleaned:
        return None
    return _slug_key(cleaned)


def _slug_key(value: str) -> str:
    lowered = value.strip().lower()
    collapsed = _WHITESPACE.sub(" ", lowered)
    slug = _NON_ALNUM.sub("-", collapsed).strip("-")
    return slug or "unknown"


def urls_equivalent(a: str, b: str) -> bool:
    """True when two URLs canonicalize to the same value."""
    try:
        return canonicalize_url(a) == canonicalize_url(b)
    except ValueError:
        return False

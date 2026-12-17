"""Utilitas tampilan: sorotan kata kueri yang aman dari XSS."""
import html
import re


def highlight(text: str, query: str) -> str:
    """Teks di-escape lebih dulu, baru kata kueri dibungkus <mark>."""
    safe = html.escape(text)
    terms = sorted({t for t in re.findall(r"[^\W_]+", query.lower()) if len(t) > 2}, key=len, reverse=True)
    if not terms:
        return safe
    pat = re.compile(r"(?<![^\W_])(" + "|".join(map(re.escape, terms)) + r")(?![^\W_])", re.IGNORECASE)
    return pat.sub(r"<mark>\1</mark>", safe)

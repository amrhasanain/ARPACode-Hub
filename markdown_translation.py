"""Translate Markdown prose while keeping examples and technical tokens intact."""

from functools import lru_cache
from html import unescape
import os
import re

import httpx


MYMEMORY_URL = "https://api.mymemory.translated.net/get"
_client = httpx.Client(timeout=25)
_TEST_SECTION = re.compile(
    r"^\s{0,3}#{1,6}\s*(?:examples?|samples?|tests?|test\s+cases?|"
    r"sample\s+tests?|مثال|أمثلة|الاختبارات?|حالات\s+الاختبار)(?:\s|:|$)",
    re.IGNORECASE,
)
_PROTECTED = re.compile(
    r"`+[^`]*`+|https?://[^\s)]+|\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?|"
    r"<=|>=|==|!=|->|=>|[=+*/^%<>]|\*\*|__|(?<!\w)\*(?!\s)|"
    r"(?<!\w)_(?!\s)|\b[A-Z]\b|\b[A-Z][A-Z0-9_]+\b"
)


class TranslationError(RuntimeError):
    pass


def description_language(text):
    arabic = len(re.findall(r"[\u0600-\u06ff]", text or ""))
    latin = len(re.findall(r"[A-Za-z]", text or ""))
    return "ar" if arabic > latin else "en"


def _translate_chunk(text, source, target):
    if not text.strip():
        return text
    params = {"q": text, "langpair": f"{source}|{target}"}
    contact = os.environ.get("MYMEMORY_EMAIL")
    if contact:
        params["de"] = contact
    try:
        response = _client.get(MYMEMORY_URL, params=params)
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise TranslationError("MyMemory translation request failed") from error
    if payload.get("responseStatus") != 200:
        raise TranslationError(payload.get("responseDetails") or "Translation unavailable")
    translated = payload.get("responseData", {}).get("translatedText")
    if not isinstance(translated, str) or not translated:
        raise TranslationError("The translation service returned an empty result")
    return unescape(translated)


def _split_short(text, max_bytes=430):
    words = text.split(" ")
    chunks, current = [], ""
    for word in words:
        candidate = f"{current} {word}" if current else word
        if current and len(candidate.encode("utf-8")) > max_bytes:
            chunks.append(current)
            current = word
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def _translate_line(line, source, target):
    prefix_match = re.match(r"^(\s{0,3}(?:#{1,6}\s+|>\s?|[-*+]\s+|\d+[.)]\s+))", line)
    prefix = prefix_match.group(1) if prefix_match else ""
    prose = line[len(prefix):]
    def translate_prose(segment):
        if not segment.strip():
            return segment
        leading = segment[:len(segment) - len(segment.lstrip())]
        trailing = segment[len(segment.rstrip()):]
        content = segment.strip()
        translated_chunks = [
            _translate_chunk(chunk, source, target)
            for chunk in _split_short(content)
        ]
        return leading + " ".join(translated_chunks) + trailing

    pieces = []
    cursor = 0
    for match in _PROTECTED.finditer(prose):
        pieces.append(translate_prose(prose[cursor:match.start()]))
        pieces.append(match.group(0))
        cursor = match.end()
    pieces.append(translate_prose(prose[cursor:]))
    return prefix + "".join(pieces)


@lru_cache(maxsize=256)
def translate_markdown(text, target):
    if target not in {"ar", "en"}:
        raise ValueError("Target language must be 'ar' or 'en'")
    source = description_language(text)
    if source == target:
        return text

    output = []
    in_code = False
    in_examples = False
    for line in (text or "").splitlines():
        stripped = line.strip()
        if _TEST_SECTION.match(line):
            in_examples = True
        if in_examples:
            output.append(line)
            continue
        if stripped.startswith("```"):
            output.append(line)
            in_code = not in_code
            continue
        if in_code or not stripped or stripped.startswith("|"):
            output.append(line)
            continue
        if re.search(r"\d", line) and re.search(r"(?:<=|>=|==|!=|[=<>^])", line):
            output.append(line)
            continue
        output.append(_translate_line(line, source, target))
    return "\n".join(output)

"""Secure session key storage and OpenAI-compatible Markdown translation."""

import base64
import hashlib
import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit

import httpx
from cryptography.fernet import Fernet, InvalidToken


class TranslationProviderError(RuntimeError):
    pass


def _cipher(secret_key):
    if isinstance(secret_key, bytes):
        raw_key = secret_key
    else:
        raw_key = str(secret_key or "").encode("utf-8")
    if not raw_key:
        raise TranslationProviderError("The server session secret is not configured.")
    encryption_key = base64.urlsafe_b64encode(hashlib.sha256(raw_key).digest())
    return Fernet(encryption_key)


def encrypt_api_key(api_key, secret_key):
    return _cipher(secret_key).encrypt(api_key.encode("utf-8")).decode("ascii")


def decrypt_api_key(encrypted_key, secret_key):
    try:
        return _cipher(secret_key).decrypt(encrypted_key.encode("ascii")).decode("utf-8")
    except (InvalidToken, ValueError, UnicodeError) as error:
        raise TranslationProviderError("Please save your provider settings again.") from error


def normalize_provider_endpoint(value):
    value = (value or "").strip()
    if len(value) > 2048:
        raise TranslationProviderError("The provider URL is too long.")

    parsed = urlsplit(value)
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise TranslationProviderError("Enter an HTTPS provider URL without credentials or query parameters.")

    hostname = parsed.hostname.rstrip(".").lower()
    if hostname == "localhost" or hostname.endswith(".local"):
        raise TranslationProviderError("The provider URL must point to a public HTTPS host.")
    try:
        addresses = {ipaddress.ip_address(hostname)}
    except ValueError:
        try:
            addresses = {
                ipaddress.ip_address(result[4][0])
                for result in socket.getaddrinfo(hostname, parsed.port or 443, type=socket.SOCK_STREAM)
            }
        except (OSError, ValueError) as error:
            raise TranslationProviderError("The provider host could not be reached.") from error
    if not addresses or any(not address.is_global for address in addresses):
        raise TranslationProviderError("The provider URL must resolve to a public host.")

    path = parsed.path.rstrip("/")
    if path.endswith("/chat/completions"):
        endpoint_path = path
    elif path.endswith("/v1"):
        endpoint_path = f"{path}/chat/completions"
    else:
        endpoint_path = f"{path}/v1/chat/completions" if path else "/v1/chat/completions"

    host = parsed.netloc
    return urlunsplit(("https", host, endpoint_path, "", ""))


def translate_markdown_with_provider(markdown, endpoint, model, api_key):
    if not isinstance(markdown, str) or not markdown.strip():
        raise TranslationProviderError("The problem statement is empty.")
    if len(markdown) > 12000:
        raise TranslationProviderError("The problem statement is too long to translate.")

    messages = [
        {
            "role": "system",
            "content": (
                "Translate the supplied programming problem statement into clear Arabic. "
                "Translate explanatory prose, but preserve its Markdown structure and meaning. "
                "Do not change any numbers, mathematical expressions, symbols, variable names, "
                "URLs, inline code, fenced code blocks, tables, or sample/test-case data. "
                "Keep all input/output values and expected answers exactly unchanged. "
                "Do not add explanations or wrap the result in a new code fence. "
                "Return only the translated Markdown."
            ),
        },
        {"role": "user", "content": markdown},
    ]

    try:
        with httpx.Client(timeout=httpx.Timeout(60.0), follow_redirects=False, trust_env=False) as client:
            response = client.post(
                endpoint,
                headers={"Authorization": f"Bearer {api_key}"},
                json={"model": model, "messages": messages, "temperature": 0.1},
            )
            if len(response.content) > 1024 * 1024:
                raise TranslationProviderError("The translation provider returned too much data.")
            if response.status_code >= 400:
                raise TranslationProviderError(
                    f"The translation provider returned HTTP {response.status_code}. Check the URL, key, and model."
                )
            payload = response.json()
    except TranslationProviderError:
        raise
    except (httpx.HTTPError, ValueError) as error:
        raise TranslationProviderError("Could not get a valid response from the translation provider.") from error

    try:
        translated = payload["choices"][0]["message"]["content"]
        if isinstance(translated, list):
            translated = "".join(
                item.get("text", "") for item in translated if isinstance(item, dict)
            )
    except (KeyError, IndexError, TypeError) as error:
        raise TranslationProviderError("The provider returned an unsupported response format.") from error
    if not isinstance(translated, str) or not translated.strip():
        raise TranslationProviderError("The provider returned an empty translation.")
    return translated.strip()

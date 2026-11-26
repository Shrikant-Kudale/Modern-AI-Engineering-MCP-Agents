"""Client-side OAuth 2.1 checks: PKCE, RFC 8707, RFC 9207 and CIMD validation."""
from __future__ import annotations

import base64
import hashlib
import ipaddress
import secrets
import socket
from urllib.parse import urlencode, urlsplit


def pkce() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode()).digest()
    return verifier, base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def authorization_url(endpoint: str, client_id: str, redirect_uri: str, resource: str,
                      scope: str) -> tuple[str, dict]:
    verifier, challenge = pkce()
    state = secrets.token_urlsafe(24)
    query = urlencode({"response_type": "code", "client_id": client_id, "redirect_uri": redirect_uri,
                       "scope": scope, "state": state, "resource": resource,
                       "code_challenge": challenge, "code_challenge_method": "S256"})
    return f"{endpoint}?{query}", {"state": state, "code_verifier": verifier}


def check_authorization_response(params: dict, expected_state: str, expected_issuer: str) -> str:
    if params.get("state") != expected_state:
        raise ValueError("state mismatch")
    if params.get("iss") != expected_issuer:
        raise ValueError("issuer mismatch (RFC 9207)")
    if "error" in params:
        raise ValueError(f"authorisation failed: {params['error']}")
    return params["code"]


def assert_public_https(url: str) -> None:
    """SSRF pre-check. The fetcher must also pin the resolved address and refuse redirects."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.path in ("", "/"):
        raise ValueError("client_id must be an https URL with a path")
    for info in socket.getaddrinfo(parts.hostname, parts.port or 443):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("client_id resolves to a non-public address")


def validate_client_metadata(client_id_url: str, document: dict, redirect_uri: str) -> None:
    if document.get("client_id") != client_id_url:
        raise ValueError("client_id does not match document URL")
    if not document.get("client_name"):
        raise ValueError("client_name required")
    if redirect_uri not in document.get("redirect_uris", []):
        raise ValueError("redirect_uri not registered")

"""Sign and verify A2A Agent Cards with ES256 detached-payload style signatures."""
from __future__ import annotations

import base64
import json

from jwt.api_jws import PyJWS


def canonical(card: dict) -> bytes:
    body = {k: v for k, v in card.items() if k != "signatures"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sign_card(card: dict, private_key: object, kid: str) -> dict:
    compact = PyJWS().encode(canonical(card), private_key, algorithm="ES256",
                             headers={"typ": "JOSE", "kid": kid})
    protected, _, signature = compact.split(".")
    return {**card, "signatures": [{"protected": protected, "signature": signature}]}


def verify_card(card: dict, trusted_keys: dict[str, object]) -> str:
    """Return the key id that verified the card, or raise ValueError."""
    payload = base64.urlsafe_b64encode(canonical(card)).rstrip(b"=").decode()
    for entry in card.get("signatures", []):
        try:
            compact = f"{entry['protected']}.{payload}.{entry['signature']}"
            kid = PyJWS().get_unverified_header(compact)["kid"]
            PyJWS().decode(compact, trusted_keys[kid], algorithms=["ES256"])
            return kid
        except Exception:  # try the next signature; fail closed below
            continue
    raise ValueError("no trusted signature on agent card")

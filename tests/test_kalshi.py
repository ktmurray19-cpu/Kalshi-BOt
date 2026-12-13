import base64

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from kalshi import Kalshi, clean_key_id


def _pem_pair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                            serialization.NoEncryption()).decode()
    return key.public_key(), pem


def test_signature_verifies_over_timestamp_method_path():
    pub, pem = _pem_pair()
    k = Kalshi("key-123", pem)
    h = k._sign("GET", "/portfolio/balance?limit=5")
    assert h["KALSHI-ACCESS-KEY"] == "key-123"
    msg = (h["KALSHI-ACCESS-TIMESTAMP"] + "GET" + "/trade-api/v2/portfolio/balance").encode()
    pub.verify(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]), msg,
               padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
               hashes.SHA256())   # raises if wrong


def test_buy_no_is_an_ask_on_the_yes_leg(monkeypatch):
    _, pem = _pem_pair()
    k = Kalshi("key-123", pem)
    sent = {}
    monkeypatch.setattr(k, "_req", lambda method, path, params=None, body=None, auth=False:
                        sent.update(method=method, path=path, body=body, auth=auth) or {})
    k.buy("KXHIGHNY-26DEC13-B55.5", "no", 3, 0.62)
    assert sent["path"] == "/portfolio/events/orders" and sent["auth"]
    b = sent["body"]
    assert b["side"] == "ask" and b["price"] == "0.38" and b["count"] == "3"
    assert b["time_in_force"] == "immediate_or_cancel"
    k.buy("KXHIGHNY-26DEC13-B55.5", "yes", 2, 0.35)
    assert sent["body"]["side"] == "bid" and sent["body"]["price"] == "0.35"


def test_clean_key_id_handles_messy_pastes():
    uid = "a1b2c3d4-5678-90ab-cdef-1234567890ab"
    assert clean_key_id(uid) == uid
    assert clean_key_id(f"  {uid}\r\n") == uid
    assert clean_key_id(f"Key ID:\n{uid}\n") == uid
    assert clean_key_id("plain-key\nsecond line") == "plain-key"
    assert clean_key_id("   ") is None


def test_collect_parses_live_and_archived_candles():
    from collect import parse, has_prices
    live = [{"end_period_ts": 1, "yes_bid": {"close_dollars": "0.21"}, "yes_ask": {"close_dollars": "0.22"},
             "price": {"close_dollars": "0.21"}, "volume_fp": "5"}]
    arch = [{"end_period_ts": 2, "yes_bid": {"close": "0.01"}, "yes_ask": {"close": "0.02"},
             "price": {"close": "0.01"}, "volume": "197.04"}]
    assert parse(live) == [[1, 0.21, 0.22, 0.21, 5.0]]
    assert parse(arch) == [[2, 0.01, 0.02, 0.01, 197.04]]
    assert has_prices({"a": parse(arch)}) and not has_prices({"a": [[3, None, None, None, 0.0]]})

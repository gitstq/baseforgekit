"""Core codecs for BaseForgeKit.

Zero-dependency implementations of:

* Base32 (RFC 4648, standard and base32hex alphabets, optional padding)
* Base58 (Bitcoin and Flickr alphabets, Base58Check-style checksum)
* Base62 (digits + upper + lower)
* A generic radix codec for arbitrary custom alphabets

All encoders take ``bytes`` and return ``str``; all decoders take ``str``
and return ``bytes``.  Invalid input raises :class:`ValueError` (or the
:class:`ChecksumError` subclass for checksum mismatches).
"""

from __future__ import annotations

import hashlib

__all__ = [
    "ALPHABETS",
    "BASE32_ALPHABET",
    "BASE32_HEX_ALPHABET",
    "BASE58_BITCOIN_ALPHABET",
    "BASE58_FLICKR_ALPHABET",
    "BASE62_ALPHABET",
    "BaseCodec",
    "ChecksumError",
    "b32decode",
    "b32encode",
    "b32hexdecode",
    "b32hexencode",
    "b58check_decode",
    "b58check_encode",
    "b58decode",
    "b58encode",
    "b62decode",
    "b62encode",
    "checksum",
]

BASE32_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
BASE32_HEX_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUV"
BASE58_BITCOIN_ALPHABET = (
    "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
)
BASE58_FLICKR_ALPHABET = (
    "123456789abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ"
)
BASE62_ALPHABET = (
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
)

#: Named alphabets usable wherever an ``alphabet`` argument is accepted.
ALPHABETS = {
    "base32": BASE32_ALPHABET,
    "base32hex": BASE32_HEX_ALPHABET,
    "bitcoin": BASE58_BITCOIN_ALPHABET,
    "flickr": BASE58_FLICKR_ALPHABET,
    "base62": BASE62_ALPHABET,
}

_CHECKSUM_LEN = 4


class ChecksumError(ValueError):
    """Raised when a checksummed payload fails verification."""


def checksum(payload: bytes) -> bytes:
    """Return the 4-byte Base58Check-style checksum of *payload*.

    It is the first four bytes of the double SHA-256 of the payload,
    exactly as used by Bitcoin addresses.
    """
    return hashlib.sha256(hashlib.sha256(payload).digest()).digest()[
        :_CHECKSUM_LEN
    ]


def _resolve_alphabet(alphabet: str) -> str:
    """Accept a known alphabet name or a literal alphabet string."""
    return ALPHABETS.get(alphabet, alphabet)


def _validate_alphabet(alphabet: str) -> None:
    if len(alphabet) < 2:
        raise ValueError("alphabet must contain at least 2 characters")
    if len(set(alphabet)) != len(alphabet):
        raise ValueError("alphabet characters must be unique")


class BaseCodec:
    """Radix (big-integer) codec for an arbitrary alphabet.

    Leading zero bytes are preserved as leading ``alphabet[0]``
    characters, the same convention Base58 uses for the ``1`` prefix
    of Bitcoin addresses.

    >>> codec = BaseCodec("0123456789abcdef")
    >>> codec.encode(b"\\x00\\xff")
    '0ff'
    >>> codec.decode("0ff")
    b'\\x00\\xff'
    """

    def __init__(self, alphabet: str) -> None:
        alphabet = _resolve_alphabet(alphabet)
        _validate_alphabet(alphabet)
        self.alphabet = alphabet
        self.base = len(alphabet)
        self._index = {ch: i for i, ch in enumerate(alphabet)}

    def encode(self, data: bytes) -> str:
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("data must be bytes")
        data = bytes(data)
        if not data:
            return ""
        # Count leading zero bytes; each becomes one leading zero char.
        zeros = 0
        for byte in data:
            if byte == 0:
                zeros += 1
            else:
                break
        value = int.from_bytes(data, "big")
        chars = []
        while value > 0:
            value, rem = divmod(value, self.base)
            chars.append(self.alphabet[rem])
        return self.alphabet[0] * zeros + "".join(reversed(chars))

    def decode(self, text: str) -> bytes:
        if not isinstance(text, str):
            raise TypeError("text must be str")
        if not text:
            return b""
        value = 0
        for ch in text:
            digit = self._index.get(ch)
            if digit is None:
                raise ValueError(
                    "invalid character {!r} for alphabet {!r}".format(
                        ch, self.alphabet
                    )
                )
            value = value * self.base + digit
        zeros = 0
        for ch in text:
            if ch == self.alphabet[0]:
                zeros += 1
            else:
                break
        body = value.to_bytes((value.bit_length() + 7) // 8, "big") if value else b""
        return b"\x00" * zeros + body

    def encode_check(self, payload: bytes) -> str:
        """Encode *payload* with a 4-byte checksum appended first."""
        return self.encode(bytes(payload) + checksum(bytes(payload)))

    def decode_check(self, text: str) -> bytes:
        """Decode and verify the checksum; return the payload only."""
        raw = self.decode(text)
        if len(raw) < _CHECKSUM_LEN:
            raise ChecksumError("payload too short to contain a checksum")
        payload, given = raw[:-_CHECKSUM_LEN], raw[-_CHECKSUM_LEN:]
        if checksum(payload) != given:
            raise ChecksumError("checksum mismatch")
        return payload


# ---------------------------------------------------------------------------
# Base32 (RFC 4648) -- bitwise codec, implemented from the spec.
# ---------------------------------------------------------------------------

# Valid unpadded lengths modulo 8 and the padding each one needs.
_B32_PAD_FOR_LEN = {0: 0, 2: 6, 4: 4, 5: 3, 7: 1}


def _b32_encode(data: bytes, alphabet: str, padding: bool) -> str:
    if not data:
        return ""
    out = []
    buffer = 0
    bits = 0
    for byte in data:
        buffer = (buffer << 8) | byte
        bits += 8
        while bits >= 5:
            bits -= 5
            out.append(alphabet[(buffer >> bits) & 0x1F])
    if bits:
        out.append(alphabet[(buffer << (5 - bits)) & 0x1F])
    text = "".join(out)
    if padding:
        text += "=" * (-len(text) % 8)
    return text


def _b32_decode(text: str, alphabet: str, casefold: bool) -> bytes:
    if casefold:
        text = text.upper()
    stripped = text.rstrip("=")
    pad_len = len(text) - len(stripped)
    if "=" in stripped:
        raise ValueError("padding '=' may only appear at the end")
    remainder = len(stripped) % 8
    if remainder not in _B32_PAD_FOR_LEN:
        raise ValueError(
            "invalid base32 length: {} characters".format(len(stripped))
        )
    if pad_len and pad_len != _B32_PAD_FOR_LEN[remainder]:
        raise ValueError(
            "incorrect padding: expected {} '=' characters, got {}".format(
                _B32_PAD_FOR_LEN[remainder], pad_len
            )
        )
    index = {ch: i for i, ch in enumerate(alphabet)}
    out = bytearray()
    buffer = 0
    bits = 0
    for ch in stripped:
        digit = index.get(ch)
        if digit is None:
            raise ValueError("invalid base32 character {!r}".format(ch))
        buffer = (buffer << 5) | digit
        bits += 5
        if bits >= 8:
            bits -= 8
            out.append((buffer >> bits) & 0xFF)
    return bytes(out)


def b32encode(data: bytes, *, padding: bool = True) -> str:
    """Encode *data* as RFC 4648 Base32 (``A-Z2-7`` alphabet)."""
    return _b32_encode(bytes(data), BASE32_ALPHABET, padding)


def b32decode(text: str, *, casefold: bool = False) -> bytes:
    """Decode RFC 4648 Base32.  Padding is optional on input."""
    return _b32_decode(text, BASE32_ALPHABET, casefold)


def b32hexencode(data: bytes, *, padding: bool = True) -> str:
    """Encode *data* as RFC 4648 base32hex (``0-9A-V`` alphabet)."""
    return _b32_encode(bytes(data), BASE32_HEX_ALPHABET, padding)


def b32hexdecode(text: str, *, casefold: bool = False) -> bytes:
    """Decode RFC 4648 base32hex.  Padding is optional on input."""
    return _b32_decode(text, BASE32_HEX_ALPHABET, casefold)


# ---------------------------------------------------------------------------
# Base58 / Base62 -- radix codecs with named alphabets.
# ---------------------------------------------------------------------------

_B58_CODECS = {
    "bitcoin": BaseCodec(BASE58_BITCOIN_ALPHABET),
    "flickr": BaseCodec(BASE58_FLICKR_ALPHABET),
}
_B62_CODEC = BaseCodec(BASE62_ALPHABET)


def _b58_codec(alphabet: str) -> BaseCodec:
    codec = _B58_CODECS.get(alphabet)
    return codec if codec is not None else BaseCodec(alphabet)


def b58encode(data: bytes, *, alphabet: str = "bitcoin") -> str:
    """Encode *data* as Base58.

    *alphabet* is ``"bitcoin"`` (default), ``"flickr"``, or a literal
    58-character custom alphabet.
    """
    return _b58_codec(alphabet).encode(data)


def b58decode(text: str, *, alphabet: str = "bitcoin") -> bytes:
    """Decode Base58 text; see :func:`b58encode` for *alphabet*."""
    return _b58_codec(alphabet).decode(text)


def b58check_encode(payload: bytes, *, alphabet: str = "bitcoin") -> str:
    """Encode *payload* with a Base58Check checksum appended."""
    return _b58_codec(alphabet).encode_check(payload)


def b58check_decode(text: str, *, alphabet: str = "bitcoin") -> bytes:
    """Decode Base58Check text, verifying the checksum."""
    return _b58_codec(alphabet).decode_check(text)


def b62encode(data: bytes) -> str:
    """Encode *data* as Base62 (``0-9A-Za-z``)."""
    return _B62_CODEC.encode(data)


def b62decode(text: str) -> bytes:
    """Decode Base62 text."""
    return _B62_CODEC.decode(text)

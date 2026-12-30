"""BaseForgeKit: zero-dependency Base32 / Base58 / Base62 codecs.

>>> import baseforgekit as bf
>>> bf.b58encode(b"Hello World!")
'2NEpo7TZRRrLZSi2U'
>>> bf.b32encode(b"foobar")
'MZXW6YTBOI======'
>>> bf.b62decode(bf.b62encode(b"short-id"))
b'short-id'
"""

from .core import (
    ALPHABETS,
    BASE32_ALPHABET,
    BASE32_HEX_ALPHABET,
    BASE58_BITCOIN_ALPHABET,
    BASE58_FLICKR_ALPHABET,
    BASE62_ALPHABET,
    BaseCodec,
    ChecksumError,
    b32decode,
    b32encode,
    b32hexdecode,
    b32hexencode,
    b58check_decode,
    b58check_encode,
    b58decode,
    b58encode,
    b62decode,
    b62encode,
    checksum,
)

__version__ = "0.1.0"

__all__ = [
    "ALPHABETS",
    "BASE32_ALPHABET",
    "BASE32_HEX_ALPHABET",
    "BASE58_BITCOIN_ALPHABET",
    "BASE58_FLICKR_ALPHABET",
    "BASE62_ALPHABET",
    "BaseCodec",
    "ChecksumError",
    "__version__",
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

# BaseForgeKit

Zero-dependency multi-base text encoding for Python: Base32 (RFC 4648, including the base32hex variant), Base58 (Bitcoin / Flickr alphabets, with Base58Check checksums), and Base62, plus arbitrary custom alphabets. Library API and CLI included; standard library only.

[简体中文](README.md) · [繁體中文](README.zh-TW.md)

## Features

- **Base32**: RFC 4648 standard and base32hex alphabets. Encoding can omit `=` padding; decoding accepts padded or unpadded input and validates padding length and characters.
- **Base58**: Bitcoin and Flickr alphabets, leading zero bytes preserved as leading `1`s, optional Base58Check-style 4-byte double-SHA-256 checksum.
- **Base62**: `0-9A-Za-z`, handy for short links and opaque IDs.
- **Custom alphabets**: build a codec for any alphabet with `BaseCodec`, checksums included.
- Invalid characters, bad padding, and checksum mismatches raise descriptive `ValueError`s (checksum failures use the `ChecksumError` subclass).

## Install

```bash
pip install .
# or just drop the baseforgekit/ directory into your project — no dependencies
```

Requires Python 3.8+.

## Library usage

```python
import baseforgekit as bf

bf.b32encode(b"foobar")            # 'MZXW6YTBOI======'
bf.b32encode(b"foobar", padding=False)  # 'MZXW6YTBOI'
bf.b32hexencode(b"foobar")         # 'CPNMUOJ1E8======'
bf.b32decode("MZXW6YTBOI======")   # b'foobar'

bf.b58encode(b"Hello World!")      # '2NEpo7TZRRrLZSi2U'
bf.b58decode("2NEpo7TZRRrLZSi2U")  # b'Hello World!'
bf.b58encode(b"Hello World!", alphabet="flickr")

payload = bytes.fromhex("00010966776006953D5567439E5E39F86A0D273BEE")
bf.b58check_encode(payload)        # '16UwLL9Risc3QfPqBUvKofHmBQ7wMtjvM'
bf.b58check_decode("16UwLL9Risc3QfPqBUvKofHmBQ7wMtjvM")  # payload

bf.b62encode(b"hello")             # '7tQLFHz'
bf.b62decode("7tQLFHz")            # b'hello'

# Custom alphabet
codec = bf.BaseCodec("0123456789abcdef")
codec.encode(b"\x00\xff")          # '0ff'
codec.encode_check(b"data")        # checksummed encoding
```

## CLI usage

```bash
python -m baseforgekit encode --base 58 "Hello World!"
# 2NEpo7TZRRrLZSi2U

python -m baseforgekit decode --base 58 2NEpo7TZRRrLZSi2U
# Hello World!

echo -n foobar | python -m baseforgekit encode --base 32 --no-padding
# MZXW6YTBOI

python -m baseforgekit encode --base 62 --hex deadbeef
python -m baseforgekit encode --base 58 --check forge
```

Options: `--base 32|32hex|58|62`, `--alphabet bitcoin|flickr|<custom>`, `--check` (checksum, bases 58/62), `--no-padding` (Base32), `--hex` (hex byte input/output). Reads stdin when no text argument is given. Invalid input exits with code 1.

## Tests

```bash
python -m unittest discover -s tests -v
```

36 tests covering the RFC 4648 vectors, cross-checks against the stdlib `base64` module, the Base58Check worked example, round-trips, and invalid-input errors.

## License

MIT, see [LICENSE](LICENSE).

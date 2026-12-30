"""Command-line interface for BaseForgeKit.

Examples:
    python -m baseforgekit encode --base 58 "Hello World!"
    python -m baseforgekit decode --base 58 2NEpo7TZRRrLZSi2U
    echo -n foobar | python -m baseforgekit encode --base 32
    python -m baseforgekit encode --base 62 --hex deadbeef
"""

from __future__ import annotations

import argparse
import sys

from . import core

_BASES = ("32", "32hex", "58", "62")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="baseforgekit",
        description="Encode and decode Base32 / Base58 / Base62 text.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("encode", "decode"):
        p = sub.add_parser(name, help="{} input".format(name))
        p.add_argument(
            "--base",
            choices=_BASES,
            default="58",
            help="encoding to use (default: 58)",
        )
        p.add_argument(
            "--alphabet",
            default="bitcoin",
            help="Base58 alphabet: bitcoin, flickr, or a custom string",
        )
        p.add_argument(
            "--check",
            action="store_true",
            help="append/verify a Base58Check-style checksum (base 58/62)",
        )
        p.add_argument(
            "--no-padding",
            action="store_true",
            help="omit '=' padding when encoding base32",
        )
        p.add_argument(
            "--hex",
            action="store_true",
            help="treat encode input / decode output as hex bytes",
        )
        p.add_argument(
            "text",
            nargs="?",
            help="input text (reads stdin when omitted)",
        )
    return parser


def _encode(args, data: bytes) -> str:
    if args.base == "32":
        if args.check:
            raise ValueError("--check is not supported for base32")
        return core.b32encode(data, padding=not args.no_padding)
    if args.base == "32hex":
        if args.check:
            raise ValueError("--check is not supported for base32hex")
        return core.b32hexencode(data, padding=not args.no_padding)
    if args.base == "58":
        if args.check:
            return core.b58check_encode(data, alphabet=args.alphabet)
        return core.b58encode(data, alphabet=args.alphabet)
    # base 62
    if args.check:
        return core.BaseCodec(core.BASE62_ALPHABET).encode_check(data)
    return core.b62encode(data)


def _decode(args, text: str) -> bytes:
    if args.base == "32":
        if args.check:
            raise ValueError("--check is not supported for base32")
        return core.b32decode(text)
    if args.base == "32hex":
        if args.check:
            raise ValueError("--check is not supported for base32hex")
        return core.b32hexdecode(text)
    if args.base == "58":
        if args.check:
            return core.b58check_decode(text, alphabet=args.alphabet)
        return core.b58decode(text, alphabet=args.alphabet)
    if args.check:
        return core.BaseCodec(core.BASE62_ALPHABET).decode_check(text)
    return core.b62decode(text)


def main(argv=None) -> int:
    args = _build_parser().parse_args(argv)
    text = args.text if args.text is not None else sys.stdin.read().rstrip("\n")
    try:
        if args.command == "encode":
            data = bytes.fromhex(text) if args.hex else text.encode("utf-8")
            print(_encode(args, data))
        else:
            data = _decode(args, text.strip())
            if args.hex:
                print(data.hex())
            else:
                sys.stdout.write(data.decode("utf-8") + "\n")
    except (ValueError, UnicodeDecodeError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

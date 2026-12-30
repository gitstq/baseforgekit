"""Tests for BaseForgeKit (unittest, zero third-party dependencies)."""

import base64
import io
import os
import random
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
)

import baseforgekit as bf
from baseforgekit.cli import main as cli_main

# RFC 4648 section 10 test vectors.
RFC4648_BASE32 = [
    (b"", ""),
    (b"f", "MY======"),
    (b"fo", "MZXQ===="),
    (b"foo", "MZXW6==="),
    (b"foob", "MZXW6YQ="),
    (b"fooba", "MZXW6YTB"),
    (b"foobar", "MZXW6YTBOI======"),
]
RFC4648_BASE32HEX = [
    (b"", ""),
    (b"f", "CO======"),
    (b"fo", "CPNG===="),
    (b"foo", "CPNMU==="),
    (b"foob", "CPNMUOG="),
    (b"fooba", "CPNMUOJ1"),
    (b"foobar", "CPNMUOJ1E8======"),
]


class TestBase32(unittest.TestCase):
    def test_rfc4648_vectors_encode(self):
        for raw, encoded in RFC4648_BASE32:
            self.assertEqual(bf.b32encode(raw), encoded)

    def test_rfc4648_vectors_decode(self):
        for raw, encoded in RFC4648_BASE32:
            self.assertEqual(bf.b32decode(encoded), raw)

    def test_base32hex_vectors(self):
        for raw, encoded in RFC4648_BASE32HEX:
            self.assertEqual(bf.b32hexencode(raw), encoded)
            self.assertEqual(bf.b32hexdecode(encoded), raw)

    def test_matches_stdlib(self):
        rng = random.Random(42)
        for length in range(0, 40):
            data = bytes(rng.randrange(256) for _ in range(length))
            self.assertEqual(
                bf.b32encode(data), base64.b32encode(data).decode()
            )
            self.assertEqual(
                bf.b32hexencode(data), base64.b32hexencode(data).decode()
            )

    def test_no_padding_roundtrip(self):
        for raw, encoded in RFC4648_BASE32:
            bare = bf.b32encode(raw, padding=False)
            self.assertEqual(bare, encoded.rstrip("="))
            self.assertEqual(bf.b32decode(bare), raw)

    def test_casefold_decode(self):
        self.assertEqual(bf.b32decode("mzxw6ytboi======", casefold=True), b"foobar")
        with self.assertRaises(ValueError):
            bf.b32decode("mzxw6ytboi======")

    def test_invalid_character(self):
        with self.assertRaises(ValueError):
            bf.b32decode("MZXW6YTB!")
        with self.assertRaises(ValueError):
            bf.b32decode("0189")  # digits outside 2-7

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            bf.b32decode("M")  # length 1 mod 8 is impossible
        with self.assertRaises(ValueError):
            bf.b32decode("MZX")

    def test_wrong_padding(self):
        with self.assertRaises(ValueError):
            bf.b32decode("MY=")  # needs 6 pad chars
        with self.assertRaises(ValueError):
            bf.b32decode("MY=======")  # too many

    def test_padding_in_middle(self):
        with self.assertRaises(ValueError):
            bf.b32decode("MY==MZXQ")


class TestBase58(unittest.TestCase):
    def test_known_vector(self):
        self.assertEqual(bf.b58encode(b"Hello World!"), "2NEpo7TZRRrLZSi2U")
        self.assertEqual(bf.b58decode("2NEpo7TZRRrLZSi2U"), b"Hello World!")

    def test_empty(self):
        self.assertEqual(bf.b58encode(b""), "")
        self.assertEqual(bf.b58decode(""), b"")

    def test_leading_zero_bytes(self):
        self.assertEqual(bf.b58encode(b"\x00\x00hello world"), "11StV1DL6CwTryKyV")
        self.assertEqual(bf.b58decode("11StV1DL6CwTryKyV"), b"\x00\x00hello world")
        self.assertEqual(bf.b58encode(b"\x00\x00\x00"), "111")
        self.assertEqual(bf.b58decode("111"), b"\x00\x00\x00")

    def test_flickr_alphabet_differs(self):
        data = b"Hello World!"
        flickr = bf.b58encode(data, alphabet="flickr")
        self.assertNotEqual(flickr, bf.b58encode(data))
        self.assertEqual(bf.b58decode(flickr, alphabet="flickr"), data)

    def test_custom_alphabet(self):
        reversed_alpha = bf.BASE58_BITCOIN_ALPHABET[::-1]
        encoded = bf.b58encode(b"forge", alphabet=reversed_alpha)
        self.assertEqual(bf.b58decode(encoded, alphabet=reversed_alpha), b"forge")

    def test_invalid_character(self):
        for bad in ("0", "O", "I", "l", "abc!"):
            with self.assertRaises(ValueError):
                bf.b58decode(bad)

    def test_roundtrip_random(self):
        rng = random.Random(7)
        for length in (1, 2, 3, 16, 32, 64):
            data = bytes(rng.randrange(256) for _ in range(length))
            self.assertEqual(bf.b58decode(bf.b58encode(data)), data)


class TestBase58Check(unittest.TestCase):
    # Bitcoin wiki worked example.
    PAYLOAD = bytes.fromhex("00010966776006953D5567439E5E39F86A0D273BEE")
    ADDRESS = "16UwLL9Risc3QfPqBUvKofHmBQ7wMtjvM"

    def test_known_address(self):
        self.assertEqual(bf.b58check_encode(self.PAYLOAD), self.ADDRESS)
        self.assertEqual(bf.b58check_decode(self.ADDRESS), self.PAYLOAD)

    def test_checksum_tamper_detected(self):
        tampered = self.ADDRESS[:-1] + "N"
        with self.assertRaises(bf.ChecksumError):
            bf.b58check_decode(tampered)

    def test_too_short(self):
        with self.assertRaises(bf.ChecksumError):
            bf.b58check_decode(bf.b58encode(b"\x01\x02"))

    def test_check_roundtrip(self):
        for payload in (b"", b"\x00", b"payload", bytes(range(32))):
            encoded = bf.b58check_encode(payload)
            self.assertEqual(bf.b58check_decode(encoded), payload)


class TestBase62(unittest.TestCase):
    def test_roundtrip(self):
        for data in (b"", b"\x00", b"a", b"hello", b"short-id", bytes(range(64))):
            self.assertEqual(bf.b62decode(bf.b62encode(data)), data)

    def test_leading_zero(self):
        self.assertEqual(bf.b62encode(b"\x00\x00a"), "00" + bf.b62encode(b"a"))
        self.assertEqual(bf.b62decode("00" + bf.b62encode(b"a")), b"\x00\x00a")

    def test_alphabet_only(self):
        encoded = bf.b62encode(bytes(range(256)))
        self.assertTrue(set(encoded) <= set(bf.BASE62_ALPHABET))

    def test_invalid_character(self):
        with self.assertRaises(ValueError):
            bf.b62decode("abc-123")
        with self.assertRaises(ValueError):
            bf.b62decode("hello world")


class TestBaseCodec(unittest.TestCase):
    def test_hex_alphabet_codec(self):
        codec = bf.BaseCodec("0123456789abcdef")
        self.assertEqual(codec.encode(b"\x00\xff"), "0ff")
        self.assertEqual(codec.decode("0ff"), b"\x00\xff")

    def test_named_alphabet(self):
        codec = bf.BaseCodec("bitcoin")
        self.assertEqual(codec.alphabet, bf.BASE58_BITCOIN_ALPHABET)

    def test_duplicate_alphabet_rejected(self):
        with self.assertRaises(ValueError):
            bf.BaseCodec("aab")

    def test_short_alphabet_rejected(self):
        with self.assertRaises(ValueError):
            bf.BaseCodec("x")

    def test_generic_checksum(self):
        codec = bf.BaseCodec(bf.BASE62_ALPHABET)
        encoded = codec.encode_check(b"data")
        self.assertEqual(codec.decode_check(encoded), b"data")
        with self.assertRaises(bf.ChecksumError):
            codec.decode_check(encoded[:-1] + "0" if encoded[-1] != "0" else encoded[:-1] + "1")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            bf.b58encode("not bytes")
        with self.assertRaises(TypeError):
            bf.b58decode(b"not str")


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli_main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_encode_decode_58(self):
        code, out, _ = self.run_cli(["encode", "--base", "58", "Hello World!"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "2NEpo7TZRRrLZSi2U")
        code, out, _ = self.run_cli(["decode", "--base", "58", out.strip()])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "Hello World!")

    def test_encode_32_no_padding(self):
        code, out, _ = self.run_cli(
            ["encode", "--base", "32", "--no-padding", "foobar"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "MZXW6YTBOI")

    def test_hex_roundtrip(self):
        code, out, _ = self.run_cli(["encode", "--base", "62", "--hex", "deadbeef"])
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli(
            ["decode", "--base", "62", "--hex", out.strip()]
        )
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "deadbeef")

    def test_check_flag(self):
        code, out, _ = self.run_cli(["encode", "--base", "58", "--check", "forge"])
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli(
            ["decode", "--base", "58", "--check", out.strip()]
        )
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "forge")

    def test_invalid_input_exit_code(self):
        code, _, err = self.run_cli(["decode", "--base", "58", "0OIl"])
        self.assertEqual(code, 1)
        self.assertIn("error", err)


if __name__ == "__main__":
    unittest.main()

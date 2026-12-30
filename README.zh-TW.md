# BaseForgeKit

零依賴的 Python 多進制文字編碼工具：Base32（RFC 4648，含 base32hex 變體）、Base58（Bitcoin / Flickr 字母表，含 Base58Check 校驗和）、Base62，支援自訂字母表。提供函式庫 API 與命令列兩種用法，只用 Python 標準函式庫。

[简体中文](README.md) · [English](README.en.md)

## 特性

- **Base32**：RFC 4648 標準字母表與 base32hex 兩種變體；編碼可省略 `=` 填充，解碼自動接受有/無填充，並驗證填充長度與非法字元。
- **Base58**：Bitcoin 與 Flickr 兩種字母表，前導零位元組依慣例保留為前導 `1`；支援 Base58Check 風格的 4 位元組雙 SHA-256 校驗和。
- **Base62**：`0-9A-Za-z`，適合短連結與不透明 ID。
- **自訂字母表**：`BaseCodec` 可用任意字母表建構編解碼器，同樣支援校驗和。
- 非法字元、錯誤填充、校驗和不符都會拋出訊息明確的 `ValueError`（校驗和錯誤為 `ChecksumError` 子類別）。

## 安裝

```bash
pip install .
# 或直接把 baseforgekit/ 目錄放進你的專案，零依賴
```

要求 Python 3.8+。

## 函式庫用法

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

# 自訂字母表
codec = bf.BaseCodec("0123456789abcdef")
codec.encode(b"\x00\xff")          # '0ff'
codec.encode_check(b"data")        # 帶校驗和編碼
```

## 命令列用法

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

選項：`--base 32|32hex|58|62`、`--alphabet bitcoin|flickr|<自訂>`、`--check`（校驗和，58/62）、`--no-padding`（Base32 省略填充）、`--hex`（輸入/輸出以十六進位位元組表示）。不給文字參數時從 stdin 讀取。非法輸入以結束碼 1 報錯。

## 測試

```bash
python -m unittest discover -s tests -v
```

36 個測試，涵蓋 RFC 4648 官方向量、與標準函式庫 `base64` 交叉驗證、Base58Check 已知地址向量、往返一致性與非法輸入報錯。

## 授權

MIT，見 [LICENSE](LICENSE)。

# BaseForgeKit

零依赖的 Python 多进制文本编码工具：Base32（RFC 4648，含 base32hex 变体）、Base58（Bitcoin / Flickr 字母表，含 Base58Check 校验和）、Base62，支持自定义字母表。提供库 API 与命令行两种用法，只用 Python 标准库。

[English](README.en.md) · [繁體中文](README.zh-TW.md)

## 特性

- **Base32**：RFC 4648 标准字母表与 base32hex 两种变体；编码可省略 `=` 填充，解码自动接受有/无填充，并校验填充长度与非法字符。
- **Base58**：Bitcoin 与 Flickr 两种字母表，前导零字节按惯例保留为前导 `1`；支持 Base58Check 风格的 4 字节双 SHA-256 校验和。
- **Base62**：`0-9A-Za-z`，适合短链接与不透明 ID。
- **自定义字母表**：`BaseCodec` 可用任意字母表构造编解码器，同样支持校验和。
- 非法字符、错误填充、校验和不符都会抛出带明确信息的 `ValueError`（校验和错误为 `ChecksumError` 子类）。

## 安装

```bash
pip install .
# 或直接把 baseforgekit/ 目录放进你的项目，零依赖
```

要求 Python 3.8+。

## 库用法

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

# 自定义字母表
codec = bf.BaseCodec("0123456789abcdef")
codec.encode(b"\x00\xff")          # '0ff'
codec.encode_check(b"data")        # 带校验和编码
```

## 命令行用法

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

选项：`--base 32|32hex|58|62`、`--alphabet bitcoin|flickr|<自定义>`、`--check`（校验和，58/62）、`--no-padding`（Base32 省略填充）、`--hex`（输入/输出按十六进制字节）。不给文本参数时从 stdin 读取。非法输入以退出码 1 报错。

## 测试

```bash
python -m unittest discover -s tests -v
```

36 个测试，覆盖 RFC 4648 官方向量、与标准库 `base64` 交叉验证、Base58Check 已知地址向量、往返一致性与非法输入报错。

## 许可证

MIT，见 [LICENSE](LICENSE)。

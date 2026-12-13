"""write bundled cat.jpg verbatim to entry.png after validating JPEG magic, size and dims at most 1024x1024"""
import os
import struct


def _parse_jpeg_dims(data: bytes) -> tuple[int, int]:
    if len(data) < 2 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("bad JPEG magic (missing SOI)")
    if len(data) < 2 or data[-2] != 0xFF or data[-1] != 0xD9:
        raise ValueError("bad JPEG magic (missing EOI)")
    i = 2
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if marker in (0xC0, 0xC2):
            if i + 4 + 3 <= n:
                h = struct.unpack(">H", data[i + 5 : i + 7])[0]
                w = struct.unpack(">H", data[i + 7 : i + 9])[0]
                if w == 0 or h == 0:
                    raise ValueError("zero dimension in SOF")
                return w, h
            raise ValueError("truncated SOF segment")
        i += 2 + seg_len
    raise ValueError("no SOF0/SOF2 marker found")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "cat.jpg")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) > 1048576:
        raise ValueError("image exceeds 1 MiB")
    w, h = _parse_jpeg_dims(data)
    if w > 1024 or h > 1024:
        raise ValueError("image exceeds 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as f:
        f.write(data)
    if out_dir != "/output":
        try:
            os.makedirs("/output", exist_ok=True)
            with open("/output/entry.png", "wb") as f2:
                f2.write(data)
        except OSError:
            pass
    print(f"{dest}: {len(data)} bytes ({len(data)/1024:.1f} KiB), {w}x{h}")
    print(len(data))
    print(f"{w}x{h}")


if __name__ == "__main__":
    main()

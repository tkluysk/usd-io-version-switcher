"""Build USD IO Switcher.ico from the macOS app's AppIcon.icns (no dependencies).

The .icns already holds PNG-compressed images; an .ico can embed PNGs as-is, so
this just re-wraps the 32/64/128/256 px ones. Run after changing AppIcon.icns.
"""
import struct
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "USD IO Switcher.app/Contents/Resources/AppIcon.icns"
DST = HERE / "USD IO Switcher.ico"
SIZES = {b"ic11": 32, b"ic12": 64, b"ic07": 128, b"ic08": 256}

data = SRC.read_bytes()
found, pos = {}, 8
while pos < len(data):
    tag, n = data[pos:pos + 4], struct.unpack(">I", data[pos + 4:pos + 8])[0]
    if tag in SIZES:
        found[SIZES[tag]] = data[pos + 8:pos + n]
    pos += n

sizes = sorted(found)
out = struct.pack("<HHH", 0, 1, len(sizes))
offset = 6 + 16 * len(sizes)
for s in sizes:
    png = found[s]
    out += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(png), offset)
    offset += len(png)
out += b"".join(found[s] for s in sizes)
DST.write_bytes(out)
print(f"wrote {DST.name}: sizes {sizes}")

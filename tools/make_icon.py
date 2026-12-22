#!/usr/bin/env python3
"""Build icon.png (24x24, the launcher and store icon) from the marine's
grinning status-bar face (STFEVL0) in doom1.wad, cropped to a square.

Usage: python3 tools/make_icon.py [doom1.wad] [icon.png]
Needs Pillow.
"""
import struct
import sys

from PIL import Image

FACE = "STFEVL0"
TOP = 3  # rows of hair trimmed off the 24x30 face to make it square
NAVY = (12, 16, 48)  # launcher icon background, for any transparent pixel


def lumps(wad):
    count, table = struct.unpack_from("<4xii", wad)
    out = {}
    for i in range(count):
        pos, size, name = struct.unpack_from("<ii8s", wad, table + 16 * i)
        out.setdefault(name.rstrip(b"\0").decode(), wad[pos:pos + size])
    return out


def patch(data, palette):
    w, h = struct.unpack_from("<HH", data)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for x in range(w):
        col = struct.unpack_from("<I", data, 8 + 4 * x)[0]
        while data[col] != 0xFF:
            top, length = data[col], data[col + 1]
            for j in range(length):
                c = data[col + 3 + j]
                im.putpixel((x, top + j), tuple(palette[3 * c:3 * c + 3]) + (255,))
            col += length + 4
    return im


def main():
    wad_path = sys.argv[1] if len(sys.argv) > 1 else "doom1.wad"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "icon.png"
    lump = lumps(open(wad_path, "rb").read())
    face = patch(lump[FACE], lump["PLAYPAL"][:768])
    icon = Image.new("RGB", (24, 24), NAVY)
    crop = face.crop((0, TOP, 24, TOP + 24))
    icon.paste(crop, (0, 0), crop)
    icon.save(out_path)


if __name__ == "__main__":
    main()

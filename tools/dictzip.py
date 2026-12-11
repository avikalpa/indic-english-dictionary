#!/usr/bin/env python3
"""Compress a StarDict .dict into a .dict.dz: gzip that can be read from the middle.

An ordinary gzip file has to be unpacked from its start to reach an entry. The dictzip layout deflates the text in
independent chunks and lists their sizes in the gzip header, so a reader opens only the chunk an entry sits in.
KOReader and GoldenDict both read it. No dependency beyond Python: the `dictzip` program is rarely installed.

  python3 tools/dictzip.py build/indic-english.dict        # writes build/indic-english.dict.dz, keeps the source
"""
import pathlib
import struct
import sys
import zlib

CHUNK = 58315  # the size the original dictzip uses: a chunk stays under 64 KiB even when it does not compress


def dictzip(data):
    deflate = zlib.compressobj(9, zlib.DEFLATED, -15)
    chunks = []
    for at in range(0, len(data), CHUNK):
        chunks.append(deflate.compress(data[at:at + CHUNK]) + deflate.flush(zlib.Z_FULL_FLUSH))
    if 10 + 2 * len(chunks) > 0xFFFF:
        raise ValueError("too large for dictzip: the chunk table does not fit the gzip header")
    table = struct.pack("<HHH", 1, CHUNK, len(chunks)) + b"".join(struct.pack("<H", len(c)) for c in chunks)
    extra = b"RA" + struct.pack("<H", len(table)) + table
    head = b"\x1f\x8b\x08\x04" + struct.pack("<IBB", 0, 2, 3) + struct.pack("<H", len(extra)) + extra
    tail = deflate.flush(zlib.Z_FINISH) + struct.pack("<II", zlib.crc32(data), len(data) & 0xFFFFFFFF)
    return head + b"".join(chunks) + tail


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1])
    out = src.with_name(src.name + ".dz")
    out.write_bytes(dictzip(src.read_bytes()))
    print(f"{out} ({out.stat().st_size * 100 // max(1, src.stat().st_size)}% of the original)")

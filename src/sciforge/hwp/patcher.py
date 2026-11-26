"""
HWP v5.0 Binary & HWPX (XML) Document Automation Engine.
Allows deterministic layout-preserving paragraph injection into official Korean
university, government, and corporate .hwp / .hwpx forms without Hancom Office GUI.
"""
from __future__ import annotations
import os
import shutil
import struct
import zipfile
import zlib
from typing import Dict, List, Optional, Tuple
import olefile


def parse_hwp5_records(data: bytes) -> List[Dict]:
    recs = []
    pos = 0
    while pos < len(data):
        header = struct.unpack("<I", data[pos : pos + 4])[0]
        tag_id = header & 0x3FF
        level = (header >> 10) & 0x3FF
        size = (header >> 20) & 0xFFF
        hdr_len = 4
        if size == 0xFFF:
            size = struct.unpack("<I", data[pos + 4 : pos + 8])[0]
            hdr_len = 8
        payload = data[pos + hdr_len : pos + hdr_len + size]
        recs.append({"tag": tag_id, "level": level, "payload": bytearray(payload)})
        pos += hdr_len + size
    return recs


def serialize_hwp5_records(recs: List[Dict], strip_line_seg: bool = True) -> bytes:
    out = bytearray()
    for r in recs:
        if strip_line_seg and r["tag"] == 69:  # HWPTAG_PARA_LINE_SEG
            continue
        size = len(r["payload"])
        if size < 0xFFF:
            header = (r["tag"] & 0x3FF) | ((r["level"] & 0x3FF) << 10) | ((size & 0xFFF) << 20)
            out.extend(struct.pack("<I", header))
        else:
            header = (r["tag"] & 0x3FF) | ((r["level"] & 0x3FF) << 10) | (0xFFF << 20)
            out.extend(struct.pack("<II", header, size))
        out.extend(r["payload"])
    return bytes(out)


def inspect_hwp5_paragraphs(hwp_path: str) -> List[Tuple[int, int, Optional[int], str]]:
    """Return list of (record_idx, level, char_shape_id, text) for all paragraphs in Section0."""
    ole = olefile.OleFileIO(hwp_path)
    raw = zlib.decompress(ole.openstream("BodyText/Section0").read(), -15)
    ole.close()
    recs = parse_hwp5_records(raw)
    out = []
    for idx, r in enumerate(recs):
        if r["tag"] == 66:
            txt = ""
            if idx + 1 < len(recs) and recs[idx + 1]["tag"] == 67:
                txt = recs[idx + 1]["payload"].decode("utf-16le", errors="replace").rstrip("\r")
            cs = None
            for k in range(1, 4):
                if idx + k < len(recs) and recs[idx + k]["tag"] == 68 and len(recs[idx + k]["payload"]) >= 8:
                    cs = struct.unpack("<II", recs[idx + k]["payload"][:8])[1]
                    break
            out.append((idx, r["level"], cs, txt))
    return out


def patch_hwp5_by_replacements(
    src_path: str,
    dst_path: str,
    text_replacements: Dict[str, str],
    char_shape_override: Optional[int] = None,
) -> int:
    """
    Replace substrings inside HWP v5.0 BodyText/Section0 paragraphs while preserving
    control characters and stream capacity constraints. Returns count of modified paragraphs.
    """
    ole_r = olefile.OleFileIO(src_path)
    raw = zlib.decompress(ole_r.openstream("BodyText/Section0").read(), -15)
    ole_r.close()
    recs = parse_hwp5_records(raw)
    modified = 0

    for idx, r in enumerate(recs):
        if r["tag"] == 66 and idx + 1 < len(recs) and recs[idx + 1]["tag"] == 67:
            orig_str = recs[idx + 1]["payload"].decode("utf-16le", errors="replace")
            new_str = orig_str
            for old_sub, new_sub in text_replacements.items():
                if old_sub in new_str:
                    new_str = new_str.replace(old_sub, new_sub)
            if new_str != orig_str:
                hdr_payload = r["payload"]
                orig_nchars = struct.unpack("<I", hdr_payload[:4])[0]
                last_flag = orig_nchars & 0x80000000
                struct.pack_into("<I", hdr_payload, 0, last_flag | (len(new_str) & 0x7FFFFFFF))
                recs[idx + 1]["payload"] = bytearray(new_str.encode("utf-16le"))
                if char_shape_override is not None and idx + 2 < len(recs) and recs[idx + 2]["tag"] == 68:
                    recs[idx + 2]["payload"] = bytearray(struct.pack("<II", 0, char_shape_override))
                    struct.pack_into("<H", hdr_payload, 12, 1)
                modified += 1

    sec_bytes = serialize_hwp5_records(recs, strip_line_seg=True)
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    shutil.copy2(src_path, dst_path)
    ole_w = olefile.OleFileIO(dst_path, write_mode=True)
    orig_cap = ole_w.get_size("BodyText/Section0")
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    comp_bytes = comp.compress(sec_bytes) + comp.flush()
    if len(comp_bytes) > orig_cap:
        ole_w.close()
        raise ValueError(f"Compressed stream ({len(comp_bytes)} B) exceeds HWP sector capacity ({orig_cap} B).")
    ole_w.write_stream("BodyText/Section0", comp_bytes + b"\x00" * (orig_cap - len(comp_bytes)))
    ole_w.close()
    return modified


def patch_hwpx_template(src_hwpx: str, dst_hwpx: str, replacements: Dict[str, str]) -> int:
    """Replace placeholders inside HWPX (OWPML ZIP+XML format) section XML files."""
    count = 0
    os.makedirs(os.path.dirname(os.path.abspath(dst_hwpx)), exist_ok=True)
    with zipfile.ZipFile(src_hwpx, "r") as zin, zipfile.ZipFile(dst_hwpx, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            raw = zin.read(item.filename)
            if item.filename.startswith("Contents/section") and item.filename.endswith(".xml"):
                txt = raw.decode("utf-8")
                for k, v in replacements.items():
                    if k in txt:
                        txt = txt.replace(k, v)
                        count += 1
                raw = txt.encode("utf-8")
            zout.writestr(item, raw)
    return count

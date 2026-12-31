"""
Shared pure-Python helper to composite any square image into Pip's
tilted cream Polaroid frame (152x180 transparent RGBA PNG, +6° tilt).
"""

import math
import os
import struct
import subprocess
import zlib

POLAROID_W = 152
POLAROID_H = 180
PHOTO_INNER = 104
# High-resolution master photo stored as photos/photo_i.png (300x300).
# The small tilted Polaroid thumbnail (photos/thumb_i.png) is sampled from it,
# and the tap-to-enlarge viewer displays it at full 300x300 resolution.
PHOTO_MASTER_SIZE = 300
TILT_DEG = 6.0

# Card geometry in unrotated local space (bigger photo window + classic wide chin)
CARD_W = 120.0
CARD_H = 143.0
CARD_MARGIN = 8.0
OUTER_BORDER = 3.0
PHOTO_BORDER = 2.0
SHADOW_DX = 6.0
SHADOW_DY = 7.0


def hex_c(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def lerp_c(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
        int(round(c1[3] + (c2[3] - c1[3]) * t)),
    )


def blend_px(dst, src):
    sa = src[3]
    if sa == 0:
        return dst
    if sa == 255 or dst[3] == 0:
        return src
    s = sa / 255.0
    d = dst[3] / 255.0
    oa = s + d * (1.0 - s)
    return (
        int(round((src[0] * s + dst[0] * d * (1.0 - s)) / oa)),
        int(round((src[1] * s + dst[1] * d * (1.0 - s)) / oa)),
        int(round((src[2] * s + dst[2] * d * (1.0 - s)) / oa)),
        int(round(oa * 255)),
    )


def save_png(buf, w, h, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        start = y * stride
        raw.extend(buf[start:start + stride])

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", idat))
        f.write(chunk(b"IEND", b""))


def load_bmp(path):
    with open(path, "rb") as f:
        data = f.read()
    off = struct.unpack_from("<I", data, 10)[0]
    w, h = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    top_down = h < 0
    ah = abs(h)
    stride = ((w * bpp + 31) // 32) * 4
    bypp = bpp // 8
    buf = bytearray(w * ah * 4)
    for y in range(ah):
        src_y = y if top_down else (ah - 1 - y)
        row_off = off + src_y * stride
        for x in range(w):
            i = row_off + x * bypp
            b, g, r = data[i], data[i + 1], data[i + 2]
            a = data[i + 3] if bypp == 4 else 255
            oi = (y * w + x) * 4
            buf[oi] = r
            buf[oi + 1] = g
            buf[oi + 2] = b
            buf[oi + 3] = a
    return buf, w, ah


def sample_bilinear(buf, w, h, fx, fy):
    if fx < -0.5 or fy < -0.5 or fx > w - 0.5 or fy > h - 0.5:
        return (0, 0, 0, 0)
    x0 = max(0, min(w - 1, int(math.floor(fx))))
    y0 = max(0, min(h - 1, int(math.floor(fy))))
    x1 = min(w - 1, x0 + 1)
    y1 = min(h - 1, y0 + 1)
    wx = max(0.0, min(1.0, fx - x0))
    wy = max(0.0, min(1.0, fy - y0))

    def get(x, y):
        i = (y * w + x) * 4
        return (buf[i], buf[i + 1], buf[i + 2], buf[i + 3])

    top = lerp_c(get(x0, y0), get(x1, y0), wx)
    bot = lerp_c(get(x0, y1), get(x1, y1), wx)
    return lerp_c(top, bot, wy)


def make_tilted_polaroid(photo_buf, pw, ph, angle_deg=TILT_DEG):
    """
    Composite any RGBA photo buffer into a bigger, gently tilted (+6°)
    cream Polaroid card (152x180 transparent PNG) with soft drop shadow.
    """
    cw, ch = POLAROID_W, POLAROID_H
    out = bytearray(cw * ch * 4)

    # Unrotated Polaroid card geometry in local card space
    card_w, card_h = CARD_W, CARD_H
    card_cx, card_cy = card_w / 2.0, card_h / 2.0
    # Inner photo opening inside the Polaroid card (thicker chin at bottom!)
    p_x0, p_y0 = CARD_MARGIN, CARD_MARGIN
    p_x1, p_y1 = p_x0 + PHOTO_INNER, p_y0 + PHOTO_INNER

    # Center of card on output canvas (slightly shifted left/up to leave room for shadow)
    out_cx, out_cy = cw / 2.0 - SHADOW_DX / 2.0, ch / 2.0 - SHADOW_DY / 2.0
    rad = math.radians(angle_deg)
    cos_a = math.cos(-rad)
    sin_a = math.sin(-rad)

    cream = hex_c("#FAF8F0")
    border = hex_c("#233349")
    shadow_col = (18, 30, 44, 95)
    tape_col = (248, 240, 200, 175)

    # 1. Soft tilted drop shadow shifted (+6, +7)
    for y in range(ch):
        for x in range(cw):
            dx = (x - SHADOW_DX) - out_cx
            dy = (y - SHADOW_DY) - out_cy
            lx = dx * cos_a - dy * sin_a + card_cx
            ly = dx * sin_a + dy * cos_a + card_cy
            if 0 <= lx <= card_w and 0 <= ly <= card_h:
                i = (y * cw + x) * 4
                out[i:i + 4] = bytes(shadow_col)

    # 2. Tilted Polaroid card + border + rotated photo pixels + cozy tape strip
    for y in range(ch):
        for x in range(cw):
            dx = x - out_cx
            dy = y - out_cy
            lx = dx * cos_a - dy * sin_a + card_cx
            ly = dx * sin_a + dy * cos_a + card_cy

            col = None
            if 0 <= lx <= card_w and 0 <= ly <= card_h:
                # Outer crisp border
                if lx < OUTER_BORDER or lx > card_w - OUTER_BORDER or ly < OUTER_BORDER or ly > card_h - OUTER_BORDER:
                    col = border
                # Inner photo aperture border
                elif (p_x0 - PHOTO_BORDER <= lx <= p_x1 + PHOTO_BORDER and p_y0 - PHOTO_BORDER <= ly <= p_y1 + PHOTO_BORDER) and not (
                    p_x0 <= lx <= p_x1 and p_y0 <= ly <= p_y1
                ):
                    col = border
                # Inside photo window -> sample source image bilinearly
                elif p_x0 <= lx <= p_x1 and p_y0 <= ly <= p_y1:
                    u = (lx - p_x0) / PHOTO_INNER
                    v = (ly - p_y0) / PHOTO_INNER
                    col = sample_bilinear(photo_buf, pw, ph, u * (pw - 1), v * (ph - 1))
                else:
                    col = cream

            # Cozy washi tape piece stuck across the top-center of the tilted card
            i = (y * cw + x) * 4
            if card_cx - 16 <= lx <= card_cx + 16 and -5 <= ly <= 5:
                base = col if col is not None else (out[i], out[i + 1], out[i + 2], out[i + 3])
                out[i:i + 4] = bytes(blend_px(base, tape_col))
                continue

            if col is None:
                continue
            dst = (out[i], out[i + 1], out[i + 2], out[i + 3])
            out[i:i + 4] = bytes(blend_px(dst, col))

    return out, cw, ch


def load_image_square_via_sips(src_path, size=PHOTO_MASTER_SIZE):
    """Convert ANY macOS-supported image (JPG/PNG/HEIC/WebP) to centered square RGBA."""
    tmp_bmp = "/tmp/pip_user_photo_tmp.bmp"
    try:
        # Read dimensions with sips
        info = subprocess.check_output(
            ["sips", "-g", "pixelWidth", "-g", "pixelHeight", src_path],
            text=True,
        )
        w = h = None
        for line in info.splitlines():
            if "pixelWidth:" in line:
                w = int(line.split(":")[1].strip())
            elif "pixelHeight:" in line:
                h = int(line.split(":")[1].strip())
        if not w or not h:
            raise ValueError(f"Could not read dimensions of {src_path}")
        side = min(w, h)
        off_y = (h - side) // 2
        off_x = (w - side) // 2
        subprocess.run(
            [
                "sips", "-s", "format", "bmp",
                "-c", str(side), str(side),
                "--cropOffset", str(off_y), str(off_x),
                src_path,
                "--out", tmp_bmp,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        buf, bw, bh = load_bmp(tmp_bmp)
        # Resize smoothly to requested square master size (300x300 by default)
        out = bytearray(size * size * 4)
        for y in range(size):
            fy = (y + 0.5) * bh / size - 0.5
            for x in range(size):
                fx = (x + 0.5) * bw / size - 0.5
                c = sample_bilinear(buf, bw, bh, fx, fy)
                i = (y * size + x) * 4
                out[i:i + 4] = bytes(c)
        return out, size, size
    finally:
        if os.path.exists(tmp_bmp):
            os.remove(tmp_bmp)

#!/usr/bin/env python3
"""
Pack 2 Watch Face Builders (#07 to #12) for Xiaomi Redmi Watch 6 (432 x 514 px, DeviceType="565", R=101 px)
Imported and invoked by compile_pack.py.
"""
import io
import math
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import resvg_py

W, H = 432, 514
SCREEN_RADIUS = 101

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
PACK2_DIR = os.path.join(ASSETS_DIR, "pack2")

FONT_TERM = os.path.join(ASSETS_DIR, "fonts", "terminator_real_nfi.ttf")
FONT_FUTURA = "/System/Library/Fonts/Futura.ttc"
FONT_DIN_ALT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
FONT_DIN_COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_COURIER_BOLD = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
FONT_MENLO = "/System/Library/Fonts/Menlo.ttc"
FONT_ARIAL_BI = "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf"

IMG_AMI = os.path.join(PACK2_DIR, "ami_logo.png")
IMG_CYB = os.path.join(PACK2_DIR, "cyberdyne_logo.png")
IMG_APERTURE_FULL = os.path.join(PACK2_DIR, "aperture_logo.png")
IMG_TERM = os.path.join(PACK2_DIR, "terminator_ref.jpg")

SPANISH_DAYS_2 = {0: "DO", 1: "LU", 2: "MA", 3: "MI", 4: "JU", 5: "VI", 6: "SA"}


def render_svg(svg_str):
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_str))).convert("RGBA")


def rounded_rect_ray(angle_deg, inset=0, r_outer=SCREEN_RADIUS):
    cx, cy = W / 2.0, H / 2.0
    hw = W / 2.0 - inset
    hh = H / 2.0 - inset
    r = max(1.0, r_outer - inset)
    rad = math.radians(angle_deg - 90.0)
    dx, dy = math.cos(rad), math.sin(rad)

    tx = (hw / abs(dx)) if abs(dx) > 1e-9 else 1e9
    ty = (hh / abs(dy)) if abs(dy) > 1e-9 else 1e9
    t_box = min(tx, ty)
    px, py = dx * t_box, dy * t_box

    icx, icy = hw - r, hh - r
    if abs(px) > icx and abs(py) > icy:
        sx = icx if dx >= 0 else -icx
        sy = icy if dy >= 0 else -icy
        b = -(dx * sx + dy * sy)
        c = sx * sx + sy * sy - r * r
        disc = max(0.0, b * b - c)
        t = -b + math.sqrt(disc)
        px, py = dx * t, dy * t
        nx, ny = (sx - px) / r, (sy - py) / r
    else:
        if abs(abs(px) - hw) < 1e-5:
            nx, ny = (-1.0 if px > 0 else 1.0), 0.0
        else:
            nx, ny = 0.0, (-1.0 if py > 0 else 1.0)
    return cx + px, cy + py, nx, ny


def rounded_rect_perimeter_samples(inset, r_outer=SCREEN_RADIUS):
    x0, y0 = float(inset), float(inset)
    x1, y1 = float(W - inset), float(H - inset)
    r = max(1.0, float(r_outer - inset))
    cx = W / 2.0

    pts = []
    def add_line(ax, ay, bx, by, n=40):
        for i in range(n):
            u = i / n
            pts.append((ax + (bx - ax) * u, ay + (by - ay) * u))

    def add_arc(acx, acy, a0_deg, a1_deg, n=64):
        for i in range(n):
            u = i / n
            ang = math.radians(a0_deg + (a1_deg - a0_deg) * u)
            pts.append((acx + r * math.cos(ang), acy + r * math.sin(ang)))

    add_line(cx, y0, x1 - r, y0, 30)
    add_arc(x1 - r, y0 + r, -90, 0)
    add_line(x1, y0 + r, x1, y1 - r, 50)
    add_arc(x1 - r, y1 - r, 0, 90)
    add_line(x1 - r, y1, x0 + r, y1, 50)
    add_arc(x0 + r, y1 - r, 90, 180)
    add_line(x0, y1 - r, x0, y0 + r, 50)
    add_arc(x0 + r, y0 + r, 180, 270)
    add_line(x0 + r, y0, cx, y0, 30)
    pts.append((cx, y0))

    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    return pts, cum, cum[-1]


def sample_at_s(pts, cum, total_len, s):
    s = s % total_len
    lo, hi = 0, len(cum) - 1
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    seg = cum[hi] - cum[lo]
    u = (s - cum[lo]) / seg if seg > 1e-9 else 0.0
    x = pts[lo][0] + (pts[hi][0] - pts[lo][0]) * u
    y = pts[lo][1] + (pts[hi][1] - pts[lo][1]) * u
    tx = pts[hi][0] - pts[lo][0]
    ty = pts[hi][1] - pts[lo][1]
    tl = math.hypot(tx, ty) or 1.0
    tx, ty = tx / tl, ty / tl
    nx, ny = -ty, tx
    return x, y, tx, ty, nx, ny


def render_rhomboid_perimeter_ring(inset, thickness, n_segments, lit_count, color_lit, color_dim, slant=7.0, gap=6.0, glow=True):
    pts, cum, total_len = rounded_rect_perimeter_samples(inset)
    seg_len = total_len / n_segments
    half_t = thickness / 2.0

    svg_parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for k in range(n_segments):
        s_start = k * seg_len + gap * 0.5
        s_end = (k + 1) * seg_len - gap * 0.5
        if s_end <= s_start:
            continue
        is_lit = (k < lit_count)
        col = color_lit if is_lit else color_dim
        n_sub = max(3, int((s_end - s_start) / 6.0))
        outer_edge, inner_edge = [], []
        for j in range(n_sub + 1):
            u = j / n_sub
            so = (s_start + slant * 0.5) + (s_end - s_start) * u
            si = (s_start - slant * 0.5) + (s_end - s_start) * u
            xo, yo, _, _, nxo, nyo = sample_at_s(pts, cum, total_len, so)
            xi, yi, _, _, nxi, nyi = sample_at_s(pts, cum, total_len, si)
            outer_edge.append((xo - nxo * half_t, yo - nyo * half_t))
            inner_edge.append((xi + nxi * half_t, yi + nyi * half_t))
        poly_pts = outer_edge + list(reversed(inner_edge))
        pstr = " ".join(f"{px:.1f},{py:.1f}" for px, py in poly_pts)
        if glow and is_lit:
            svg_parts.append(f'<polygon points="{pstr}" fill="{col}" stroke="{col}" stroke-width="3.5" opacity="0.22" stroke-linejoin="round"/>')
        svg_parts.append(f'<polygon points="{pstr}" fill="{col}"/>')
    svg_parts.append("</svg>")
    return render_svg("".join(svg_parts))


def load_ami_logo(target_w=204, aod=False):
    im = Image.open(IMG_AMI).convert("RGBA")
    arr = np.array(im)
    lum = arr[:, :, :3].max(axis=2)
    ys, xs = np.where(lum > 24)
    crop = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    max_c = crop[:, :, :3].max(axis=2).astype(np.float32)
    crop[:, :, 3] = np.clip((max_c - 10.0) / 35.0 * 255.0, 0, 255).astype(np.uint8)
    if aod:
        crop[:, :, :3] = (crop[:, :, :3].astype(np.float32) * 0.72).astype(np.uint8)
    out = Image.fromarray(crop, "RGBA")
    th = int(round(out.height * target_w / out.width))
    return out.resize((target_w, th), Image.Resampling.LANCZOS)


def load_cyberdyne_landscape(target_w=308):
    im = Image.open(IMG_CYB).convert("RGBA")
    arr = np.array(im)
    red_m = (arr[:, :, 0] > 100) & (arr[:, :, 1] < 90)
    ry, rx = np.where(red_m)
    tri_arr = arr[ry.min():ry.max() + 1, rx.min():rx.max() + 1].copy()
    tri_arr[:, :, 3] = np.clip((tri_arr[:, :, 0].astype(np.float32) - 18.0) / 36.0 * 255.0, 0, 255).astype(np.uint8)
    tri_im = Image.fromarray(tri_arr, "RGBA")

    def extract_text_band(y0, y1):
        band = arr[y0:y1 + 1, :, :].copy()
        w_m = (band[:, :, 0] > 90) & (band[:, :, 1] > 90) & (band[:, :, 2] > 90)
        by, bx = np.where(w_m)
        sub = band[by.min():by.max() + 1, bx.min():bx.max() + 1].copy()
        lum = sub[:, :, :3].mean(axis=2)
        sub[:, :, 0] = 255
        sub[:, :, 1] = 255
        sub[:, :, 2] = 255
        sub[:, :, 3] = np.clip((lum - 18.0) / 140.0 * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(sub, "RGBA")

    cyb_im = extract_text_band(278, 320)
    sys_im = extract_text_band(322, 366)

    tri_h = 54
    tri_w = int(round(tri_im.width * tri_h / tri_im.height))
    tri_r = tri_im.resize((tri_w, tri_h), Image.Resampling.LANCZOS)
    cyb_h = 22
    cyb_w = int(round(cyb_im.width * cyb_h / cyb_im.height))
    cyb_r = cyb_im.resize((cyb_w, cyb_h), Image.Resampling.LANCZOS)
    sys_h = 21
    sys_w = int(round(sys_im.width * sys_h / sys_im.height))
    sys_r = sys_im.resize((sys_w, sys_h), Image.Resampling.LANCZOS)

    gap = 14
    total_w = tri_w + gap + max(cyb_w, sys_w)
    total_h = tri_h + 4
    canvas = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    canvas.alpha_composite(tri_r, (0, 2))
    canvas.alpha_composite(cyb_r, (tri_w + gap, 4))
    canvas.alpha_composite(sys_r, (tri_w + gap, 32))
    if total_w > target_w:
        nh = int(round(total_h * target_w / total_w))
        canvas = canvas.resize((target_w, nh), Image.Resampling.LANCZOS)
    return canvas


def load_terminator_portrait(target_h=232, right_half_only=False, aod=False):
    im = Image.open(IMG_TERM).convert("RGB")
    arr = np.array(im).astype(np.float32)
    bright = arr.max(axis=2) > 25
    ys, xs = np.where(bright)
    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()
    y_cut = min(y_max, y_min + int((y_max - y_min) * 0.90))
    sub = arr[y_min:y_cut + 1, x_min:x_max + 1].copy()

    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    is_red = (r > 70) & (r - np.maximum(g, b) > 35)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    out = np.zeros((sub.shape[0], sub.shape[1], 4), dtype=np.uint8)
    w_alpha = np.clip((lum - 24.0) / 145.0 * 255.0, 0, 255)
    out[:, :, 0] = np.where(is_red, np.clip(r * 1.15, 0, 255), 255).astype(np.uint8)
    out[:, :, 1] = np.where(is_red, np.clip(g * 0.55, 0, 255), 255).astype(np.uint8)
    out[:, :, 2] = np.where(is_red, np.clip(b * 0.55, 0, 255), 255).astype(np.uint8)
    out[:, :, 3] = np.where(is_red, np.clip((r - 20.0) / 100.0 * 255.0, 0, 255), w_alpha).astype(np.uint8)

    if right_half_only:
        mid_x = int(sub.shape[1] * 0.46)
        out[:, :mid_x, 3] = 0

    if aod:
        out[:, :, 0] = np.where(is_red, np.clip(out[:, :, 0] * 0.90, 0, 255), (out[:, :, 0] * 0.48)).astype(np.uint8)
        out[:, :, 1] = np.where(is_red, (out[:, :, 1] * 0.65), (out[:, :, 1] * 0.48)).astype(np.uint8)
        out[:, :, 2] = np.where(is_red, (out[:, :, 2] * 0.65), (out[:, :, 2] * 0.48)).astype(np.uint8)

    pil = Image.fromarray(out, "RGBA")
    tw = int(round(pil.width * target_h / pil.height))
    pil = pil.resize((tw, target_h), Image.Resampling.LANCZOS)

    p_arr = np.array(pil)
    red_px = (p_arr[:, :, 0] > 140) & (p_arr[:, :, 1] < 80) & (p_arr[:, :, 3] > 100)
    ry, rx = np.where(red_px)
    if len(rx) > 0:
        ecx, ecy = float(rx.mean()), float(ry.mean())
        glow_op = 0.72 if not aod else 0.58
        glow_r = 22 if not aod else 18
        glow_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{target_h}" viewBox="0 0 {tw} {target_h}">
          <defs>
            <radialGradient id="eg" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#FF5544" stop-opacity="{glow_op}"/>
              <stop offset="45%" stop-color="#E60000" stop-opacity="{glow_op * 0.55}"/>
              <stop offset="100%" stop-color="#FF0000" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle cx="{ecx:.1f}" cy="{ecy:.1f}" r="{glow_r}" fill="url(#eg)"/>
        </svg>'''
        base = Image.new("RGBA", (tw, target_h), (0, 0, 0, 0))
        base.alpha_composite(pil, (0, 0))
        base.alpha_composite(render_svg(glow_svg), (0, 0))
        return base
    return pil


def load_aperture_logo_hd(target_w=308, blue_shutter=True, aod=False):
    im = Image.open(IMG_APERTURE_FULL).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    solid = alpha > 16

    out = np.zeros_like(arr)
    out[:, :, 3] = alpha

    if aod or not blue_shutter:
        val = 148 if aod else 255
        out[:, :, 0] = val
        out[:, :, 1] = val
        out[:, :, 2] = int(val * 1.03) if aod else 255
    else:
        visited = np.zeros((h, w), dtype=bool)
        is_shutter = np.zeros((h, w), dtype=bool)
        for y0 in range(h):
            for x0 in range(min(265, w)):
                if solid[y0, x0] and not visited[y0, x0]:
                    q = deque([(y0, x0)])
                    visited[y0, x0] = True
                    comp = []
                    max_x = x0
                    while q:
                        cy, cx = q.popleft()
                        comp.append((cy, cx))
                        if cx > max_x:
                            max_x = cx
                        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and solid[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
                    if max_x < 262:
                        for cy, cx in comp:
                            is_shutter[cy, cx] = True

        out[:, :, 0] = np.where(is_shutter, 0, 255).astype(np.uint8)
        out[:, :, 1] = np.where(is_shutter, 168, 255).astype(np.uint8)
        out[:, :, 2] = np.where(is_shutter, 255, 255).astype(np.uint8)

    pil = Image.fromarray(out, "RGBA")
    th = int(round(pil.height * target_w / pil.width))
    return pil.resize((target_w, th), Image.Resampling.LANCZOS)


def render_hal_lens_frame(intensity_level, aod=False):
    """
    Render a 260x260 HAL 9000 lens frame.
    intensity_level in [0.0 (midnight) .. 1.0 (noon)] modulates red glow day/night!
    """
    R = 104
    t = max(0.0, min(1.0, float(intensity_level)))
    if aod:
        # Attenuated crimson glow: very dim at night (t=0), gently brighter in daytime (t=1)
        bezel_hi = "#3D444C" if t < 0.5 else "#56606C"
        bezel_mid = "#1E2228" if t < 0.5 else "#2C323A"
        bezel_lo = "#0C0E12"
        glow_outer = f"#{int(62 + 44 * t):02X}0302"
        glow_mid = f"#{int(128 + 82 * t):02X}0906"
        core_c = "#FF9E60" if t < 0.5 else "#FFC480"
        core_r = f"{5.5 + 3.5 * t:.1f}"
        halo_op = f"{0.36 + 0.30 * t:.2f}"
        refl_op = f"{0.26 + 0.18 * t:.2f}"
        bloom_op1 = f"{0.06 + 0.08 * t:.2f}"
        bloom_op2 = f"{0.02 + 0.03 * t:.2f}"
        dot_r = f"{2.6 + 1.0 * t:.1f}"
    else:
        # Awake blazing bright red-orange-yellow glow (modulated slightly day vs night)
        bezel_hi = "#E4E8EE" if t < 0.5 else "#F5F8FA"
        bezel_mid = "#707882" if t < 0.5 else "#848D98"
        bezel_lo = "#1A1E24"
        glow_outer = f"#{int(138 + 38 * t):02X}0600"
        glow_mid = f"#{int(232 + 23 * t):02X}{int(18 + 14 * t):02X}00"
        core_c = "#FFE888" if t < 0.5 else "#FFF8B0"
        core_r = f"{13.0 + 4.0 * t:.1f}"
        halo_op = f"{0.88 + 0.10 * t:.2f}"
        refl_op = f"{0.68 + 0.14 * t:.2f}"
        bloom_op1 = f"{0.36 + 0.16 * t:.2f}"
        bloom_op2 = f"{0.14 + 0.08 * t:.2f}"
        dot_r = f"{4.8 + 1.2 * t:.1f}"

    hal_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="224" height="224" viewBox="18 18 224 224">
      <rect x="18" y="18" width="224" height="224" fill="#000000"/>
      <defs>
        <linearGradient id="rim" x1="0.15" y1="0.05" x2="0.85" y2="0.95">
          <stop offset="0%" stop-color="{bezel_hi}"/>
          <stop offset="32%" stop-color="{bezel_mid}"/>
          <stop offset="52%" stop-color="{bezel_lo}"/>
          <stop offset="78%" stop-color="{bezel_mid}"/>
          <stop offset="100%" stop-color="{bezel_hi}"/>
        </linearGradient>
        <radialGradient id="glass" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="{core_c}"/>
          <stop offset="12%" stop-color="#FF5500"/>
          <stop offset="32%" stop-color="{glow_mid}"/>
          <stop offset="62%" stop-color="{glow_outer}"/>
          <stop offset="86%" stop-color="#1E0101"/>
          <stop offset="100%" stop-color="#050000"/>
        </radialGradient>
        <radialGradient id="outerBloom" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#FF2200" stop-opacity="{bloom_op1}"/>
          <stop offset="55%" stop-color="#AA0000" stop-opacity="{bloom_op2}"/>
          <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="hotCore" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="40%" stop-color="#FFE666"/>
          <stop offset="80%" stop-color="#FF3B00" stop-opacity="0.8"/>
          <stop offset="100%" stop-color="#FF0000" stop-opacity="0"/>
        </radialGradient>
        <clipPath id="lensClip">
          <circle cx="130" cy="130" r="{R - 11}"/>
        </clipPath>
      </defs>
      <circle cx="130" cy="130" r="128" fill="url(#outerBloom)"/>
      <circle cx="130" cy="130" r="{R}" fill="url(#rim)"/>
      <circle cx="130" cy="130" r="{R - 8}" fill="#080A0C"/>
      <circle cx="130" cy="130" r="{R - 10}" fill="none" stroke="#363C44" stroke-width="1.5"/>
      <g clip-path="url(#lensClip)">
        <circle cx="130" cy="130" r="{R - 11}" fill="#060000"/>
        <circle cx="130" cy="130" r="{R - 11}" fill="url(#glass)" opacity="{halo_op}"/>
        <path d="M 74 79 A 66 66 0 0 1 100 66" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" opacity="{refl_op}"/>
        <path d="M 114 63 A 66 66 0 0 1 146 63" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" opacity="{refl_op}"/>
        <path d="M 160 66 A 66 66 0 0 1 186 79" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" opacity="{refl_op}"/>
        <path d="M 96 96 A 42 42 0 0 1 112 88" fill="none" stroke="#FFB8B0" stroke-width="4.2" stroke-linecap="round" opacity="{0.36 if not aod else 0.20}"/>
        <path d="M 121 86 A 42 42 0 0 1 139 86" fill="none" stroke="#FFB8B0" stroke-width="4.2" stroke-linecap="round" opacity="{0.36 if not aod else 0.20}"/>
        <path d="M 148 88 A 42 42 0 0 1 164 96" fill="none" stroke="#FFB8B0" stroke-width="4.2" stroke-linecap="round" opacity="{0.36 if not aod else 0.20}"/>
        <path d="M 78 60 A 84 84 0 0 1 182 60" fill="none" stroke="#FFFFFF" stroke-width="1.6" opacity="{0.30 if not aod else 0.16}"/>
        <circle cx="130" cy="130" r="{core_r}" fill="url(#hotCore)"/>
        <circle cx="130" cy="130" r="{dot_r}" fill="#FFFBE0"/>
      </g>
    </svg>'''
    return render_svg(hal_svg).convert("RGB")


# ==============================================================================
# WATCHFACE #07: AUDI TT TACHOMETER (White second hand + Homogeneous alignment!)
# ==============================================================================
def build_watch_07(helpers):
    print("\n=== [7/12] Building 07_audi_tt_tachometer.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("07_audi_tt")
    cx, cy = W // 2, H // 2

    def make_hand_img(w, h, piv_x, piv_y, length, tail, w_base, w_tip, col, highlight, glow_en=True):
        # Vertical hand pointing UP (12 o'clock) with pivot at (piv_x, piv_y)
        tip_y = piv_y - length
        tail_y = piv_y + tail
        pts = [
            (piv_x - w_base, tail_y),
            (piv_x - w_tip, tip_y),
            (piv_x + w_tip, tip_y),
            (piv_x + w_base, tail_y),
        ]
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        gl = f'<polygon points="{pstr}" fill="{col}" stroke="{col}" stroke-width="6" opacity="0.28"/>' if glow_en else ""
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
          {gl}
          <polygon points="{pstr}" fill="{col}"/>
          <line x1="{piv_x:.1f}" y1="{piv_y:.1f}" x2="{piv_x:.1f}" y2="{tip_y + 2:.1f}" stroke="{highlight}" stroke-width="1.3" opacity="0.65"/>
        </svg>'''
        return render_svg(svg)

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        white = "#FFFFFF" if not aod else "#B8BEC6"
        muted = "#6E7580" if not aod else "#42474E"
        red_needle = "#FF1E1E" if not aod else "#D81B1B"
        redline = "#FF2A14" if not aod else "#A81C0E"

        if not aod:
            draw.rounded_rectangle([3, 3, W - 4, H - 4], radius=SCREEN_RADIUS - 3, outline="#2A2E35", width=2)

        # 60 ticks perpendicular to the exact R=92 rounded-rectangle border for uniform visual length!
        # Use stroke-linecap="butt" on outer edge so redline arc (90°..150°) welds seamlessly pixel-to-pixel!
        svg_ticks = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
        for m in range(60):
            ang = m * 6.0
            ox, oy, nx, ny = rounded_rect_ray(ang, inset=9)
            is_major = (m % 5 == 0)
            is_red = (15 <= m <= 25)
            tick_len = 20 if is_major else 10
            tick_w = 4.6 if is_major else 2.2
            col = redline if is_red else (white if is_major else muted)
            ix, iy = ox + nx * tick_len, oy + ny * tick_len
            cap = "butt" if is_red else "round"
            svg_ticks.append(f'<line x1="{ox:.2f}" y1="{oy:.2f}" x2="{ix:.2f}" y2="{iy:.2f}" stroke="{col}" stroke-width="{tick_w}" stroke-linecap="{cap}"/>')

        # Dense 0.5° sampled redline arc connecting EXACTLY from 3 o'clock (90.0°) to 5 o'clock (150.0°) at inset=9!
        red_arc_pts = [rounded_rect_ray(90.0 + step * 0.5, inset=9)[:2] for step in range(121)]
        d_red = f"M {red_arc_pts[0][0]:.2f} {red_arc_pts[0][1]:.2f} " + " ".join(f"L {p[0]:.2f} {p[1]:.2f}" for p in red_arc_pts[1:])
        if not aod:
            svg_ticks.append(f'<path d="{d_red}" fill="none" stroke="#FF2A14" stroke-width="7.5" opacity="0.26" stroke-linecap="butt"/>')
        svg_ticks.append(f'<path d="{d_red}" fill="none" stroke="{redline}" stroke-width="3.6" stroke-linecap="butt"/>')
        svg_ticks.append('</svg>')
        img.alpha_composite(render_svg("".join(svg_ticks)))

        # HOMOGENEOUS, MIRROR-SYMMETRIC NUMERAL GRID directly hugging EVERY tick (especially 1, 5, 7, 11)!
        f_num = ImageFont.truetype(FONT_ARIAL_BI, 30)
        num_coords = {
            12: (216, 55),
            1:  (338, 60),
            11: (94,  60),
            2:  (374, 138),
            10: (60,  138),
            3:  (374, 257),
            9:  (58,  257),
            4:  (374, 376),
            8:  (58,  376),
            5:  (338, 454),
            7:  (94,  454),
            6:  (216, 459),
        }
        for h_idx, (nx, ny) in num_coords.items():
            col = redline if h_idx in (3, 4, 5) else white
            draw_centered_text(draw, (nx, ny), str(h_idx), f_num, col)

        draw_centered_text(draw, (cx, 112), "1/min × 1000", ImageFont.truetype(FONT_ARIAL_BI, 13), "#8A929C" if not aod else "#50565E")

        # SEPARATE UPPER AUDI DASH BOX for Battery % (frees up lower area below TT!)
        box_fill = "#111418" if not aod else "#000000"
        box_out = "#2E343D" if not aod else "#24282E"
        draw.rounded_rectangle([cx - 46, 136, cx + 46, 174], radius=8, fill=box_fill, outline=box_out, width=1)

        # Metallic slanted TT emblem
        tt_col = "#D8DDE4" if not aod else "#969CA4"
        tt_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="96" height="36" viewBox="0 0 96 36">
          <defs>
            <linearGradient id="ttg" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#FFFFFF"/>
              <stop offset="50%" stop-color="{tt_col}"/>
              <stop offset="100%" stop-color="#7C838C"/>
            </linearGradient>
          </defs>
          <g transform="skewX(-16) translate(12, 3)" fill="url(#ttg)">
            <polygon points="0,0 34,0 32,7 20,7 14,29 6,29 12,7 0,7"/>
            <polygon points="39,0 73,0 71,7 59,7 53,29 45,29 51,7 39,7"/>
          </g>
        </svg>'''
        img.alpha_composite(render_svg(tt_svg), (cx - 48, 298))

        # COMPACT LOWER AUDI DASH BOX (Date dd-mm-yyyy ONLY — clean breathing room below TT!)
        draw.rounded_rectangle([cx - 70, 354, cx + 70, 392], radius=8, fill=box_fill, outline=box_out, width=1)

        f_bat = ImageFont.truetype(FONT_DIN_ALT, 22)
        f_dt = ImageFont.truetype(FONT_DIN_ALT, 19)
        dt_col = "#C4CCD6" if not aod else "#848C96"
        # Static "%" inside upper battery box & hyphens inside lower date box
        draw.text((232, 143), "%", fill=white, font=f_bat)
        draw.text((186, 362), "-", fill=dt_col, font=f_dt)
        draw.text((216, 362), "-", fill=dt_col, font=f_dt)

        img.save(os.path.join(img_dir, "bg.png"))

        # Battery digits (13x24) & Date digits (10x20)
        for d in range(10):
            make_text_glyph(str(d), 13, 24, f_bat, white).save(os.path.join(img_dir, f"b{d}.png"))
            make_text_glyph(str(d), 10, 20, f_dt, dt_col).save(os.path.join(img_dir, f"d{d}.png"))

        # Rotating hands: RED hour & minute, WHITE sweep second (Normal ONLY)!
        hh = make_hand_img(40, 154, 20, 120, 112, 26, 5.5, 2.0, red_needle, "#FF8A80", glow_en=not aod)
        hm = make_hand_img(40, 204, 20, 166, 158, 30, 4.5, 1.5, red_needle, "#FF8A80", glow_en=not aod)
        hh.save(os.path.join(img_dir, "hand_hour.png"))
        hm.save(os.path.join(img_dir, "hand_min.png"))
        if not aod:
            hs = make_hand_img(28, 226, 14, 184, 178, 38, 2.0, 0.9, "#FFFFFF", "#FFFFFF", glow_en=True)
            hs.save(os.path.join(img_dir, "hand_sec.png"))

        # Hub cap placed cleanly ABOVE FaceWidgetAnalogClock
        hub_ring = "#D0D6DE" if not aod else "#787E86"
        hub = render_svg(f'''<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60" viewBox="0 0 60 60">
          <circle cx="30" cy="30" r="22" fill="#0B0D10" stroke="{hub_ring}" stroke-width="3.2"/>
          <circle cx="30" cy="30" r="16" fill="#050608" stroke="#282C32" stroke-width="1"/>
          <circle cx="30" cy="30" r="4" fill="{'#FFFFFF' if not aod else red_needle}"/>
        </svg>''')
        hub.save(os.path.join(img_dir, "hub_cap.png"))

        # Composite exact preview (10:09:36, 100% top box, 14-11-2026 bottom box)
        prev = img.copy()
        for i, ch in enumerate("100"):
            prev.alpha_composite(Image.open(os.path.join(img_dir, f"b{ch}.png")), (191 + i * 13, 143))
        for i, ch in enumerate("14"):
            prev.alpha_composite(Image.open(os.path.join(img_dir, f"d{ch}.png")), (165 + i * 10, 363))
        for i, ch in enumerate("11"):
            prev.alpha_composite(Image.open(os.path.join(img_dir, f"d{ch}.png")), (195 + i * 10, 363))
        for i, ch in enumerate("2026"):
            prev.alpha_composite(Image.open(os.path.join(img_dir, f"d{ch}.png")), (225 + i * 10, 363))

        def rot_hand(h_im, px, py, deg):
            c_tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            c_tmp.alpha_composite(h_im, (cx - px, cy - py))
            return c_tmp.rotate(-deg, resample=Image.Resampling.BICUBIC, center=(cx, cy))

        prev.alpha_composite(rot_hand(hh, 20, 120, 304.5))
        prev.alpha_composite(rot_hand(hm, 20, 166, 54.0))
        if not aod:
            prev.alpha_composite(rot_hand(hs, 14, 184, 216.0))
        prev.alpha_composite(hub, (cx - 30, cy - 30))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    b_str = "|".join(f"b{i}.png" for i in range(10))
    d_str = "|".join(f"d{i}.png" for i in range(10))

    def make_xml(title, is_aod=False):
        sec_attr = "" if is_aod else ' SecondHand_Image="hand_sec.png" SecondImage_rotate_xc="14" SecondImage_rotate_yc="184"'
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="191" Y="143" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="165" Y="363" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="195" Y="363" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="225" Y="363" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetAnalogClock" Shape="27" Name="clock" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" HourHandCorrection_En="1" MinuteHandCorrection_En="1" BgImage_rotate_xc="216" BgImage_rotate_yc="257" HourHand_ImageName="hand_hour.png" HourImage_rotate_xc="20" HourImage_rotate_yc="120" MinuteHand_Image="hand_min.png" MinuteImage_rotate_xc="20" MinuteImage_rotate_yc="166"{sec_attr} xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="hub_cap" X="186" Y="227" Width="60" Height="60" Alpha="255" Visible_Src="0" Bitmap="hub_cap.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    with open(os.path.join(norm_dir, "main.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 07 Audi TT Tachometer", False))
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 07 Audi TT AOD", True))

    compile_face(norm_dir, "main.fprj", "07_audi_tt_tachometer.face", "167220007")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE #08: HAL 9000 (Day/Night 24h Dynamic Red Eye + [HAL][HHMM] AOD -> [HAL][9000] Awake)
# ==============================================================================
def build_watch_08(helpers):
    print("\n=== [8/12] Building 08_hal_9000.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("08_hal9000")
    cx, ey = W // 2, 196

    # Map hour 0..23 -> 6 smooth day/night solar intensity tiers (0=midnight .. 5=midday)
    hour_to_tier = {}
    for hr in range(24):
        # Smooth cosine curve peaking at 14:00, lowest at 02:00
        s = 0.5 * (1.0 - math.cos(2.0 * math.pi * ((hr - 2) % 24) / 24.0))
        hour_to_tier[hr] = min(5, int(round(s * 5)))

    hal_list_str = "|".join(f"{hr}:hal_{hour_to_tier[hr]}.png" for hr in range(24))

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        tag_white = "#8E949C" if aod else "#FFFFFF"
        bx0, by0, bw, bh = cx - 122, 344, 244, 60
        split_x = bx0 + 106
        draw.rectangle([bx0, by0, split_x, by0 + bh], fill=tag_white)
        draw.rectangle([split_x, by0, bx0 + bw, by0 + bh], fill="#000000", outline=tag_white, width=2)

        f_hal = ImageFont.truetype(FONT_FUTURA, 38, index=2)
        f_dig = ImageFont.truetype(FONT_FUTURA, 38, index=0)
        draw_centered_text(draw, ((bx0 + split_x) // 2, by0 + bh // 2 - 1), "HAL", f_hal, "#000000")

        if not aod:
            # Awake (Normal): badge literally reads [HAL][9000]!
            bbox_d = draw.textbbox((0, 0), "9000", font=f_dig)
            dh = bbox_d[3] - bbox_d[1]
            draw.text((split_x + 14, by0 + (bh - dh) // 2 - bbox_d[1] - 1), "9000", fill=tag_white, font=f_dig)

        img.save(os.path.join(img_dir, "bg.png"))

        # Generate 6 day/night HAL lens intensity frames
        for tier in range(6):
            render_hal_lens_frame(tier / 5.0, aod=aod).save(os.path.join(img_dir, f"hal_{tier}.png"))

        if aod:
            for d in range(10):
                make_text_glyph(str(d), 24, 42, f_dig, tag_white).save(os.path.join(img_dir, f"d{d}.png"))

        # Preview
        prev = img.copy()
        sample_tier = 4 if not aod else 2  # Awake blazing day, AOD attenuated evening
        prev.paste(Image.open(os.path.join(img_dir, f"hal_{sample_tier}.png")), (cx - 112, ey - 112))
        if aod:
            for i, ch in enumerate("1058"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"d{ch}.png")), (214 + i * 24, 353))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)
    d_str = "|".join(f"d{i}.png" for i in range(10))

    xml_norm = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 08 HAL 9000" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="hal_eye" X="104" Y="84" Width="224" Height="224" Alpha="255" Visible_Src="0" Index_Src="0811" DefaultIndex="12" BitmapList="{hal_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    xml_aod = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 08 HAL 9000 AOD" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="hal_eye" X="104" Y="84" Width="224" Height="224" Alpha="255" Visible_Src="0" Index_Src="0811" DefaultIndex="10" BitmapList="{hal_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="214" Y="353" Width="24" Height="42" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="262" Y="353" Width="24" Height="42" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    with open(os.path.join(norm_dir, "main.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_norm)
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_aod)

    compile_face(norm_dir, "main.fprj", "08_hal_9000.face", "167220008")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE #09: ENERGY STAR / AWARD BIOS
# ==============================================================================
def build_watch_09(helpers):
    print("\n=== [9/12] Building 09_energy_star_bios.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("09_energy_bios")

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        y_col = "#FFE600" if not aod else "#B4A000"
        g_col = "#00D828" if not aod else "#008E1A"
        epa_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="136" height="94" viewBox="0 0 150 104">
          <path d="M 10 68 C 12 20, 62 4, 102 18 C 115 22, 124 30, 129 40" fill="none" stroke="{y_col}" stroke-width="4.2" stroke-linecap="round"/>
          <text x="14" y="64" font-family="Brush Script MT, Apple Chancery, Georgia, serif" font-style="italic" font-weight="bold" font-size="33" fill="{y_col}">energy</text>
          <polygon points="118,22 124,40 143,40 128,51 134,69 118,58 102,69 108,51 93,40 112,40" fill="none" stroke="{y_col}" stroke-width="3.6" stroke-linejoin="round"/>
          <line x1="8" y1="76" x2="144" y2="76" stroke="{g_col}" stroke-width="3.2"/>
          <text x="76" y="92" text-anchor="middle" font-family="Arial Narrow, Helvetica, sans-serif" font-weight="bold" font-size="11.5" letter-spacing="0.4" fill="{g_col}">EPA POLLUTION PREVENTER</text>
        </svg>'''
        img.alpha_composite(render_svg(epa_svg), (254, 34))

        if not aod:
            award_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="26" height="30" viewBox="0 0 26 30">
              <circle cx="15" cy="6" r="4.2" fill="#2068FF"/>
              <path d="M 6 12 L 22 12 L 19 28 L 13 21 L 7 28 Z" fill="#2068FF"/>
            </svg>'''
            img.alpha_composite(render_svg(award_svg), (34, 92))

        f_sm = ImageFont.truetype(FONT_COURIER_BOLD, 14)
        f_md = ImageFont.truetype(FONT_COURIER_BOLD, 17)
        c_hi = "#E8EEF2" if not aod else "#A8B0B8"
        c_mid = "#B4BCC4" if not aod else "#788088"
        c_acc = "#FFE600" if not aod else "#B4A000"

        if aod:
            draw.text((34, 154), "Award Modular BIOS v6.00PG", fill=c_mid, font=f_sm)
            draw.text((34, 172), "Redmi Watch 6 • Energy Star", fill=c_mid, font=f_sm)
            draw.text((34, 190), "Copyright (C) 1992-2026", fill="#666E76", font=f_sm)

            draw.text((34, 240), "SYS TIME :   :", fill=c_hi, font=f_md)
            draw.text((34, 270), "SYS DATE :      /  /", fill=c_hi, font=f_md)
            draw.text((34, 312), "BATT PWR :", fill=g_col, font=f_sm)
            draw.text((155, 312), "% [ENERGY OK]", fill=g_col, font=f_sm)
            draw.text((34, 362), "_", fill=c_hi, font=f_md)
        else:
            draw.text((66, 92), "Award BIOS v6.00PG", fill=c_hi, font=f_sm)
            draw.text((66, 110), "Redmi Watch 6 Ally", fill=c_mid, font=f_sm)
            draw.text((34, 134), "Copyright (C) 1992-2026, Xiaomi", fill=c_mid, font=f_sm)
            draw.text((34, 152), "HyperOS ARM Core • 2.07\" AMOLED", fill=c_mid, font=f_sm)
            draw.text((34, 170), "Display : 432x514 60Hz  512MB OK", fill=c_mid, font=f_sm)

            draw.text((34, 200), "SYSTEM TIME :", fill=c_acc, font=f_md)
            draw.text((200, 200), ":", fill=c_hi, font=f_md)
            draw.text((230, 200), ":", fill=c_hi, font=f_md)
            draw.text((34, 226), "SYSTEM DATE :", fill=c_acc, font=f_md)
            draw.text((200, 226), "/", fill=c_hi, font=f_md)
            draw.text((230, 226), "/", fill=c_hi, font=f_md)

            draw.text((34, 260), "Detecting Watch Sensors...", fill=c_mid, font=f_sm)
            draw.text((44, 284), "Battery Power ...", fill=g_col, font=f_md)
            draw.text((258, 284), "% [OK]", fill=g_col, font=f_md)
            draw.text((44, 310), "Pedometer     ...", fill=c_hi, font=f_md)
            draw.text((284, 310), "STP", fill=c_hi, font=f_md)
            draw.text((44, 336), "Heart Rate    ...", fill=c_hi, font=f_md)
            draw.text((264, 336), "BPM", fill=c_hi, font=f_md)
            draw.text((44, 362), "Weather Temp  ...", fill=c_hi, font=f_md)
            draw.text((254, 362), "°C", fill=c_hi, font=f_md)
            draw.text((44, 388), "SpO2 / BT     ...", fill=c_hi, font=f_md)
            draw.text((258, 388), "% /", fill=c_hi, font=f_md)

            draw_centered_text(draw, (W // 2, 444), "Press DEL to enter SETUP", f_sm, c_mid)
            draw_centered_text(draw, (W // 2, 466), "06/01/2026-RW6-565-HYPEROS-00", ImageFont.truetype(FONT_COURIER_BOLD, 12), "#687078")

        img.save(os.path.join(img_dir, "bg.png"))

        # Digits & Glyphs
        for d in range(10):
            make_text_glyph(str(d), 10, 20, f_md, c_hi).save(os.path.join(img_dir, f"n{d}.png"))
            make_text_glyph(str(d), 10, 20, f_md, g_col).save(os.path.join(img_dir, f"g{d}.png"))
            make_text_glyph(str(d), 9, 17, f_sm, g_col).save(os.path.join(img_dir, f"gs{d}.png"))
        helpers["save_multilang_weekdays"](img_dir, "w", 28, 20, f_md, c_hi, helpers["MULTILANG_DAYS_2"], align="left", include_extra=not aod)
        make_text_glyph("--", 24, 20, f_md, c_mid, align="left").save(os.path.join(img_dir, "bt0.png"))
        make_text_glyph("ON", 24, 20, f_md, g_col, align="left").save(os.path.join(img_dir, "bt1.png"))

        # Preview
        prev = img.copy()
        def pstr(pfx, s, x0, y0, step=10):
            for i, ch in enumerate(s):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"{pfx}{ch}.png")), (x0 + i * step, y0))

        if aod:
            pstr("n", "10", 146, 239)
            pstr("n", "58", 176, 239)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (146, 269))
            pstr("n", "14", 176, 269)
            pstr("n", "11", 206, 269)
            pstr("n", "2026", 236, 269)
            pstr("gs", "100", 125, 311, step=9)
        else:
            pstr("n", "10", 178, 199)
            pstr("n", "58", 210, 199)
            pstr("n", "36", 240, 199)
            pstr("n", "14", 178, 225)
            pstr("n", "11", 210, 225)
            pstr("n", "2026", 240, 225)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (290, 225))
            pstr("g", "100", 226, 283)
            pstr("n", "10485", 226, 309)
            pstr("n", "72", 226, 335)
            pstr("n", "22", 226, 361)
            pstr("n", "98", 236, 387)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "bt1.png")), (296, 387))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    n_str = "|".join(f"n{i}.png" for i in range(10))
    g_str = "|".join(f"g{i}.png" for i in range(10))
    gs_str = "|".join(f"gs{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:w{i}.png" for i in range(7))
    bt_str = "0:bt0.png|1:bt1.png"

    def make_norm_xml_09(title, lang):
        wkl = helpers["get_lang_bitmap_list"]("w", lang)
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="178" Y="199" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="210" Y="199" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="240" Y="199" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="178" Y="225" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="210" Y="225" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="240" Y="225" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="290" Y="225" Width="28" Height="20" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="226" Y="283" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{g_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="226" Y="309" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="0" Blanking="1" Value_Src="0821" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bpm" X="226" Y="335" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0822" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="temp" X="226" Y="361" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="0" Blanking="1" Value_Src="2031" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="spo2" X="226" Y="387" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0825" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bt" X="296" Y="387" Width="24" Height="20" Alpha="255" Visible_Src="0" Index_Src="2041" DefaultIndex="1" BitmapList="{bt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    xml_aod = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 09 Energy Star AOD" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="146" Y="239" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="176" Y="239" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="146" Y="269" Width="28" Height="20" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{w_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="176" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="206" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="236" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="125" Y="311" Width="9" Height="17" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{gs_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    helpers["write_multilang_styles"](norm_dir, make_norm_xml_09, "RW6 09 Energy Star BIOS")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_aod)

    compile_face(norm_dir, "main.fprj", "09_energy_star_bios.face", "167220009")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE #10: AMERICAN MEGATRENDS (AMI) BIOS
# ==============================================================================
def build_watch_10(helpers):
    print("\n=== [10/12] Building 10_ami_bios.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("10_ami_bios")

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        ami_logo = load_ami_logo(target_w=204, aod=aod)
        img.alpha_composite(ami_logo, (54, 42))

        f_sm = ImageFont.truetype(FONT_COURIER_BOLD, 14)
        f_md = ImageFont.truetype(FONT_COURIER_BOLD, 17)
        c_hi = "#E8EEF2" if not aod else "#A8B0B8"
        c_mid = "#B4BCC4" if not aod else "#788088"
        c_red = "#FF4B4B" if not aod else "#B03030"
        c_grn = "#4CE070"

        if aod:
            draw.text((34, 142), "AMIBIOS (C) 1992-2026", fill=c_mid, font=f_sm)
            draw.text((34, 160), "American Megatrends, Inc.", fill=c_mid, font=f_sm)
            draw.text((34, 182), "Redmi Watch 6 ACPI BIOS v6.0", fill="#687078", font=f_sm)

            draw.text((34, 240), "TIME :   :", fill=c_hi, font=f_md)
            draw.text((34, 270), "DATE :      /  /", fill=c_hi, font=f_md)
            draw.text((34, 312), "BATT :", fill=c_mid, font=f_sm)
            draw.text((122, 312), "% • HYPEROS OK", fill=c_mid, font=f_sm)
            draw.text((34, 362), "_", fill=c_hi, font=f_md)
        else:
            draw.text((34, 130), "AMIBIOS (C) 1992-2026 AMI, Inc.", fill=c_hi, font=f_sm)
            draw.text((34, 148), "Redmi Watch 6 HyperOS BIOS v6.0", fill=c_mid, font=f_sm)
            draw.text((34, 166), "LCD: 2.07\" 432x514 AMOLED 60Hz", fill=c_mid, font=f_sm)
            draw.text((34, 184), "CPU: ARM Core   MEM: 512MB OK", fill=c_mid, font=f_sm)

            draw.text((34, 212), "BIOS TIME   :", fill=c_red, font=f_md)
            draw.text((200, 212), ":", fill=c_hi, font=f_md)
            draw.text((230, 212), ":", fill=c_hi, font=f_md)
            draw.text((34, 238), "BIOS DATE   :", fill=c_red, font=f_md)
            draw.text((200, 238), "/", fill=c_hi, font=f_md)
            draw.text((230, 238), "/", fill=c_hi, font=f_md)

            draw.text((34, 270), "Auto-Detecting Watch Bus...", fill=c_mid, font=f_sm)
            draw.text((44, 294), "PWR Battery  :", fill=c_grn, font=f_md)
            draw.text((230, 294), "%  [OK]", fill=c_grn, font=f_md)
            draw.text((44, 320), "IMU Steps    :", fill=c_hi, font=f_md)
            draw.text((44, 346), "PPG Pulse    :", fill=c_hi, font=f_md)
            draw.text((236, 346), "BPM", fill=c_hi, font=f_md)
            draw.text((44, 372), "ENV Temp     :", fill=c_hi, font=f_md)
            draw.text((226, 372), "°C", fill=c_hi, font=f_md)
            draw.text((44, 398), "SpO2 / BT    :", fill=c_hi, font=f_md)
            draw.text((230, 398), "% /", fill=c_hi, font=f_md)

            draw_centered_text(draw, (W // 2, 446), "Press F2 or DEL to run Setup", f_sm, c_mid)
            draw_centered_text(draw, (W // 2, 468), "AMI-RW6-565-2026-HYPEROS-ACPI", ImageFont.truetype(FONT_COURIER_BOLD, 12), "#687078")

        img.save(os.path.join(img_dir, "bg.png"))

        for d in range(10):
            make_text_glyph(str(d), 10, 20, f_md, c_hi).save(os.path.join(img_dir, f"n{d}.png"))
            make_text_glyph(str(d), 10, 20, f_md, c_grn).save(os.path.join(img_dir, f"g{d}.png"))
            make_text_glyph(str(d), 9, 17, f_sm, c_mid).save(os.path.join(img_dir, f"ms{d}.png"))
        helpers["save_multilang_weekdays"](img_dir, "w", 28, 20, f_md, c_hi, helpers["MULTILANG_DAYS_2"], align="left", include_extra=not aod)
        make_text_glyph("OFFLINE", 76, 20, f_md, c_mid, align="left").save(os.path.join(img_dir, "bt0.png"))
        make_text_glyph("ONLINE", 76, 20, f_md, c_grn, align="left").save(os.path.join(img_dir, "bt1.png"))

        prev = img.copy()
        def pstr(pfx, s, x0, y0, step=10):
            for i, ch in enumerate(s):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"{pfx}{ch}.png")), (x0 + i * step, y0))

        if aod:
            pstr("n", "10", 104, 239)
            pstr("n", "58", 134, 239)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (104, 269))
            pstr("n", "14", 134, 269)
            pstr("n", "11", 164, 269)
            pstr("n", "2026", 194, 269)
            pstr("ms", "100", 92, 311, step=9)
        else:
            pstr("n", "10", 178, 211)
            pstr("n", "58", 210, 211)
            pstr("n", "36", 240, 211)
            pstr("n", "14", 178, 237)
            pstr("n", "11", 210, 237)
            pstr("n", "2026", 240, 237)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (290, 237))
            pstr("g", "100", 198, 293)
            pstr("n", "10485", 198, 319)
            pstr("n", "72", 198, 345)
            pstr("n", "22", 198, 371)
            pstr("n", "98", 208, 397)
            prev.alpha_composite(Image.open(os.path.join(img_dir, "bt1.png")), (268, 397))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    n_str = "|".join(f"n{i}.png" for i in range(10))
    g_str = "|".join(f"g{i}.png" for i in range(10))
    ms_str = "|".join(f"ms{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:w{i}.png" for i in range(7))
    bt_str = "0:bt0.png|1:bt1.png"

    def make_norm_xml_10(title, lang):
        wkl = helpers["get_lang_bitmap_list"]("w", lang)
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="178" Y="211" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="210" Y="211" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="240" Y="211" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="178" Y="237" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="210" Y="237" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="240" Y="237" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="290" Y="237" Width="28" Height="20" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="198" Y="293" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{g_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="198" Y="319" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="0" Blanking="1" Value_Src="0821" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bpm" X="198" Y="345" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0822" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="temp" X="198" Y="371" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="0" Blanking="1" Value_Src="2031" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="spo2" X="198" Y="397" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0825" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bt" X="268" Y="397" Width="76" Height="20" Alpha="255" Visible_Src="0" Index_Src="2041" DefaultIndex="1" BitmapList="{bt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    xml_aod = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 10 AMI BIOS AOD" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="104" Y="239" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="134" Y="239" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="104" Y="269" Width="28" Height="20" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{w_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="134" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="164" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="194" Y="269" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="92" Y="311" Width="9" Height="17" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{ms_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    helpers["write_multilang_styles"](norm_dir, make_norm_xml_10, "RW6 10 AMI BIOS")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_aod)

    compile_face(norm_dir, "main.fprj", "10_ami_bios.face", "167220010")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE #11: TERMINATOR T-800 / CYBERDYNE SYSTEMS
# ==============================================================================
def build_watch_11(helpers):
    print("\n=== [11/12] Building 11_terminator_cyberdyne.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("11_terminator")
    cx = W // 2

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        portrait = load_terminator_portrait(target_h=232, right_half_only=aod, aod=aod)
        img.alpha_composite(portrait, (cx - portrait.width // 2, 24))

        f_time = ImageFont.truetype(FONT_TERM, 66)
        time_col = "#FFFFFF" if not aod else "#9EA4AC"

        if aod:
            draw_centered_text(draw, (cx, 388), "T800", ImageFont.truetype(FONT_TERM, 30), "#7E848C")
        else:
            cyb = load_cyberdyne_landscape(target_w=296)
            img.alpha_composite(cyb, (cx - cyb.width // 2, 362))
            # Awake-ONLY live Battery % directly below Cyberdyne Systems logo
            f_bat = ImageFont.truetype(FONT_DIN_ALT, 23)
            draw.text((232, 434), "%", fill="#D6DCE4", font=f_bat)

        img.save(os.path.join(img_dir, "bg.png"))

        # Terminator Real NFI crisp uniform digits (62x58) + colon (24x58) LOCKED to identical (X,Y)!
        for d in range(10):
            make_text_glyph(str(d), 62, 58, f_time, time_col).save(os.path.join(img_dir, f"t{d}.png"))
        make_text_glyph(":", 24, 58, f_time, time_col).save(os.path.join(img_dir, "colon.png"))
        if not aod:
            f_bat = ImageFont.truetype(FONT_DIN_ALT, 23)
            for d in range(10):
                make_text_glyph(str(d), 14, 26, f_bat, "#FFFFFF").save(os.path.join(img_dir, f"b{d}.png"))

        # Preview (10:58 exact locked coordinates: X=74, 140, colon=204, 230, 296, Y=286)
        prev = img.copy()
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t1.png")), (74, 286))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t0.png")), (140, 286))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "colon.png")), (204, 286))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t5.png")), (230, 286))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t8.png")), (296, 286))
        if not aod:
            for i, ch in enumerate("100"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"b{ch}.png")), (188 + i * 14, 434))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)
    t_str = "|".join(f"t{i}.png" for i in range(10))
    b_str = "|".join(f"b{i}.png" for i in range(10))

    def make_xml(title, is_aod=False):
        bat_w = "" if is_aod else f'\n    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="188" Y="434" Width="14" Height="26" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />'
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="74" Y="286" Width="62" Height="58" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="4" Blanking="0" Value_Src="0811" BitmapList="{t_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="colon" X="204" Y="286" Width="24" Height="58" Alpha="255" Visible_Src="0" Bitmap="colon.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="230" Y="286" Width="62" Height="58" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="4" Blanking="0" Value_Src="1011" BitmapList="{t_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />{bat_w}
  </Screen>
</FaceProject>"""

    with open(os.path.join(norm_dir, "main.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 11 Terminator Cyberdyne", False))
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 11 Terminator AOD", True))

    compile_face(norm_dir, "main.fprj", "11_terminator_cyberdyne.face", "167220011")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE #12: APERTURE LABORATORIES (Dual Rhomboid Rings + Specimen Label)
# ==============================================================================
def build_watch_12(helpers):
    print("\n=== [12/12] Building 12_aperture_laboratories.face ===")
    prep_work_dirs = helpers["prep_work_dirs"]
    compile_face = helpers["compile_face"]
    clip_rounded = helpers["clip_rounded"]
    draw_centered_text = helpers["draw_centered_text"]
    make_text_glyph = helpers["make_text_glyph"]

    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("12_aperture")
    cx = W // 2

    # Map 0..23 hours -> 12 unique blue hour ring frames (hr % 12; 0 & 12 light all 24 rhomboids!)
    hr_list_str = "|".join(f"{hr}:hr_{hr % 12:02d}.png" for hr in range(24))
    # Map 0..59 minutes -> 18 unique orange minute ring frames (every ~3.3 min = 2 rhomboids of 36)
    # Keeps binary lightweight (~2 MB) while advancing smoothly all around the perimeter!
    mn_list_str = "|".join(f"{m}:mn_{min(18, int(round(m * 18 / 60))):02d}.png" for m in range(60))

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        p_blue = "#00A8FF" if not aod else "#0084CC"
        p_orange = "#FF7A00" if not aod else "#CC6200"
        t_blue = "#0B2538" if not aod else "#071824"
        t_orange = "#2D1806" if not aod else "#1D1004"

        if aod:
            ap_aod = load_aperture_logo_hd(target_w=312, blue_shutter=False, aod=True)
            img.alpha_composite(ap_aod, (cx - ap_aod.width // 2, H // 2 - ap_aod.height // 2))
        else:
            ap_norm = load_aperture_logo_hd(target_w=308, blue_shutter=True, aod=False)
            img.alpha_composite(ap_norm, (cx - ap_norm.width // 2, 74))

            draw.line([(46, 166), (W - 46, 166)], fill="#3A424C", width=2)

            # Center Pill Tag: "TEST SUBJECT #  :  " — EXACT vertical centering on y_c = 213!
            draw.rounded_rectangle([46, 180, W - 46, 246], radius=32, fill="#000000", outline="#FFFFFF", width=3)
            f_pill_t = ImageFont.truetype(FONT_DIN_COND, 37)
            pill_lbl = make_text_glyph("TEST SUBJECT #", 184, 36, f_pill_t, "#FFFFFF", align="left")
            pill_col = make_text_glyph(":", 12, 36, f_pill_t, "#FFFFFF", align="center")
            img.alpha_composite(pill_lbl, (80, 195))
            img.alpha_composite(pill_col, (297, 195))

            draw_centered_text(draw, (cx, 263), "DO NOT RELEASE  •  DO NOT CONTAMINATE", ImageFont.truetype(FONT_DIN_ALT, 12), "#8C96A2")

            # Lab telemetry grid
            draw.rounded_rectangle([46, 280, W - 46, 348], radius=10, fill="#000000", outline="#3A424C", width=1)
            draw.line([(cx, 288), (cx, 340)], fill="#2A3038", width=1)
            draw.line([(56, 314), (W - 56, 314)], fill="#2A3038", width=1)

            f_lbl = ImageFont.truetype(FONT_MENLO, 12)
            f_val = ImageFont.truetype(FONT_DIN_ALT, 18)
            draw.text((60, 290), "DATE", fill=p_blue, font=f_lbl)
            draw.text((126, 287), "/", fill="#FFFFFF", font=f_val)
            draw.text((156, 287), "/", fill="#FFFFFF", font=f_val)
            draw.text((cx + 14, 290), "BATT", fill=p_orange, font=f_lbl)
            draw.text((cx + 98, 287), "%", fill="#FFFFFF", font=f_val)
            draw.text((60, 323), "STEP", fill=p_blue, font=f_lbl)
            draw.text((cx + 14, 323), "PULSE", fill=p_orange, font=f_lbl)
            draw.text((cx + 104, 320), "BPM", fill="#FFFFFF", font=f_val)

            # Full-width white-on-black Barcode
            bc_x0, bc_y0, bc_y1 = 76, 364, 418
            draw.rectangle([bc_x0 - 8, bc_y0 - 4, W - bc_x0 + 8, bc_y1 + 4], outline="#FFFFFF", width=2)
            pattern = [3, 1, 2, 3, 1, 1, 4, 2, 1, 3, 2, 1, 2, 2, 4, 1, 1, 3, 1, 2, 3, 1, 2, 1, 4, 2, 1, 2, 3, 1, 2, 2, 1, 3, 2, 1, 3, 1, 2, 4, 1, 2, 1, 3, 2, 1, 3, 2, 1, 4, 1, 2, 3, 1, 2, 2, 3]
            bx = bc_x0
            for idx, pw in enumerate(pattern):
                w_bar = pw * 2
                if bx + w_bar > W - bc_x0:
                    break
                if idx % 2 == 0:
                    draw.rectangle([bx, bc_y0, bx + w_bar - 1, bc_y1], fill="#FFFFFF")
                bx += w_bar + 1

            draw_centered_text(draw, (cx, 440), "PROPERTY OF APERTURE LABORATORIES", ImageFont.truetype(FONT_DIN_ALT, 14), "#FFFFFF")
            draw_centered_text(draw, (cx, 459), "SPECIMEN ID: RW6-565-2026", ImageFont.truetype(FONT_MENLO, 11), "#7E8894")

        img.save(os.path.join(img_dir, "bg.png"))

        # Generate 12 outer Portal Blue hour rhomboid frames (24 total segments; glow=False for crisp RLE compression)
        for h_idx in range(12):
            lit = 24 if h_idx == 0 else h_idx * 2
            render_rhomboid_perimeter_ring(
                inset=9, thickness=7.5, n_segments=24, lit_count=lit,
                color_lit=p_blue, color_dim=t_blue, slant=7.0, gap=6.0, glow=False
            ).save(os.path.join(img_dir, f"hr_{h_idx:02d}.png"))

        # Generate 19 inner Portal Orange minute rhomboid frames (0..18 -> 0..36 lit in steps of 2)
        for m_idx in range(19):
            render_rhomboid_perimeter_ring(
                inset=20, thickness=7.5, n_segments=36, lit_count=m_idx * 2,
                color_lit=p_orange, color_dim=t_orange, slant=6.5, gap=5.0, glow=False
            ).save(os.path.join(img_dir, f"mn_{m_idx:02d}.png"))

        if not aod:
            f_pill_t = ImageFont.truetype(FONT_DIN_COND, 37)
            f_val = ImageFont.truetype(FONT_DIN_ALT, 18)
            for d in range(10):
                make_text_glyph(str(d), 15, 36, f_pill_t, "#FFFFFF").save(os.path.join(img_dir, f"p{d}.png"))
                make_text_glyph(str(d), 10, 20, f_val, "#FFFFFF").save(os.path.join(img_dir, f"v{d}.png"))

        # Preview (10:35 -> hr_10 + mn_11, universal numeric date 14/11/2026)
        prev = img.copy()
        prev.alpha_composite(Image.open(os.path.join(img_dir, "hr_10.png")), (0, 0))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "mn_11.png")), (0, 0))
        if not aod:
            prev.alpha_composite(Image.open(os.path.join(img_dir, "p1.png")), (267, 195))
            prev.alpha_composite(Image.open(os.path.join(img_dir, "p0.png")), (282, 195))
            prev.alpha_composite(Image.open(os.path.join(img_dir, "p3.png")), (309, 195))
            prev.alpha_composite(Image.open(os.path.join(img_dir, "p5.png")), (324, 195))
            for i, ch in enumerate("14"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (104 + i * 10, 287))
            for i, ch in enumerate("11"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (134 + i * 10, 287))
            for i, ch in enumerate("2026"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (164 + i * 10, 287))
            for i, ch in enumerate("100"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (cx + 66 + i * 10, 287))
            for i, ch in enumerate("10485"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (104 + i * 10, 320))
            for i, ch in enumerate("72"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"v{ch}.png")), (cx + 68 + i * 10, 320))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    p_str = "|".join(f"p{i}.png" for i in range(10))
    v_str = "|".join(f"v{i}.png" for i in range(10))

    xml_norm = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 12 Aperture Labs" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="ring_hr" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Index_Src="0811" DefaultIndex="10" BitmapList="{hr_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="ring_mn" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Index_Src="1011" DefaultIndex="35" BitmapList="{mn_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="267" Y="195" Width="15" Height="36" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{p_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="309" Y="195" Width="15" Height="36" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{p_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="104" Y="287" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="134" Y="287" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="164" Y="287" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="{cx + 66}" Y="287" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="104" Y="320" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="0" Blanking="1" Value_Src="0821" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bpm" X="{cx + 68}" Y="320" Width="10" Height="20" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0822" BitmapList="{v_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    xml_aod = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 12 Aperture AOD" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="ring_hr" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Index_Src="0811" DefaultIndex="10" BitmapList="{hr_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="ring_mn" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Index_Src="1011" DefaultIndex="35" BitmapList="{mn_list_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    with open(os.path.join(norm_dir, "main.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_norm)
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(xml_aod)

    compile_face(norm_dir, "main.fprj", "12_aperture_laboratories.face", "167220012")
    return prev_norm, prev_aod

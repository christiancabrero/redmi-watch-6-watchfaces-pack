#!/usr/bin/env python3
"""
Master Compiler for 6 Custom Watch Faces — Xiaomi Redmi Watch 6 (432 x 514 px, DeviceType 565).

Compiles 6 standalone, simultaneously installable .face binaries (Normal + AOD) with unique IDs
(167220001 .. 167220006) via EasyFace Compiler v4.23:
  1. 01_analog_luminous.face     — Symmetric circular dial, Arabic 1,2,4,5,7,8,10,11 + 12▼ + 3/6/9 pills,
                                   symmetric top battery circle (% green >=10%, red <10%), no second hand in AOD.
  2. 02_casio_f91w_fullscreen.face — Edge-to-edge Casio F-91W bezel following Redmi Watch 6 border-radius.
  3. 03_bios_setup_utility.face  — Retro BIOS (°C), 4 touch zones (Advanced->Apps, Boot->Settings,
                                   F1 Help->Flashlight, F9 Save->Alarm), pure black + green/yellow AOD.
  4. 04_code_editor_json.face    — Code editor JSON with full-left tab, live telemetry including "sleep",
                                   pure black AMOLED AOD.
  5. 05_apple_minimal_hd.face    — Supersampled HD vector Apple logo + SF Pro Bold, low-battery % (<10% ONLY).
  6. 06_casio_world_time_bw.face — B&W Casio AE-1200 with 24h Madrid UTC+1 dot-matrix day/night world map,
                                   alarms panel, battery, temp, date, steps, BPM.
"""

import os
import io
import re
import math
import shutil
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import resvg_py

W, H = 432, 514
SCREEN_RADIUS = 101  # Exact physical Redmi Watch 6 AMOLED screen corner radius (432x514)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
TOOLS_DIR = os.path.join(BASE_DIR, "tools")
BUILD_DIR = os.path.join(BASE_DIR, "build")
SHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
WORK_DIR = os.path.join(BASE_DIR, "_work")

COMPILER_EXE = os.path.join(TOOLS_DIR, "Compiler_v423.exe")
SVG_CASIO_PATH = os.path.join(ASSETS_DIR, "casio_f91w_ref.svg")
FONT_EURO = os.path.join(ASSETS_DIR, "fonts", "EuroStyle.ttf")

# macOS System Fonts
FONT_SF_ROUNDED = "/System/Library/Fonts/SFCompactRounded.ttf"
FONT_SF_NS = "/System/Library/Fonts/SFNS.ttf"
FONT_MENLO = "/System/Library/Fonts/Menlo.ttc"
FONT_COURIER_BOLD = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
FONT_ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_HELVETICA = "/System/Library/Fonts/Helvetica.ttc"
FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"

MONO_ENV = dict(os.environ)
MONO_ENV["MONO_IOMAP"] = "all"
MONO_ENV["MONO_PATH"] = TOOLS_DIR

os.makedirs(BUILD_DIR, exist_ok=True)
os.makedirs(SHOTS_DIR, exist_ok=True)

with open(SVG_CASIO_PATH, "r") as f:
    ROOT_CASIO_SVG = ET.fromstring(re.search(r"<svg.*?</svg>", f.read(), re.DOTALL).group(0))

SEGMENTS_7 = {
    0: ['A', 'B', 'C', 'D', 'E', 'F'],
    1: ['B', 'C'],
    2: ['A', 'B', 'G', 'E', 'D'],
    3: ['A', 'B', 'G', 'C', 'D'],
    4: ['F', 'G', 'B', 'C'],
    5: ['A', 'F', 'G', 'C', 'D'],
    6: ['A', 'F', 'E', 'D', 'C', 'G'],
    7: ['A', 'B', 'C'],
    8: ['A', 'B', 'C', 'D', 'E', 'F', 'G'],
    9: ['A', 'B', 'C', 'D', 'F', 'G'],
}

LANG_CODES = ("es", "en", "fr", "jp", "cn")
MULTILANG_DAYS_2 = {
    "es": {0: "DO", 1: "LU", 2: "MA", 3: "MI", 4: "JU", 5: "VI", 6: "SA"},
    "en": {0: "SU", 1: "MO", 2: "TU", 3: "WE", 4: "TH", 5: "FR", 6: "SA"},
    "fr": {0: "DI", 1: "LU", 2: "MA", 3: "ME", 4: "JE", 5: "VE", 6: "SA"},
    "jp": {0: "日", 1: "月", 2: "火", 3: "水", 4: "木", 5: "金", 6: "土"},
    "cn": {0: "周日", 1: "周一", 2: "周二", 3: "周三", 4: "周四", 5: "周五", 6: "周六"},
}
MULTILANG_DAYS_3 = {
    "es": {0: "DOM", 1: "LUN", 2: "MAR", 3: "MIÉ", 4: "JUE", 5: "VIE", 6: "SÁB"},
    "en": {0: "SUN", 1: "MON", 2: "TUE", 3: "WED", 4: "THU", 5: "FRI", 6: "SAT"},
    "fr": {0: "DIM", 1: "LUN", 2: "MAR", 3: "MER", 4: "JEU", 5: "VEN", 6: "SAM"},
    "jp": {0: "日曜", 1: "月曜", 2: "火曜", 3: "水曜", 4: "木曜", 5: "金曜", 6: "土曜"},
    "cn": {0: "周日", 1: "周一", 2: "周二", 3: "周三", 4: "周四", 5: "周五", 6: "周六"},
}
MULTILANG_DAYS_FULL = {
    "es": {0: "DOMINGO", 1: "LUNES", 2: "MARTES", 3: "MIERCOLES", 4: "JUEVES", 5: "VIERNES", 6: "SABADO"},
    "en": {0: "SUNDAY", 1: "MONDAY", 2: "TUESDAY", 3: "WEDNESDAY", 4: "THURSDAY", 5: "FRIDAY", 6: "SATURDAY"},
    "fr": {0: "DIMANCHE", 1: "LUNDI", 2: "MARDI", 3: "MERCREDI", 4: "JEUDI", 5: "VENDREDI", 6: "SAMEDI"},
    "jp": {0: "日曜日", 1: "月曜日", 2: "火曜日", 3: "水曜日", 4: "木曜日", 5: "金曜日", 6: "土曜日"},
    "cn": {0: "星期日", 1: "星期一", 2: "星期二", 3: "星期三", 4: "星期四", 5: "星期五", 6: "星期六"},
}
SPANISH_DAYS_2 = MULTILANG_DAYS_2["es"]
SPANISH_DAYS_3 = MULTILANG_DAYS_3["es"]
SPANISH_DAYS_FULL = MULTILANG_DAYS_FULL["es"]


def save_multilang_weekdays(img_dir, prefix, width, height, font, fill, table, align="center", include_extra=True):
    """Save ES default bitmaps ({prefix}{i}.png) + EN/FR/JP/CN bitmaps ({prefix}_{lang}_{i}.png)."""
    base_size = getattr(font, "size", 18)
    cjk_size = max(10, int(round(base_size * 0.86)))
    cjk_font = ImageFont.truetype(FONT_CJK, cjk_size)
    langs = LANG_CODES if include_extra else ("es",)
    for lang in langs:
        use_font = cjk_font if lang in ("jp", "cn") else font
        for idx, name in table[lang].items():
            fn = f"{prefix}{idx}.png" if lang == "es" else f"{prefix}_{lang}_{idx}.png"
            # Shrink CJK slightly if two-character string is wider than glyph box
            f_draw = use_font
            if lang in ("jp", "cn"):
                bb = f_draw.getbbox(name)
                if bb and (bb[2] - bb[0]) > width - 2:
                    s2 = max(10, int(cjk_size * (width - 2) / max(1, bb[2] - bb[0])))
                    f_draw = ImageFont.truetype(FONT_CJK, s2)
            make_text_glyph(name, width, height, f_draw, fill, align=align).save(os.path.join(img_dir, fn))


def get_lang_bitmap_list(prefix, lang):
    if lang == "es":
        return "|".join(f"{i}:{prefix}{i}.png" for i in range(7))
    return "|".join(f"{i}:{prefix}_{lang}_{i}.png" for i in range(7))


def write_multilang_styles(norm_dir, make_xml_for_lang, base_title):
    """Write main.fprj (ES default) + style_en/fr/jp/cn.fprj for on-watch 5-language switching."""
    lang_labels = {"es": "ES", "en": "EN", "fr": "FR", "jp": "JP", "cn": "CN"}
    for lang in LANG_CODES:
        fname = "main.fprj" if lang == "es" else f"style_{lang}.fprj"
        title = base_title if lang == "es" else f"{base_title[:27]} {lang_labels[lang]}"
        with open(os.path.join(norm_dir, fname), "w", encoding="utf-16") as f:
            f.write(make_xml_for_lang(title, lang))


def render_svg(svg_str):
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_str))).convert("RGBA")


def clip_rounded(im, radius=SCREEN_RADIUS):
    sw, sh = im.size[0] * 2, im.size[1] * 2
    mask = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=radius * 2, fill=255)
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    out = im.copy()
    out.putalpha(mask)
    return out


def draw_centered_text(draw, xy, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((xy[0] - tw / 2 - bbox[0], xy[1] - th / 2 - bbox[1]), text, font=font, fill=fill)


def make_text_glyph(text, w, h, font, fill, align="center"):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if align == "center":
        tx = (w - tw) / 2 - bbox[0]
    elif align == "right":
        tx = w - tw - bbox[0] - 1
    else:
        tx = -bbox[0]
    ty = (h - th) / 2 - bbox[1]
    d.text((tx, ty), text, font=font, fill=fill)
    return im


def get_7seg_digit(d, w, h, color, kind="hour_1"):
    vbs = {
        "hour_1": "531.5 671.0 86.1 157.0",
        "second_1": "984.8 710.0 65.8 120.0",
        "day_1": "990.5 559.0 55.1 83.0",
    }
    paths = ""
    for elem in ROOT_CASIO_SVG.iter():
        if elem.attrib.get("id") == kind:
            for child in elem:
                seg = child.attrib.get("id", "").split("_")[-1]
                if seg in SEGMENTS_7[d]:
                    paths += f'<path d="{child.attrib.get("d")}" fill="{color}" />\n'
    return render_svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vbs[kind]}">{paths}</svg>')


def get_7seg_colon(w, h, color):
    paths = ""
    for elem in ROOT_CASIO_SVG.iter():
        if elem.attrib.get("id") == "dots":
            for child in elem:
                paths += f'<path d="{child.attrib.get("d")}" fill="{color}" />\n'
    return render_svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="635.5 671.0 23.0 157.0">{paths}</svg>')


def extract_casio_group(group_id, target_w, target_h, viewbox, color_override=None):
    paths = ""
    for elem in ROOT_CASIO_SVG.iter():
        if elem.attrib.get("id") == group_id:
            for child in elem.iter():
                if child.tag.endswith("path"):
                    fill = color_override if color_override else child.attrib.get("fill", "white")
                    paths += f'<path d="{child.attrib.get("d")}" fill="{fill}" />\n'
    return render_svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="{target_w}" height="{target_h}" viewBox="{viewbox}">{paths}</svg>')


def prep_work_dirs(slug):
    root = os.path.join(WORK_DIR, slug)
    if os.path.exists(root):
        shutil.rmtree(root)
    norm_dir = os.path.join(root, "normal")
    norm_img = os.path.join(norm_dir, "images")
    norm_out = os.path.join(norm_dir, "output")
    aod_dir = os.path.join(root, "aod")
    aod_img = os.path.join(aod_dir, "images")
    os.makedirs(norm_img, exist_ok=True)
    os.makedirs(norm_out, exist_ok=True)
    os.makedirs(aod_img, exist_ok=True)
    os.symlink("../aod", os.path.join(norm_dir, "AOD"))
    return norm_dir, norm_img, aod_dir, aod_img


def patch_face_id(face_path, new_id_str):
    id_bytes = new_id_str.encode("ascii") + b"\x00" * (16 - len(new_id_str))
    with open(face_path, "r+b") as f:
        f.seek(40)
        f.write(id_bytes)


def compile_face(norm_dir, fprj_name, out_filename, watchface_id):
    fprj_path = os.path.abspath(os.path.join(norm_dir, fprj_name))
    out_path = os.path.join(BUILD_DIR, out_filename)
    if os.path.exists(out_path):
        os.remove(out_path)
    cmd = ["mono", COMPILER_EXE, "-b", fprj_path, BUILD_DIR, out_filename, "565"]
    res = subprocess.run(cmd, env=MONO_ENV, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(out_path):
        print(res.stdout)
        print(res.stderr)
        raise RuntimeError(f"Compilation failed for {out_filename}")
    patch_face_id(out_path, watchface_id)
    with open(out_path, "rb") as f:
        hdr = f.read(168)
    faces = hdr[28]
    flags = hdr[30]
    fid = hdr[40:56].rstrip(b"\x00").decode("ascii", errors="ignore")
    title = hdr[104:136].rstrip(b"\x00").decode("utf-8", errors="ignore")
    sz_kb = os.path.getsize(out_path) / 1024
    print(f"  [OK] {out_filename} | {sz_kb:.1f} KB | Faces={faces} | Flags={flags} (AOD={bool(flags&4)}) | ID={fid} | Title='{title}'")
    return out_path


def save_touch_btn(img_dir, name, w, h):
    Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(os.path.join(img_dir, name))


# ==============================================================================
# WATCHFACE 1: ANALOG LUMINOUS (Symmetric Circular Dial, 12▼, 3/6/9 pills,
#              Arabic 1,2,4,5,7,8,10,11, Top Symmetric Battery % green / red <10%,
#              No Second Hand in AOD)
# ==============================================================================
def build_watch_01():
    print("\n=== [1/6] Building 01_analog_luminous.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("01_analog")
    cx, cy = W // 2, H // 2  # (216, 257)

    def make_dial_bg(aod=False):
        S = 2
        cw, ch = W * S, H * S
        scx, scy = cx * S, cy * S
        img = Image.new("RGBA", (cw, ch), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        green_main = "#1FE855" if not aod else "#18C446"
        green_dim = "#0E6828" if not aod else "#094219"

        # PERFECTLY SYMMETRIC CIRCULAR 60-minute tick ring!
        r_out = 200 * S
        for m in range(60):
            ang = math.radians(m * 6 - 90)
            is_major = (m % 5 == 0)
            r_in = (186 if is_major else 191) * S
            x1, y1 = scx + r_out * math.cos(ang), scy + r_out * math.sin(ang)
            x2, y2 = scx + r_in * math.cos(ang), scy + r_in * math.sin(ang)
            col = green_main if is_major else green_dim
            lw = (5 if is_major else 3) * S // 2
            draw.line([(x1, y1), (x2, y2)], fill=col, width=lw)

        # All 12 indices on a TRUE PERFECT CIRCLE (R = 156 px)
        R_idx = 156 * S
        font_num = ImageFont.truetype(FONT_SF_ROUNDED, 44 * S)
        font_num.set_variation_by_name("Bold")

        for hr in range(1, 13):
            ang = math.radians(hr * 30 - 90)
            ix = scx + R_idx * math.cos(ang)
            iy = scy + R_idx * math.sin(ang)
            if hr == 12:
                # Iconic inverted luminous green triangle at 12 with smooth rounded corners (matching 3/6/9 pills!)
                tw, th = 22 * S, 32 * S
                # Render supersampled SVG triangle with smooth rounded stroke-linejoin matching ph=7*S
                tri_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{int(tw*2 + 24)}" height="{int(th*1.3 + 24)}" viewBox="0 0 {int(tw*2 + 24)} {int(th*1.3 + 24)}">
                  <polygon points="{12 + 7*S:.1f},{12 + 7*S:.1f} {12 + tw*2 - 7*S:.1f},{12 + 7*S:.1f} {12 + tw:.1f},{12 + th*1.12 - 7*S:.1f}"
                           fill="{green_main}" stroke="{green_main}" stroke-width="{14*S}" stroke-linejoin="round"/>
                </svg>'''
                tri_im = render_svg(tri_svg)
                img.alpha_composite(tri_im, (int(ix - tri_im.width / 2), int(iy - tri_im.height * 0.48)))
            elif hr in (3, 6, 9):
                # Classic horizontal rounded luminous green pill dashes (matching original reference!)
                pw, ph = 20 * S, 7 * S
                draw.rounded_rectangle([ix - pw, iy - ph, ix + pw, iy + ph], radius=ph, fill=green_main)
            else:
                draw_centered_text(draw, (ix, iy), str(hr), font_num, green_main)

        # Symmetric Top (Battery) & Bottom (Date) Sub-dial Circles (cy ± 80 = 177 & 337)
        for sub_y in (177 * S, 337 * S):
            sr = 33 * S
            if not aod:
                draw.ellipse([scx - sr, sub_y - sr, scx + sr, sub_y + sr], fill="#1B1E20", outline="#2E3236", width=2)
            else:
                draw.ellipse([scx - sr, sub_y - sr, scx + sr, sub_y + sr], fill="#000000", outline="#1F3E26", width=2)

        return img.resize((W, H), Image.Resampling.LANCZOS)

    def make_hand_png(length, width, pivot_tail, outline="#FFFFFF", inner="#000000", is_second=False):
        S = 2
        pad = 12 * S
        if is_second:
            pw = 16 * S
            ph = (length + pivot_tail + 16) * S
            piv_x = pw // 2
            piv_y = (length + 8) * S
            im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.line([(piv_x, piv_y + pivot_tail * S), (piv_x, piv_y - length * S)], fill="#FF2B2B", width=int(3.4 * S))
            r1 = 6 * S
            d.ellipse([piv_x - r1, piv_y - r1, piv_x + r1, piv_y + r1], fill="#FF2B2B")
            r2 = 2.5 * S
            d.ellipse([piv_x - r2, piv_y - r2, piv_x + r2, piv_y + r2], fill="#000000")
            return im.resize((pw // S, ph // S), Image.Resampling.LANCZOS), piv_x // S, piv_y // S
        else:
            pw = (width + 12) * S
            ph = (length + pivot_tail + 16) * S
            piv_x = pw // 2
            piv_y = (length + 8) * S
            im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            # Stem from pivot to blade start
            stem_y = piv_y - 22 * S
            tip_y = piv_y - length * S
            d.line([(piv_x, piv_y), (piv_x, stem_y)], fill=outline, width=int(5 * S))
            hw = (width * S) / 2.0
            d.rounded_rectangle([piv_x - hw, tip_y, piv_x + hw, stem_y], radius=hw, fill=outline)
            in_w = max(2, hw - 3.2 * S)
            d.rounded_rectangle([piv_x - in_w, tip_y + 3.2 * S, piv_x + in_w, stem_y - 3.2 * S], radius=in_w, fill=inner)
            # Center pivot ring
            pr = 8.5 * S
            d.ellipse([piv_x - pr, piv_y - pr, piv_x + pr, piv_y + pr], fill=outline)
            ir = 3.5 * S
            d.ellipse([piv_x - ir, piv_y - ir, piv_x + ir, piv_y + ir], fill="#000000")
            return im.resize((pw // S, ph // S), Image.Resampling.LANCZOS), piv_x // S, piv_y // S

    def gen_variant_assets(img_dir, aod=False):
        bg = make_dial_bg(aod=aod)
        bg.save(os.path.join(img_dir, "bg.png"))

        green_col = "#1FE855" if not aod else "#18C446"
        txt_col = "#FFFFFF" if not aod else "#D2D2D2"
        hand_col = "#FFFFFF" if not aod else "#CFCFCF"

        # Battery digits (13x22) for top circle (Digits=3 centered -> fits "100" inside 66px circle!)
        f_num = ImageFont.truetype(FONT_SF_ROUNDED, 21)
        f_num.set_variation_by_name("Bold")
        for d in range(10):
            make_text_glyph(str(d), 13, 22, f_num, txt_col).save(os.path.join(img_dir, f"bat{d}.png"))

        # Day digits (14x24) for bottom circle
        f_day = ImageFont.truetype(FONT_SF_ROUNDED, 23)
        f_day.set_variation_by_name("Bold")
        for d in range(10):
            make_text_glyph(str(d), 14, 24, f_day, txt_col).save(os.path.join(img_dir, f"day{d}.png"))

        # Weekday images (36x18) for bottom circle
        f_wk = ImageFont.truetype(FONT_SF_ROUNDED, 14)
        f_wk.set_variation_by_name("Bold")
        save_multilang_weekdays(img_dir, "wk", 36, 18, f_wk, green_col, MULTILANG_DAYS_2, align="center", include_extra=not aod)

        # Conditional "%" symbol images (28x18): RED (<10%) vs GREEN (>=10%)!
        make_text_glyph("%", 28, 18, f_wk, "#FF2B2B").save(os.path.join(img_dir, "pct_red.png"))
        make_text_glyph("%", 28, 18, f_wk, green_col).save(os.path.join(img_dir, "pct_green.png"))

        # Real Analog Hands
        im_h, hrx, hry = make_hand_png(106, 15, 16, outline=hand_col)
        im_m, mrx, mry = make_hand_png(156, 12, 16, outline=hand_col)
        im_h.save(os.path.join(img_dir, "hand_hour.png"))
        im_m.save(os.path.join(img_dir, "hand_min.png"))
        srx, sry = 0, 0
        if not aod:
            im_s, srx, sry = make_hand_png(174, 4, 34, is_second=True)
            im_s.save(os.path.join(img_dir, "hand_sec.png"))

        # Render exact preview (10:09:36, VI 14, 100% green in Normal / 8% red in AOD showcase)
        prev = bg.copy()
        if not aod:
            prev.alpha_composite(Image.open(os.path.join(img_dir, "pct_green.png")), (cx - 14, 154))
            for i, ch in enumerate("100"):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"bat{ch}.png")), (cx - 20 + i * 14, 174))
        else:
            prev.alpha_composite(Image.open(os.path.join(img_dir, "pct_red.png")), (cx - 14, 154))
            prev.alpha_composite(Image.open(os.path.join(img_dir, "bat8.png")), (cx - 6, 174))

        prev.alpha_composite(Image.open(os.path.join(img_dir, "wk5.png")), (cx - 18, 315))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "day1.png")), (cx - 15, 334))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "day4.png")), (cx + 1, 334))

        # Composite rotated hands onto preview using exact pivot!
        def paste_rotated(canvas, hand_im, rx, ry, angle_deg):
            # Place hand inside a big square centered on pivot, rotate clockwise (-angle_deg), paste at (cx, cy)
            rad = max(hand_im.size) * 2
            sq = Image.new("RGBA", (rad, rad), (0, 0, 0, 0))
            sq.alpha_composite(hand_im, (rad // 2 - rx, rad // 2 - ry))
            rot = sq.rotate(-angle_deg, resample=Image.Resampling.BICUBIC)
            canvas.alpha_composite(rot, (cx - rad // 2, cy - rad // 2))

        paste_rotated(prev, im_h, hrx, hry, 304.5)  # 10:09
        paste_rotated(prev, im_m, mrx, mry, 54.0)
        if not aod:
            paste_rotated(prev, im_s, srx, sry, 216.0)  # :36

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return (hrx, hry, mrx, mry, srx, sry), prev_r

    (nhrx, nhry, nmrx, nmry, nsrx, nsry), prev_norm = gen_variant_assets(norm_img, aod=False)
    (ahrx, ahry, amrx, amry, _, _), prev_aod = gen_variant_assets(aod_img, aod=True)

    pct_list = "|".join(f"{i}:{'pct_red.png' if i < 10 else 'pct_green.png'}" for i in range(101))
    bat_list = "|".join(f"bat{i}.png" for i in range(10))
    day_list = "|".join(f"day{i}.png" for i in range(10))
    wk_list = "|".join(f"{i}:wk{i}.png" for i in range(7))

    # Alignment="1" (Center): PosX = X + (W * Digits)//2 -> want PosX = 216:
    # bat: W=13, D=3 -> 39//2=19 -> X = 216 - 19 = 197
    # day: W=14, D=2 -> 28//2=14 -> X = 216 - 14 = 202
    def make_norm_xml(title, lang):
        wkl = get_lang_bitmap_list("wk", lang)
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bat_pct" X="202" Y="154" Width="28" Height="18" Alpha="255" Visible_Src="0" Index_Src="0841" DefaultIndex="100" BitmapList="{pct_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="197" Y="174" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="1" Spacing="1" Blanking="1" Value_Src="0841" BitmapList="{bat_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="198" Y="315" Width="36" Height="18" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="202" Y="334" Width="14" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="1" Spacing="1" Blanking="1" Value_Src="1812" BitmapList="{day_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetAnalogClock" Shape="27" Name="clock" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" HourHandCorrection_En="1" MinuteHandCorrection_En="1" BgImage_rotate_xc="216" BgImage_rotate_yc="257" HourHand_ImageName="hand_hour.png" HourImage_rotate_xc="{nhrx}" HourImage_rotate_yc="{nhry}" MinuteHand_Image="hand_min.png" MinuteImage_rotate_xc="{nmrx}" MinuteImage_rotate_yc="{nmry}" SecondHand_Image="hand_sec.png" SecondImage_rotate_xc="{nsrx}" SecondImage_rotate_yc="{nsry}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    aod_xml = f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="RW6 01 Analog AOD" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bat_pct" X="202" Y="154" Width="28" Height="18" Alpha="255" Visible_Src="0" Index_Src="0841" DefaultIndex="100" BitmapList="{pct_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="197" Y="174" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="1" Spacing="1" Blanking="1" Value_Src="0841" BitmapList="{bat_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="198" Y="315" Width="36" Height="18" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wk_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="202" Y="334" Width="14" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="1" Spacing="1" Blanking="1" Value_Src="1812" BitmapList="{day_list}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetAnalogClock" Shape="27" Name="clock" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" HourHandCorrection_En="1" MinuteHandCorrection_En="1" BgImage_rotate_xc="216" BgImage_rotate_yc="257" HourHand_ImageName="hand_hour.png" HourImage_rotate_xc="{ahrx}" HourImage_rotate_yc="{ahry}" MinuteHand_Image="hand_min.png" MinuteImage_rotate_xc="{amrx}" MinuteImage_rotate_yc="{amry}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, make_norm_xml, "RW6 01 Analog Luminous")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(aod_xml)

    compile_face(norm_dir, "main.fprj", "01_analog_luminous.face", "167220001")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE 2: CASIO F-91W FULL-SCREEN EDGE-TO-EDGE BORDER
# ==============================================================================
def build_watch_02():
    print("\n=== [2/6] Building 02_casio_f91w_fullscreen.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("02_casio_full")

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        blue = "#0E57A9" if not aod else "#0D4A91"
        white = "#FFFFFF" if not aod else "#C8C8C8"
        gold = "#C9B472" if not aod else "#A8965E"
        red = "#A81C22" if not aod else "#8C181D"
        lcd_fill = "#DFE4DD" if not aod else "#000000"
        digit_col = "#181D14" if not aod else "#FFFFFF"

        # Edge-to-edge rounded borders concentrically matching Redmi Watch 6 (R=101)
        draw.rounded_rectangle([8, 8, W - 9, H - 9], radius=SCREEN_RADIUS - 8, outline=blue, width=8)
        draw.rounded_rectangle([20, 20, W - 21, H - 21], radius=SCREEN_RADIUS - 20, outline=white, width=2)

        img.alpha_composite(extract_casio_group("casio", 126, 24, "450 338 232 45", white), (64, 52))
        img.alpha_composite(extract_casio_group("f-91w", 114, 20, "813 344 222 39", gold), (248, 55))
        draw.rounded_rectangle([40, 92, W - 40, 100], radius=3, fill=blue)

        font_tiny = ImageFont.truetype(FONT_EURO, 13)
        font_gold = ImageFont.truetype(FONT_EURO, 16)
        draw.polygon([(44, 121), (57, 117), (57, 125)], fill=red)
        draw.text((64, 114), "LIGHT", fill=white, font=font_tiny)
        draw.text((196, 112), "ALARM CHRONOGRAPH", fill=gold, font=font_gold)

        lcd_box = [42, 144, W - 42, 368]
        draw.rounded_rectangle([lcd_box[0] - 4, lcd_box[1] - 4, lcd_box[2] + 4, lcd_box[3] + 4], radius=22, outline=white, width=2)
        draw.rounded_rectangle(lcd_box, radius=18, fill=lcd_fill)

        # Static "%" symbol inside LCD
        draw.text((100, 169), "%", fill=digit_col, font=ImageFont.truetype(FONT_EURO, 29))

        draw.polygon([(44, 392), (57, 388), (57, 396)], fill=red)
        draw.text((64, 385), "MODE", fill=white, font=font_tiny)
        draw.text((186, 385), "ALARM ON·OFF/24HR", fill=white, font=font_tiny)
        draw.polygon([(W - 44, 392), (W - 57, 388), (W - 57, 396)], fill=red)

        draw.rounded_rectangle([46, 410, 162, 417], radius=3, fill=blue)
        draw.rounded_rectangle([270, 410, W - 46, 417], radius=3, fill=blue)
        draw.rounded_rectangle([168, 410, 264, 464], radius=14, outline=blue, width=5)
        img.alpha_composite(extract_casio_group("wr", 72, 26, "654 943 172 45", red), (180, 424))

        font_wr = ImageFont.truetype(FONT_EURO, 20)
        draw.text((68, 428), "WATER", fill=white, font=font_wr)
        draw.text((282, 428), "RESIST", fill=white, font=font_wr)

        img.save(os.path.join(img_dir, "bg.png"))

        # Digits
        for d in range(10):
            get_7seg_digit(d, 44, 82, digit_col, "hour_1").save(os.path.join(img_dir, f"h{d}.png"))
            get_7seg_digit(d, 32, 62, digit_col, "second_1").save(os.path.join(img_dir, f"s{d}.png"))
            get_7seg_digit(d, 28, 42, digit_col, "day_1").save(os.path.join(img_dir, f"d{d}.png"))
            get_7seg_digit(d, 13, 22, digit_col, "hour_1").save(os.path.join(img_dir, f"b{d}.png"))
            get_7seg_digit(d, 12, 22, digit_col, "hour_1").save(os.path.join(img_dir, f"bat{d}.png"))
        get_7seg_colon(14, 82, digit_col).save(os.path.join(img_dir, "colon.png"))

        font_wk = ImageFont.truetype(FONT_EURO, 30)
        save_multilang_weekdays(img_dir, "w", 56, 34, font_wk, digit_col, MULTILANG_DAYS_2, align="right", include_extra=not aod)

        if not aod:
            save_touch_btn(img_dir, "btn_light.png", 110, 46)
            save_touch_btn(img_dir, "btn_alarm.png", 210, 46)

        # Preview
        prev = img.copy()
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bat1.png")), (58, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bat0.png")), (72, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bat0.png")), (86, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b1.png")), (136, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b1.png")), (151, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b2.png")), (174, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b0.png")), (189, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b2.png")), (204, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "b6.png")), (219, 174))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (244, 168))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "d1.png")), (308, 164))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "d4.png")), (341, 164))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h1.png")), (58, 234))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h0.png")), (112, 234))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "colon.png")), (166, 234))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h5.png")), (186, 234))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h8.png")), (240, 234))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "s3.png")), (300, 254))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "s6.png")), (338, 254))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    h_str = "|".join(f"h{i}.png" for i in range(10))
    s_str = "|".join(f"s{i}.png" for i in range(10))
    d_str = "|".join(f"d{i}.png" for i in range(10))
    b_str = "|".join(f"b{i}.png" for i in range(10))
    bat_str = "|".join(f"bat{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:w{i}.png" for i in range(7))

    def make_xml(title, is_aod=False, lang="es"):
        wkl = get_lang_bitmap_list("w", lang)
        touch = "" if is_aod else """
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[flashlight]_RGBA" X="38" Y="102" Width="110" Height="46" Alpha="255" Visible_Src="0" Bitmap="btn_light.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[alarm]_RGBA" X="180" Y="102" Width="210" Height="46" Alpha="255" Visible_Src="0" Bitmap="btn_alarm.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />"""
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />{touch}
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="62" Y="174" Width="12" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="2" Blanking="1" Value_Src="0841" BitmapList="{bat_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="136" Y="174" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="2" Blanking="0" Value_Src="1012" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="174" Y="174" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="2" Blanking="0" Value_Src="0812" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="244" Y="168" Width="56" Height="34" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="313" Y="164" Width="28" Height="42" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="5" Blanking="1" Value_Src="1812" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="68" Y="234" Width="44" Height="82" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="10" Blanking="1" Value_Src="0811" BitmapList="{h_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="colon" X="166" Y="234" Width="14" Height="82" Alpha="255" Visible_Src="0" Bitmap="colon.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="186" Y="234" Width="44" Height="82" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="10" Blanking="0" Value_Src="1011" BitmapList="{h_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="300" Y="254" Width="32" Height="62" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="6" Blanking="0" Value_Src="1811" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, lambda t, lg: make_xml(t, False, lg), "RW6 02 Casio F-91W Full")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 02 Casio F-91W AOD", True, "es"))

    compile_face(norm_dir, "main.fprj", "02_casio_f91w_fullscreen.face", "167220002")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE 3: RETRO PC BIOS SETUP UTILITY (°C, 4 Touch Zones, Green/Yellow AOD)
# ==============================================================================
def build_watch_03():
    print("\n=== [3/6] Building 03_bios_setup_utility.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("03_bios")

    def gen_variant(img_dir, aod=False):
        if not aod:
            bg_body, hdr_bg, hdr_fg = "#C2C6C9", "#14B4B4", "#000000"
            tab_bg, tab_act_bg, tab_act_fg, tab_fg = "#0000A8", "#C2C6C9", "#000080", "#D8D8D8"
            border_col, lbl_col, val_col = "#000080", "#000088", "#000000"
            foot_bg, foot_fg = "#14B4B4", "#000000"
        else:
            bg_body, hdr_bg, hdr_fg = "#000000", "#000000", "#28E850"
            tab_bg, tab_act_bg, tab_act_fg, tab_fg = "#000000", "#0F2914", "#FFD84D", "#198A32"
            border_col, lbl_col, val_col = "#22B842", "#28E850", "#FFD84D"
            foot_bg, foot_fg = "#000000", "#28E850"

        img = Image.new("RGBA", (W, H), bg_body)
        draw = ImageDraw.Draw(img)

        f_hdr = ImageFont.truetype(FONT_COURIER_BOLD, 25)
        f_tab = ImageFont.truetype(FONT_COURIER_BOLD, 21)
        f_row = ImageFont.truetype(FONT_COURIER_BOLD, 21)
        f_foot = ImageFont.truetype(FONT_COURIER_BOLD, 21)

        # Header
        draw.rectangle([0, 0, W, 86], fill=hdr_bg)
        draw_centered_text(draw, (W // 2, 34), "BIOS", f_hdr, hdr_fg)
        draw_centered_text(draw, (W // 2, 64), "Setup Utility", f_hdr, hdr_fg)
        if aod:
            draw.line([(28, 86), (W - 28, 86)], fill=border_col, width=2)

        # Tabs: MAIN | Advanced (Apps) | Boot (Settings)
        draw.rectangle([0, 88, W, 126], fill=tab_bg)
        draw.rectangle([24, 92, 118, 126], fill=tab_act_bg)
        draw_centered_text(draw, (71, 109), "MAIN", f_tab, tab_act_fg)
        draw_centered_text(draw, (206, 109), "Advanced", f_tab, tab_fg)
        draw_centered_text(draw, (342, 109), "Boot", f_tab, tab_fg)
        if aod:
            draw.line([(20, 126), (W - 20, 126)], fill=border_col, width=2)

        # Main BIOS double box (clears R=101 bottom corners cleanly)
        draw.rectangle([16, 136, W - 16, 440], outline=border_col, width=2)
        draw.rectangle([20, 140, W - 20, 436], outline=border_col, width=1)

        # Static labels & punctuation
        draw.text((32, 158), "System Time:", fill=lbl_col, font=f_row)
        draw.text((254, 158), ":", fill=val_col, font=f_row)
        draw.text((294, 158), ":", fill=val_col, font=f_row)

        draw.text((32, 190), "System Date:", fill=lbl_col, font=f_row)
        draw.text((254, 190), "/", fill=val_col, font=f_row)
        draw.text((294, 190), "/", fill=val_col, font=f_row)

        draw.text((32, 222), "Day of Week:", fill=lbl_col, font=f_row)
        draw.text((32, 254), "System BATT:", fill=lbl_col, font=f_row)
        draw.text((266, 254), "%", fill=val_col, font=f_row)

        draw.line([(32, 290), (W - 32, 290)], fill=border_col, width=1)

        draw.text((32, 304), "Weather Temp:", fill=lbl_col, font=f_row)
        draw.text((256, 304), "°C", fill=val_col, font=f_row)

        draw.text((32, 336), "Steps Taken:", fill=lbl_col, font=f_row)
        draw.text((32, 368), "Heart Rate:", fill=lbl_col, font=f_row)
        draw.text((272, 368), "BPM", fill=val_col, font=f_row)

        draw.text((32, 400), "BT Status:", fill=lbl_col, font=f_row)

        # Footer: F1 Help (Flashlight) | F9 Save (Alarm)
        draw.rectangle([0, 450, W, H], fill=foot_bg)
        if aod:
            draw.line([(40, 450), (W - 40, 450)], fill=border_col, width=2)
        draw_centered_text(draw, (W // 2, 472), "F1 Help   F9 Save", f_foot, foot_fg)

        img.save(os.path.join(img_dir, "bg.png"))

        # Monospace value digits (13x24)
        for d in range(10):
            make_text_glyph(str(d), 13, 24, f_row, val_col).save(os.path.join(img_dir, f"num{d}.png"))
        # Weekday images (150x24) in 5 languages (ES/EN/FR/JP/CN)
        save_multilang_weekdays(img_dir, "wk", 150, 24, f_row, val_col, MULTILANG_DAYS_FULL, align="left", include_extra=not aod)
        # BT Status (120x24)
        make_text_glyph("OFFLINE", 120, 24, f_row, val_col, align="left").save(os.path.join(img_dir, "bt0.png"))
        make_text_glyph("ONLINE", 120, 24, f_row, val_col, align="left").save(os.path.join(img_dir, "bt1.png"))

        if not aod:
            save_touch_btn(img_dir, "btn_adv.png", 156, 44)
            save_touch_btn(img_dir, "btn_boot.png", 120, 44)
            save_touch_btn(img_dir, "btn_help.png", 150, 56)
            save_touch_btn(img_dir, "btn_save.png", 150, 56)

        # Preview
        prev = img.copy()
        def paste_str(s, x0, y0):
            cx = x0
            for ch in s:
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"num{ch}.png")), (cx, y0))
                cx += 13

        paste_str("10", 224, 157)
        paste_str("58", 266, 157)
        paste_str("36", 306, 157)
        paste_str("14", 224, 189)
        paste_str("11", 266, 189)
        paste_str("2026", 306, 189)
        prev.alpha_composite(Image.open(os.path.join(img_dir, "wk5.png")), (224, 221))
        paste_str("100", 224, 253)
        paste_str("22", 224, 303)
        paste_str("10485", 224, 335)
        paste_str("72", 224, 367)
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bt1.png")), (224, 399))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    n_str = "|".join(f"num{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:wk{i}.png" for i in range(7))
    bt_str = "0:bt0.png|1:bt1.png"

    def make_xml(title, is_aod=False, lang="es"):
        wkl = get_lang_bitmap_list("wk", lang)
        touch = "" if is_aod else """
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[launcher]_RGBA" X="128" Y="86" Width="156" Height="44" Alpha="255" Visible_Src="0" Bitmap="btn_adv.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[settings]_RGBA" X="286" Y="86" Width="120" Height="44" Alpha="255" Visible_Src="0" Bitmap="btn_boot.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[flashlight]_RGBA" X="58" Y="452" Width="150" Height="56" Alpha="255" Visible_Src="0" Bitmap="btn_help.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[alarm]_RGBA" X="224" Y="452" Width="150" Height="56" Alpha="255" Visible_Src="0" Bitmap="btn_save.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />"""
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />{touch}
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="224" Y="157" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="266" Y="157" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="306" Y="157" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1811" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="224" Y="189" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="266" Y="189" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="306" Y="189" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="224" Y="221" Width="150" Height="24" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="224" Y="253" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="temp" X="224" Y="303" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="0" Blanking="1" Value_Src="2031" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="224" Y="335" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="0" Blanking="1" Value_Src="0821" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hrm" X="224" Y="367" Width="13" Height="24" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0822" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bt" X="224" Y="399" Width="120" Height="24" Alpha="255" Visible_Src="0" Index_Src="2041" DefaultIndex="1" BitmapList="{bt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, lambda t, lg: make_xml(t, False, lg), "RW6 03 BIOS Setup Utility")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 03 BIOS AOD", True, "es"))

    compile_face(norm_dir, "main.fprj", "03_bios_setup_utility.face", "167220003")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE 4: CODE EDITOR JSON (Full-Left Tab, "sleep" instead of "storage",
#              Pure Black AMOLED AOD)
# ==============================================================================
def build_watch_04():
    print("\n=== [4/6] Building 04_code_editor_json.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("04_json")

    def gen_variant(img_dir, aod=False):
        bg = "#16191F" if not aod else "#000000"
        tab_bar = "#1E222A" if not aod else "#000000"
        gutter = "#4B5363" if not aod else "#38404A"
        c_brace = "#D8DEE9" if not aod else "#A8B2C1"
        c_key = "#F0A452" if not aod else "#E09644"
        c_str = "#61C8FF" if not aod else "#50B4E8"
        c_num = "#98E06C" if not aod else "#7ED452"
        c_bool = "#C678DD" if not aod else "#B46AC9"

        img = Image.new("RGBA", (W, H), bg)
        draw = ImageDraw.Draw(img)

        f_tab = ImageFont.truetype(FONT_MENLO, 17)
        f_ln = ImageFont.truetype(FONT_MENLO, 17)
        f_code = ImageFont.truetype(FONT_MENLO, 18)

        # Active tab flush all the way to left edge (X=0), text closer to left (X=48) & sleeker width (246 px)!
        draw.rectangle([0, 0, W, 58], fill=tab_bar)
        if not aod:
            draw.rectangle([0, 14, 246, 58], fill=bg)
            draw.rectangle([0, 14, 246, 18], fill="#61C8FF")
            draw.line([(246, 14), (246, 58)], fill="#2D333E", width=2)
            draw.line([(246, 57), (W, 57)], fill="#2D333E", width=1)
        else:
            draw.line([(0, 57), (W, 57)], fill="#242A32", width=1)
            draw.line([(246, 14), (246, 57)], fill="#242A32", width=1)
        draw.text((48, 27), "watchface.json  ×", fill="#E6EDF3" if not aod else "#8B949E", font=f_tab)

        # Static JSON template lines (leave exact character-aligned slots for dynamic widgets!)
        # Menlo size 18 has exact monospace advance = 11 px per character!
        CHAR_W = 11
        LINE_H = 23
        Y0 = 66
        X0 = 60

        def put_tokens(line_idx, tokens):
            y = Y0 + (line_idx - 1) * LINE_H
            draw.text((28, y + 1), f"{line_idx:2d}", fill=gutter, font=f_ln)
            cx = X0
            for tok, col in tokens:
                draw.text((cx, y), tok, fill=col, font=f_code)
                cx += len(tok) * CHAR_W

        put_tokens(1, [("{", c_brace)])
        put_tokens(2, [('  "date"', c_key), (': "', c_brace), ('   ', c_str), ('  /  /    "', c_str), (',', c_brace)])
        put_tokens(3, [('  "time"', c_key), (': "', c_brace), ('  :  :  "', c_str), (',', c_brace)])
        put_tokens(4, [('  "stats"', c_key), (': {', c_brace)])
        put_tokens(5, [('    "bpm"', c_key), (':    ', c_brace), (',', c_brace)])
        put_tokens(6, [('    "steps"', c_key), (':      ', c_brace), (',', c_brace)])
        put_tokens(7, [('    "dist"', c_key), (': "   km"', c_str), (',', c_brace)])
        put_tokens(8, [('    "kcal"', c_key), (':     ', c_brace), (',', c_brace)])
        put_tokens(9, [('    "spo2"', c_key), (': "   %"', c_str), (',', c_brace)])
        put_tokens(10, [('    "stress"', c_key), (':    ', c_brace)])
        put_tokens(11, [('  },', c_brace)])
        put_tokens(12, [('  "temp"', c_key), (': "  °C"', c_str), (',', c_brace)])
        put_tokens(13, [('  "battery"', c_key), (': "   %"', c_str), (',', c_brace)])
        put_tokens(14, [('  "charging"', c_key), (':      ', c_brace), (',', c_brace)])
        put_tokens(15, [('  "sleep"', c_key), (':    ', c_brace), (',', c_brace)])
        put_tokens(16, [('  "bt"', c_key), (':      ', c_brace)])
        put_tokens(17, [("}", c_brace)])

        img.save(os.path.join(img_dir, "bg.png"))

        # Generate crisp monospace digit bitmaps (11x22) in cyan (strings) & green (numbers)
        for d in range(10):
            make_text_glyph(str(d), 11, 22, f_code, c_str).save(os.path.join(img_dir, f"str{d}.png"))
            make_text_glyph(str(d), 11, 22, f_code, c_num).save(os.path.join(img_dir, f"num{d}.png"))

        save_multilang_weekdays(img_dir, "wk", 26, 22, f_code, c_str, MULTILANG_DAYS_2, align="left", include_extra=not aod)

        make_text_glyph("false", 56, 22, f_code, c_bool, align="left").save(os.path.join(img_dir, "bool0.png"))
        make_text_glyph("true", 56, 22, f_code, c_bool, align="left").save(os.path.join(img_dir, "bool1.png"))

        # Exact coordinates per line (X = X0 + col * 11, Y = Y0 + (line-1)*24)
        def pos(line, col):
            return X0 + col * CHAR_W, Y0 + (line - 1) * LINE_H

        # Render exact preview
        prev = img.copy()
        def paste_digits(pfx, s, line, col):
            px, py = pos(line, col)
            for i, ch in enumerate(s):
                prev.alpha_composite(Image.open(os.path.join(img_dir, f"{pfx}{ch}.png")), (px + i * CHAR_W, py))

        # Line 2: '  "date": "VI 14/11/2026",' -> cols: 0..10 is '  "date": "', col 11=VI, 14=14, 17=11, 20=2026
        prev.alpha_composite(Image.open(os.path.join(img_dir, "wk5.png")), pos(2, 11))
        paste_digits("str", "14", 2, 14)
        paste_digits("str", "11", 2, 17)
        paste_digits("str", "2026", 2, 20)
        # Line 3: '  "time": "10:58:36",' -> col 11=10, 14=58, 17=36
        paste_digits("str", "10", 3, 11)
        paste_digits("str", "58", 3, 14)
        paste_digits("str", "36", 3, 17)
        # Line 5: '    "bpm":  72,' -> col 11
        paste_digits("num", "72", 5, 11)
        # Line 6: '    "steps": 10485,' -> col 13
        paste_digits("num", "10485", 6, 13)
        # Line 7: '    "dist": " 7 km",' -> col 13
        paste_digits("str", "7", 7, 14)
        # Line 8: '    "kcal": 482,' -> col 12
        paste_digits("num", "482", 8, 12)
        # Line 9: '    "spo2": " 98%",' -> col 13
        paste_digits("str", "98", 9, 14)
        # Line 10: '    "stress": 32' -> col 14
        paste_digits("num", "32", 10, 14)
        # Line 12: '  "temp": "22°C",' -> col 11
        paste_digits("str", "22", 12, 11)
        # Line 13: '  "battery": "100%",' -> col 14
        paste_digits("str", "100", 13, 14)
        # Line 14: '  "charging": false,' -> col 14
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bool0.png")), pos(14, 14))
        # Line 15: '  "sleep": 86,' -> col 11
        paste_digits("num", "86", 15, 11)
        # Line 16: '  "bt": true' -> col 8
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bool1.png")), pos(16, 8))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    s_str = "|".join(f"str{i}.png" for i in range(10))
    n_str = "|".join(f"num{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:wk{i}.png" for i in range(7))
    b_str = "0:bool0.png|1:bool1.png"

    CHAR_W, LINE_H, Y0, X0 = 11, 23, 66, 60
    def p(line, col):
        return X0 + col * CHAR_W, Y0 + (line - 1) * LINE_H

    def make_xml(title, lang="es"):
        wkl = get_lang_bitmap_list("wk", lang)
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="{p(2,11)[0]}" Y="{p(2,11)[1]}" Width="26" Height="22" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="{p(2,14)[0]}" Y="{p(2,14)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1812" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="{p(2,17)[0]}" Y="{p(2,17)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1012" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="{p(2,20)[0]}" Y="{p(2,20)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="0" Value_Src="0812" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="{p(3,11)[0]}" Y="{p(3,11)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="0811" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="{p(3,14)[0]}" Y="{p(3,14)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1011" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="{p(3,17)[0]}" Y="{p(3,17)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="0" Blanking="0" Value_Src="1811" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bpm" X="{p(5,11)[0]}" Y="{p(5,11)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0822" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="{p(6,13)[0]}" Y="{p(6,13)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="0" Blanking="1" Value_Src="0821" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="dist" X="{p(7,13)[0]}" Y="{p(7,13)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="0" Blanking="1" Value_Src="1821" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="kcal" X="{p(8,12)[0]}" Y="{p(8,12)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="0" Blanking="1" Value_Src="0823" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="spo2" X="{p(9,13)[0]}" Y="{p(9,13)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0825" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="stress" X="{p(10,14)[0]}" Y="{p(10,14)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="0826" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="temp" X="{p(12,11)[0]}" Y="{p(12,11)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="0" Blanking="1" Value_Src="2031" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="{p(13,14)[0]}" Y="{p(13,14)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="0" Blanking="1" Value_Src="0841" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="chg" X="{p(14,14)[0]}" Y="{p(14,14)[1]}" Width="56" Height="22" Alpha="255" Visible_Src="0" Index_Src="1041" DefaultIndex="0" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sleep" X="{p(15,11)[0]}" Y="{p(15,11)[1]}" Width="11" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="0" Blanking="1" Value_Src="1028" BitmapList="{n_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bt" X="{p(16,8)[0]}" Y="{p(16,8)[1]}" Width="56" Height="22" Alpha="255" Visible_Src="0" Index_Src="2041" DefaultIndex="1" BitmapList="{b_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, make_xml, "RW6 04 Code Editor JSON")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 04 Code Editor AOD", "es"))

    compile_face(norm_dir, "main.fprj", "04_code_editor_json.face", "167220004")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE 5: APPLE MINIMALIST HD (Supersampled Vector Logo + Low Bat <10% ONLY)
# ==============================================================================
def build_watch_05():
    print("\n=== [5/6] Building 05_apple_minimal_hd.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("05_apple")

    apple_path = (
        "M 318.7 268.7 c -0.2 -36.7 16.4 -64.4 50 -84.8 c -18.8 -26.9 -47.2 -41.7 -84.7 -44.6 "
        "c -35.5 -2.8 -74.3 20.7 -88.5 20.7 c -15 0 -49.4 -19.7 -76.4 -19.7 C 63.3 141.2 4 184.8 4 273.5 "
        "q 0 39.3 14.4 81.2 c 12.8 36.7 59 126.7 107.2 125.2 c 25.2 -0.6 43 -17.9 75.8 -17.9 "
        "c 31.8 0 48.3 17.9 76.4 17.9 c 48.6 -0.7 90.4 -82.5 102.6 -119.3 c -65.2 -30.7 -61.7 -90 -61.7 -91.9 z "
        "M 262.1 99.6 c 27.3 -32.4 24.8 -61.9 24 -72.5 c -24.1 1.4 -52 16.4 -67.9 34.9 "
        "c -17.5 19.8 -27.8 44.3 -25.6 71.9 c 26.1 2 49.9 -11.4 69.5 -34.3 z"
    )

    def gen_variant(img_dir, aod=False):
        S = 2
        bg_big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 255))
        if not aod:
            svg_logo = f'<svg xmlns="http://www.w3.org/2000/svg" width="{148*S}" height="{180*S}" viewBox="-10 15 410 480"><path d="{apple_path}" fill="#FFFFFF" /></svg>'
        else:
            svg_logo = f'<svg xmlns="http://www.w3.org/2000/svg" width="{148*S}" height="{180*S}" viewBox="-10 15 410 480"><path d="{apple_path}" fill="none" stroke="#C8C8C8" stroke-width="11" stroke-linejoin="round" /></svg>'
        logo = render_svg(svg_logo)
        bg_big.alpha_composite(logo, ((W * S - logo.size[0]) // 2, 58 * S))
        bg = bg_big.resize((W, H), Image.Resampling.LANCZOS)
        bg.save(os.path.join(img_dir, "bg.png"))

        time_col = "#FFFFFF" if not aod else "#D6D6D6"
        red_col = "#FF3B30" if not aod else "#CC3028"

        # Supersampled SF Pro Bold time digits (58x92) & colon (24x92)
        f_time = ImageFont.truetype(FONT_SF_NS, 96 * S)
        f_time.set_variation_by_name("Bold")
        for d in range(10):
            g = make_text_glyph(str(d), 58 * S, 92 * S, f_time, time_col).resize((58, 92), Image.Resampling.LANCZOS)
            g.save(os.path.join(img_dir, f"t{d}.png"))
        make_text_glyph(":", 24 * S, 92 * S, f_time, time_col).resize((24, 92), Image.Resampling.LANCZOS).save(os.path.join(img_dir, "colon.png"))

        # Weekday (86x40, right-aligned red) in 5 languages (ES/EN/FR/JP/CN) & Day digits (22x40, white)
        f_date = ImageFont.truetype(FONT_SF_NS, 34 * S)
        f_date.set_variation_by_name("Bold")
        f_date_cjk = ImageFont.truetype(FONT_CJK, 30 * S)
        for lang in (LANG_CODES if not aod else ("es",)):
            u_font = f_date_cjk if lang in ("jp", "cn") else f_date
            for idx, name in MULTILANG_DAYS_3[lang].items():
                fn = f"wk{idx}.png" if lang == "es" else f"wk_{lang}_{idx}.png"
                make_text_glyph(name, 86 * S, 40 * S, u_font, red_col, align="right").resize((86, 40), Image.Resampling.LANCZOS).save(os.path.join(img_dir, fn))
        for d in range(10):
            make_text_glyph(str(d), 22 * S, 40 * S, f_date, time_col).resize((22, 40), Image.Resampling.LANCZOS).save(os.path.join(img_dir, f"d{d}.png"))

        # Low battery <10% ONLY ImageList frames (80x32): 0%..9% in red, 10..100 transparent!
        f_low = ImageFont.truetype(FONT_SF_NS, 24 * S)
        f_low.set_variation_by_name("Semibold")
        for i in range(10):
            make_text_glyph(f"{i}%", 80 * S, 32 * S, f_low, red_col).resize((80, 32), Image.Resampling.LANCZOS).save(os.path.join(img_dir, f"low{i}.png"))
        Image.new("RGBA", (80, 32), (0, 0, 0, 0)).save(os.path.join(img_dir, "low_empty.png"))

        # Preview (10:09, JUE 13; show "8%" in Normal preview to illustrate <10% alert, hidden in AOD for >=10%!)
        prev = bg.copy()
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t1.png")), (84, 268))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t0.png")), (144, 268))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "colon.png")), (204, 268))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t0.png")), (230, 268))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "t9.png")), (290, 268))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "wk4.png")), (134, 386))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "d1.png")), (228, 386))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "d3.png")), (251, 386))
        if not aod:
            prev.alpha_composite(Image.open(os.path.join(img_dir, "low8.png")), (176, 444))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r

    prev_norm = gen_variant(norm_img, aod=False)
    prev_aod = gen_variant(aod_img, aod=True)

    t_str = "|".join(f"t{i}.png" for i in range(10))
    d_str = "|".join(f"d{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:wk{i}.png" for i in range(7))
    low_str = "|".join(f"{i}:{'low' + str(i) + '.png' if i < 10 else 'low_empty.png'}" for i in range(101))

    def make_xml(title, lang="es"):
        wkl = get_lang_bitmap_list("wk", lang)
        # Hour right-aligned to 202 (W=58, D=2 -> 116 -> X=86)
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="86" Y="268" Width="58" Height="92" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="2" Blanking="1" Value_Src="0811" BitmapList="{t_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="colon" X="204" Y="268" Width="24" Height="92" Alpha="255" Visible_Src="0" Bitmap="colon.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="230" Y="268" Width="58" Height="92" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="2" Blanking="0" Value_Src="1011" BitmapList="{t_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="134" Y="386" Width="86" Height="40" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="4" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="228" Y="386" Width="22" Height="40" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="1" Blanking="1" Value_Src="1812" BitmapList="{d_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="lowbat" X="176" Y="444" Width="80" Height="32" Alpha="255" Visible_Src="0" Index_Src="0841" DefaultIndex="100" BitmapList="{low_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, make_xml, "RW6 05 Apple Minimal HD")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 05 Apple Minimal AOD", "es"))

    compile_face(norm_dir, "main.fprj", "05_apple_minimal_hd.face", "167220005")
    return prev_norm, prev_aod


# ==============================================================================
# WATCHFACE 6: CASIO WORLD TIME B&W (AE-1200) — 24h Madrid UTC+1 Dot-Matrix
#              Day/Night World Map, Alarms Panel, Date, Battery, Steps, BPM
# ==============================================================================
def render_dotmatrix_world_map(mw, mh, hour_madrid, aod=False):
    continents = [
        [(-165, 65), (-140, 70), (-95, 72), (-78, 62), (-55, 52), (-68, 44), (-76, 35),
         (-81, 25), (-90, 21), (-84, 10), (-92, 15), (-105, 20), (-118, 32), (-125, 48), (-140, 60)],
        [(-52, 60), (-42, 62), (-20, 72), (-25, 81), (-55, 80), (-58, 70)],
        [(-80, 10), (-62, 10), (-50, 0), (-35, -8), (-40, -22), (-55, -35),
         (-68, -54), (-74, -46), (-72, -20), (-81, -5)],
        [(-10, 36), (0, 38), (12, 44), (24, 38), (38, 46), (52, 58), (40, 68),
         (24, 70), (8, 62), (10, 54), (2, 51), (-6, 48), (-9, 42)],
        [(-6, 50), (2, 51), (0, 58), (-6, 57)],
        [(-17, 15), (-6, 35), (10, 37), (32, 31), (42, 12), (51, 11), (40, -10),
         (33, -26), (20, -35), (14, -22), (9, 4), (-8, 5)],
        [(44, -25), (49, -13), (50, -16), (46, -25)],
        [(36, 42), (48, 42), (52, 58), (70, 72), (120, 74), (170, 66), (156, 52),
         (140, 44), (128, 36), (122, 24), (108, 12), (100, 4), (96, 18), (88, 22),
         (78, 8), (68, 24), (58, 24), (48, 30), (35, 32)],
        [(130, 32), (141, 36), (145, 44), (140, 42), (132, 34)],
        [(96, 5), (105, -6), (118, -8), (115, -3), (103, 0)],
        [(114, -22), (130, -12), (142, -11), (153, -27), (148, -38), (135, -34), (115, -34)],
        [(168, -46), (178, -37), (175, -36), (167, -45)],
    ]

    def proj(lon, lat):
        return (lon + 180.0) / 360.0 * mw, (85.0 - lat) / 150.0 * mh

    day_bg = "#EAECE8" if not aod else "#000000"
    land_col = "#181A18" if not aod else "#E4E6E4"
    dot_ocean = "#363936" if not aod else "#5A605A"
    dot_land = "#D8DCD6" if not aod else "#2A2E2A"
    grid_col = "#C2C6C0" if not aod else "#242824"

    # Madrid CET = UTC+1 -> convert watch local hour to UTC!
    hour_utc = (hour_madrid - 1.0) % 24.0
    subsolar_lon = (12.0 - hour_utc) * 15.0
    decl = math.radians(-18.0)

    term_pts = []
    for i in range(0, mw + 1, 2):
        lon = (i / mw) * 360.0 - 180.0
        ha = math.radians(lon - subsolar_lon)
        lat_rad = math.atan(-math.cos(ha) / math.tan(decl))
        lat_deg = max(-65.0, min(85.0, math.degrees(lat_rad)))
        term_pts.append(proj(lon, lat_deg))

    night_poly_pts = [(0, 0)] + term_pts + [(mw, 0)]
    night_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in night_poly_pts) + " Z"
    term_line_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in term_pts)

    land_paths = ""
    land_clip_paths = ""
    for poly in continents:
        pts = [proj(lon, lat) for lon, lat in poly]
        d_str = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
        land_paths += f'<path d="{d_str}" fill="{land_col}" />\n'
        land_clip_paths += f'<path d="{d_str}" />\n'

    grid_lines = f'<line x1="0" y1="{proj(0,0)[1]:.1f}" x2="{mw}" y2="{proj(0,0)[1]:.1f}" stroke="{grid_col}" stroke-width="0.9" stroke-dasharray="2,3" />'
    for lon_g in [-120, -60, 0, 60, 120]:
        gx = proj(lon_g, 0)[0]
        grid_lines += f'<line x1="{gx:.1f}" y1="0" x2="{gx:.1f}" y2="{mh}" stroke="{grid_col}" stroke-width="0.7" opacity="0.55" />'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{mw}" height="{mh}" viewBox="0 0 {mw} {mh}">
      <defs>
        <clipPath id="nightClip"><path d="{night_d}" /></clipPath>
        <clipPath id="landClip">{land_clip_paths}</clipPath>
        <pattern id="dotsOcean" width="4" height="4" patternUnits="userSpaceOnUse">
          <rect x="0.5" y="0.5" width="1.5" height="1.5" rx="0.6" fill="{dot_ocean}" />
          <rect x="2.5" y="2.5" width="1.5" height="1.5" rx="0.6" fill="{dot_ocean}" />
        </pattern>
        <pattern id="dotsLand" width="4" height="4" patternUnits="userSpaceOnUse">
          <rect x="0.5" y="0.5" width="1.3" height="1.3" rx="0.5" fill="{dot_land}" />
          <rect x="2.5" y="2.5" width="1.3" height="1.3" rx="0.5" fill="{dot_land}" />
        </pattern>
      </defs>
      <rect width="{mw}" height="{mh}" fill="{day_bg}" />
      {grid_lines}
      {land_paths}
      <g clip-path="url(#nightClip)">
        <rect width="{mw}" height="{mh}" fill="url(#dotsOcean)" />
        <g clip-path="url(#landClip)">
          <rect width="{mw}" height="{mh}" fill="{land_col}" />
          <rect width="{mw}" height="{mh}" fill="url(#dotsLand)" />
        </g>
      </g>
      <path d="{term_line_d}" fill="none" stroke="{'#3A3D3A' if not aod else '#707670'}" stroke-width="1.1" stroke-dasharray="2,2" />
    </svg>"""
    return render_svg(svg)


def build_watch_06():
    print("\n=== [6/6] Building 06_casio_world_time_bw.face ===")
    norm_dir, norm_img, aod_dir, aod_img = prep_work_dirs("06_casio_world")

    def gen_variant(img_dir, aod=False):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        lcd_bg = "#EAECE8" if not aod else "#000000"
        ink = "#111311" if not aod else "#FFFFFF"
        muted = "#4A4E4A" if not aod else "#8C928C"
        frame_line = "#FFFFFF" if not aod else "#9A9A9A"
        sub_border = "#111311" if not aod else "#B0B0B0"

        # Outer white border concentrically matching Redmi Watch 6 (R=101)
        draw.rounded_rectangle([10, 10, W - 11, H - 11], radius=SCREEN_RADIUS - 10, outline=frame_line, width=3)

        # Header cleanly tucked inside top R=91 rounded bezel dome
        draw.text((72, 34), "5 ALARMS", fill=frame_line, font=ImageFont.truetype(FONT_EURO, 16))
        draw.text((72, 54), "WORLD TIME", fill="#9A9E9A", font=ImageFont.truetype(FONT_EURO, 12))
        draw.text((258, 34), "CASIO", fill=frame_line, font=ImageFont.truetype(FONT_ARIAL_BOLD, 28))

        # Upper-Left Alarms LCD Box (shows dynamic Next Alarm 0851:1051 + status slots!)
        draw.rounded_rectangle([28, 86, 186, 250], radius=12, fill=lcd_bg, outline=frame_line if aod else None, width=2)
        draw.rounded_rectangle([32, 90, 182, 114], radius=6, fill=ink if not aod else "#1E221E")
        draw.text((42, 95), "NEXT ALARM", fill=lcd_bg if not aod else "#FFFFFF", font=ImageFont.truetype(FONT_EURO, 13))

        f_alm = ImageFont.truetype(FONT_MENLO, 14)
        # Row 1: Dynamic alarm (AL1 HH:MM)
        draw.text((38, 124), "AL1", fill=ink, font=f_alm)
        draw.text((98, 124), ":", fill=ink, font=f_alm)
        draw.ellipse([162, 127, 170, 135], fill=ink)
        # Remaining iconic Casio alarm indicators
        for row_i, (tag, val, on) in enumerate([("AL2", "SYNC", True), ("AL3", "--:--", False), ("AL4", "--:--", False), ("SIG", "1H ON", True)], 1):
            ay = 124 + row_i * 24
            draw.text((38, ay), f"{tag} {val}", fill=ink if on else muted, font=f_alm)
            if on:
                draw.ellipse([162, ay + 3, 170, ay + 11], fill=ink)
            else:
                draw.ellipse([162, ay + 3, 170, ay + 11], outline=muted, width=1)

        # Upper-Right Top Status Strip (Battery %, Temp °C, BT)
        draw.rounded_rectangle([196, 86, W - 28, 130], radius=10, fill=lcd_bg, outline=frame_line if aod else None, width=2)
        draw.rectangle([204, 102, 222, 114], outline=ink, width=1)
        draw.rectangle([222, 105, 225, 111], fill=ink)
        draw.rectangle([206, 104, 220, 112], fill=ink)
        f_mini = ImageFont.truetype(FONT_EURO, 15)
        draw.text((264, 100), "%", fill=ink, font=f_mini)
        draw.text((318, 100), "°C", fill=ink, font=f_mini)

        # Upper-Right World Map Frame (24h dynamic dot-matrix map placed inside!)
        map_box = [196, 138, W - 28, 250]
        mw = map_box[2] - map_box[0] - 8  # 200
        mh = map_box[3] - map_box[1] - 24  # 88
        draw.rounded_rectangle(map_box, radius=10, fill=lcd_bg, outline=frame_line if aod else None, width=2)
        draw.rectangle([map_box[0] + 3, map_box[1] + 3, map_box[0] + 4 + mw, map_box[1] + 4 + mh], outline=sub_border, width=1)
        draw.text((map_box[0] + 8, map_box[3] - 18), "MAD UTC+1", fill=ink, font=ImageFont.truetype(FONT_EURO, 11))
        draw.text((map_box[2] - 86, map_box[3] - 18), "DOT NIGHT 24H", fill=muted, font=ImageFont.truetype(FONT_EURO, 10))

        # Lower Main LCD Panel (curved bottom corners harmonize with R=101 screen)
        draw.rounded_rectangle([28, 260, W - 28, 444], radius=34, fill=lcd_bg, outline=frame_line if aod else None, width=2)
        draw.rounded_rectangle([42, 272, 82, 294], radius=4, fill=ink if not aod else "#202420")
        draw.text((48, 276), "24H", fill=lcd_bg if not aod else "#FFFFFF", font=ImageFont.truetype(FONT_EURO, 13))
        # Date hyphens
        draw.rectangle([188, 285, 198, 287], fill=ink)
        draw.rectangle([238, 285, 248, 287], fill=ink)
        draw.line([(42, 304), (W - 42, 304)], fill=muted, width=1)

        # Bottom Telemetry Bar
        draw.line([(42, 402), (W - 42, 402)], fill=muted, width=1)
        f_slbl = ImageFont.truetype(FONT_EURO, 13)
        draw.text((52, 415), "STEPS", fill=muted, font=f_slbl)
        draw.line([(228, 408), (228, 434)], fill=muted, width=1)
        draw.text((246, 415), "BPM", fill=muted, font=f_slbl)
        heart_svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="{ink}"/></svg>'
        img.alpha_composite(render_svg(heart_svg), (344, 413))

        draw_centered_text(draw, (W // 2, 470), "ILLUMINATOR  •  WORLD TIME", ImageFont.truetype(FONT_EURO, 13), "#A0A4A0")

        img.save(os.path.join(img_dir, "bg.png"))

        # Generate ALL 24 hourly dot-matrix world maps (00h..23h Madrid CET = UTC+1)!
        for hr in range(24):
            render_dotmatrix_world_map(mw, mh, hour_madrid=float(hr) + 0.5, aod=aod).save(os.path.join(img_dir, f"map_h{hr:02d}.png"))

        # Digits & Glyphs
        for d in range(10):
            get_7seg_digit(d, 44, 80, ink, "hour_1").save(os.path.join(img_dir, f"h{d}.png"))
            get_7seg_digit(d, 32, 60, ink, "second_1").save(os.path.join(img_dir, f"s{d}.png"))
            get_7seg_digit(d, 15, 24, ink, "hour_1").save(os.path.join(img_dir, f"dt{d}.png"))
            get_7seg_digit(d, 13, 22, ink, "hour_1").save(os.path.join(img_dir, f"st{d}.png"))
            make_text_glyph(str(d), 10, 18, f_mini, ink).save(os.path.join(img_dir, f"sm{d}.png"))
            make_text_glyph(str(d), 9, 18, f_alm, ink).save(os.path.join(img_dir, f"al{d}.png"))

        get_7seg_colon(14, 80, ink).save(os.path.join(img_dir, "colon.png"))

        f_wk = ImageFont.truetype(FONT_EURO, 26)
        save_multilang_weekdays(img_dir, "w", 46, 28, f_wk, ink, MULTILANG_DAYS_2, align="center", include_extra=not aod)

        make_text_glyph("--", 36, 18, f_mini, muted).save(os.path.join(img_dir, "bt0.png"))
        make_text_glyph("BT", 36, 18, f_mini, ink).save(os.path.join(img_dir, "bt1.png"))

        if not aod:
            save_touch_btn(img_dir, "btn_alarm.png", 158, 164)
            save_touch_btn(img_dir, "btn_world.png", 208, 112)

        # Preview (10:58:36 Madrid, AL1 07:00, 100%, 22°C, BT, VI 14-11-2026, 10485 steps, 72 BPM)
        prev = img.copy()
        prev.alpha_composite(Image.open(os.path.join(img_dir, "map_h10.png")), (map_box[0] + 4, map_box[1] + 4))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "al0.png")), (74, 123))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "al7.png")), (84, 123))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "al0.png")), (108, 123))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "al0.png")), (118, 123))
        # Battery 100
        prev.alpha_composite(Image.open(os.path.join(img_dir, "sm1.png")), (230, 99))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "sm0.png")), (241, 99))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "sm0.png")), (252, 99))
        # Temp 22
        prev.alpha_composite(Image.open(os.path.join(img_dir, "sm2.png")), (294, 99))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "sm2.png")), (305, 99))
        # BT
        prev.alpha_composite(Image.open(os.path.join(img_dir, "bt1.png")), (354, 99))
        # Date VI 14-11-2026
        prev.alpha_composite(Image.open(os.path.join(img_dir, "w5.png")), (94, 270))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt1.png")), (152, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt4.png")), (169, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt1.png")), (202, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt1.png")), (219, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt2.png")), (252, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt0.png")), (269, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt2.png")), (286, 274))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "dt6.png")), (303, 274))
        # Time 10:58 36
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h1.png")), (52, 318))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h0.png")), (106, 318))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "colon.png")), (160, 318))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h5.png")), (180, 318))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "h8.png")), (234, 318))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "s3.png")), (296, 338))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "s6.png")), (334, 338))
        # Steps 10485 + BPM 72
        for i, ch in enumerate("10485"):
            prev.alpha_composite(Image.open(os.path.join(img_dir, f"st{ch}.png")), (110 + i * 15, 412))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "st7.png")), (296, 412))
        prev.alpha_composite(Image.open(os.path.join(img_dir, "st2.png")), (311, 412))

        prev_r = clip_rounded(prev, radius=SCREEN_RADIUS)
        prev_r.save(os.path.join(img_dir, "preview.png"))
        return prev_r, (mw, mh)

    prev_norm, (mw, mh) = gen_variant(norm_img, aod=False)
    prev_aod, _ = gen_variant(aod_img, aod=True)

    map_str = "|".join(f"{hr}:map_h{hr:02d}.png" for hr in range(24))
    h_str = "|".join(f"h{i}.png" for i in range(10))
    s_str = "|".join(f"s{i}.png" for i in range(10))
    dt_str = "|".join(f"dt{i}.png" for i in range(10))
    st_str = "|".join(f"st{i}.png" for i in range(10))
    sm_str = "|".join(f"sm{i}.png" for i in range(10))
    al_str = "|".join(f"al{i}.png" for i in range(10))
    w_str = "|".join(f"{i}:w{i}.png" for i in range(7))
    bt_str = "0:bt0.png|1:bt1.png"

    def make_xml(title, is_aod=False, lang="es"):
        wkl = get_lang_bitmap_list("w", lang)
        touch = "" if is_aod else """
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[alarm]_RGBA" X="28" Y="86" Width="158" Height="164" Alpha="255" Visible_Src="0" Bitmap="btn_alarm.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="btn_[worldclock]_RGBA" X="196" Y="138" Width="208" Height="112" Alpha="255" Visible_Src="0" Bitmap="btn_world.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />"""
        return f"""<?xml version="1.0" encoding="utf-16"?>
<FaceProject DeviceType="565">
  <Screen Title="{title}" Bitmap="preview.png">
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="bg" X="0" Y="0" Width="432" Height="514" Alpha="255" Visible_Src="0" Bitmap="bg.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />{touch}
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="world_map" X="200" Y="142" Width="{mw}" Height="{mh}" Alpha="255" Visible_Src="0" Index_Src="0811" DefaultIndex="10" BitmapList="{map_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="alm_h" X="74" Y="123" Width="9" Height="18" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="1" Blanking="0" Value_Src="0851" BitmapList="{al_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="alm_m" X="108" Y="123" Width="9" Height="18" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="1" Blanking="0" Value_Src="1051" BitmapList="{al_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bat" X="232" Y="99" Width="10" Height="18" Alpha="255" Visible_Src="0" Digits="3" Alignment="2" Spacing="1" Blanking="1" Value_Src="0841" BitmapList="{sm_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="temp" X="295" Y="99" Width="10" Height="18" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="1" Blanking="1" Value_Src="2031" BitmapList="{sm_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="bt" X="354" Y="99" Width="36" Height="18" Alpha="255" Visible_Src="0" Index_Src="2041" DefaultIndex="1" BitmapList="{bt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImageList" Shape="31" Name="week" X="94" Y="270" Width="46" Height="28" Alpha="255" Visible_Src="0" Index_Src="2012" DefaultIndex="5" BitmapList="{wkl}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="day" X="152" Y="274" Width="15" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="2" Blanking="0" Value_Src="1812" BitmapList="{dt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="month" X="202" Y="274" Width="15" Height="24" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="2" Blanking="0" Value_Src="1012" BitmapList="{dt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="year" X="252" Y="274" Width="15" Height="24" Alpha="255" Visible_Src="0" Digits="4" Alignment="0" Spacing="2" Blanking="0" Value_Src="0812" BitmapList="{dt_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="hour" X="62" Y="318" Width="44" Height="80" Alpha="255" Visible_Src="0" Digits="2" Alignment="2" Spacing="10" Blanking="1" Value_Src="0811" BitmapList="{h_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetImage" Shape="30" Name="colon" X="160" Y="318" Width="14" Height="80" Alpha="255" Visible_Src="0" Bitmap="colon.png" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="min" X="180" Y="318" Width="44" Height="80" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="10" Blanking="0" Value_Src="1011" BitmapList="{h_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="sec" X="296" Y="338" Width="32" Height="60" Alpha="255" Visible_Src="0" Digits="2" Alignment="0" Spacing="6" Blanking="0" Value_Src="1811" BitmapList="{s_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="steps" X="110" Y="412" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="5" Alignment="0" Spacing="2" Blanking="1" Value_Src="0821" BitmapList="{st_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
    <Widget p3:type="FaceWidgetDigitalNum" Shape="32" Name="bpm" X="296" Y="412" Width="13" Height="22" Alpha="255" Visible_Src="0" Digits="3" Alignment="0" Spacing="2" Blanking="1" Value_Src="0822" BitmapList="{st_str}" xmlns:p3="http://www.w3.org/2001/XMLSchema-instance" />
  </Screen>
</FaceProject>"""

    write_multilang_styles(norm_dir, lambda t, lg: make_xml(t, False, lg), "RW6 06 Casio World BW")
    with open(os.path.join(aod_dir, "aod.fprj"), "w", encoding="utf-16") as f:
        f.write(make_xml("RW6 06 Casio World AOD", True, "es"))

    compile_face(norm_dir, "main.fprj", "06_casio_world_time_bw.face", "167220006")
    return prev_norm, prev_aod


# ==============================================================================
# GITHUB SCREENSHOTS GENERATOR (Direct from exact compiled Normal + AOD previews)
# ==============================================================================
def generate_screenshots(results):
    print("\n=== Generating GitHub Showcase & Pair Screenshots ===")
    BG = (13, 17, 23, 255)
    f_bt = ImageFont.truetype(FONT_HELVETICA, 38)
    f_bs = ImageFont.truetype(FONT_HELVETICA, 21)
    f_t = ImageFont.truetype(FONT_HELVETICA, 22)
    f_s = ImageFont.truetype(FONT_HELVETICA, 15)
    f_pill = ImageFont.truetype(FONT_HELVETICA, 15)

    # 1. Hero Showcase (all 12 Normal faces in a sleek 2x6 banner!)
    pad = 24
    cols_h = 6
    rows_h = (len(results) + cols_h - 1) // cols_h
    row_stride = H + 92
    cw = cols_h * W + (cols_h + 1) * pad
    ch = 152 + rows_h * row_stride + 12
    hero = Image.new("RGBA", (cw, ch), BG)
    dh = ImageDraw.Draw(hero)
    dh.text((pad, 26), f"XIAOMI REDMI WATCH 6 (432 × 514 px • R=101)  •  {len(results)} CUSTOM WATCH FACES PACK", fill="#FFFFFF", font=ImageFont.truetype(FONT_HELVETICA, 50))
    dh.text((pad, 92), f"{len(results)} Independent .face Binaries (Normal + AOD)  •  Unique IDs 167220001–167220012  •  HyperOS DeviceType 565", fill="#79C0FF", font=ImageFont.truetype(FONT_HELVETICA, 27))
    for i, item in enumerate(results):
        r_i, c_i = divmod(i, cols_h)
        x = pad + c_i * (W + pad)
        y = 152 + r_i * row_stride
        dh.rounded_rectangle([x - 3, y - 3, x + W + 3, y + H + 3], radius=SCREEN_RADIUS + 3, fill="#000000", outline="#30363D", width=3)
        hero.alpha_composite(item["norm"], (x, y))
        dh.text((x + 8, y + H + 12), item["short"], fill="#FFFFFF", font=ImageFont.truetype(FONT_HELVETICA, 22))
        dh.text((x + 8, y + H + 40), item["fname"], fill="#79C0FF", font=ImageFont.truetype(FONT_HELVETICA, 17))
    hero.resize((int(cw * 0.56), int(ch * 0.56)), Image.Resampling.LANCZOS).save(os.path.join(SHOTS_DIR, "hero_showcase.png"), "PNG", optimize=True)

    # 2. Individual side-by-side Normal + AOD cards for each watchface (razor-sharp on GitHub!)
    for item in results:
        pw = 2 * W + 3 * 30
        ph = 144 + 36 + H + 30
        card = Image.new("RGBA", (pw, ph), BG)
        dc = ImageDraw.Draw(card)
        dc.text((30, 20), f"{item['title']}  —  {item['fname']}", fill="#FFFFFF", font=ImageFont.truetype(FONT_HELVETICA, 26))
        dc.text((30, 54), f"Xiaomi Redmi Watch 6 (432 × 514 px)  •  DeviceType 565  •  ID: {item['fid']}", fill="#79C0FF", font=ImageFont.truetype(FONT_HELVETICA, 17))
        dc.text((30, 80), item["sub"], fill="#8B949E", font=ImageFont.truetype(FONT_HELVETICA, 16))
        for j, (lbl, col, im) in enumerate([("NORMAL MODE", "#1F6FEB", item["norm"]), ("ALWAYS ON DISPLAY (AOD)", "#238636", item["aod"])]):
            x = 30 + j * (W + 30)
            dc.rounded_rectangle([x, 114, x + (148 if j == 0 else 224), 142], radius=8, fill=col)
            dc.text((x + 12, 120), lbl, fill="#FFFFFF", font=f_pill)
            dc.rounded_rectangle([x - 3, 152, x + W + 3, 152 + H + 6], radius=SCREEN_RADIUS + 3, fill="#000000", outline="#38404A", width=3)
            card.alpha_composite(im, (x, 155))
        card.resize((int(pw * 0.85), int(ph * 0.85)), Image.Resampling.LANCZOS).save(os.path.join(SHOTS_DIR, item["shot"]), "PNG", optimize=True)

    # 3. 3-column boards (1-3 and 4-6) for instant visual review
    def make_board(items, out_name, heading):
        cols = len(items)
        px = 32
        bw = cols * W + (cols + 1) * px
        bh = 124 + 74 + 38 + H + 34 + 38 + H + 44
        c = Image.new("RGBA", (bw, bh), BG)
        d = ImageDraw.Draw(c)
        d.text((px, 24), heading, fill="#FFFFFF", font=f_bt)
        d.text((px, 74), "Xiaomi Redmi Watch 6 (432 × 514 px)  •  Top: Normal Mode  |  Bottom: Always On Display (AOD)", fill="#79C0FF", font=f_bs)
        for i, item in enumerate(items):
            x = px + i * (W + px)
            y0 = 124
            d.rounded_rectangle([x - 4, y0, x + W + 4, y0 + 68], radius=14, fill="#161B22", outline="#30363D", width=2)
            d.text((x + 14, y0 + 10), item["title"], fill="#FFFFFF", font=f_t)
            d.text((x + 14, y0 + 38), item["fname"] + "  •  ID " + item["fid"], fill="#79C0FF", font=f_s)
            yn_lbl = y0 + 80
            d.rounded_rectangle([x, yn_lbl, x + 136, yn_lbl + 28], radius=8, fill="#1F6FEB")
            d.text((x + 14, yn_lbl + 5), "NORMAL MODE", fill="#FFFFFF", font=f_pill)
            yn = yn_lbl + 38
            d.rounded_rectangle([x - 3, yn - 3, x + W + 3, yn + H + 3], radius=SCREEN_RADIUS + 3, fill="#000000", outline="#38404A", width=3)
            c.alpha_composite(item["norm"], (x, yn))
            ya_lbl = yn + H + 28
            d.rounded_rectangle([x, ya_lbl, x + 116, ya_lbl + 28], radius=8, fill="#238636")
            d.text((x + 14, ya_lbl + 5), "AOD MODE", fill="#FFFFFF", font=f_pill)
            ya = ya_lbl + 38
            d.rounded_rectangle([x - 3, ya - 3, x + W + 3, ya + H + 3], radius=SCREEN_RADIUS + 3, fill="#000000", outline="#38404A", width=3)
            c.alpha_composite(item["aod"], (x, ya))
        c.resize((int(bw * 0.78), int(bh * 0.78)), Image.Resampling.LANCZOS).save(os.path.join(SHOTS_DIR, out_name), "PNG", optimize=True)

    make_board(results[0:3], "board_01_to_03.png", "REDMI WATCH 6 PACK — WATCH FACES #01 TO #03")
    make_board(results[3:6], "board_04_to_06.png", "REDMI WATCH 6 PACK — WATCH FACES #04 TO #06")
    make_board(results[6:9], "board_07_to_09.png", "REDMI WATCH 6 PACK — WATCH FACES #07 TO #09")
    make_board(results[9:12], "board_10_to_12.png", "REDMI WATCH 6 PACK — WATCH FACES #10 TO #12")
    print("All GitHub screenshots saved cleanly to screenshots/")


def main():
    import pack2_builders

    helpers = {
        "prep_work_dirs": prep_work_dirs,
        "compile_face": compile_face,
        "clip_rounded": clip_rounded,
        "draw_centered_text": draw_centered_text,
        "make_text_glyph": make_text_glyph,
        "save_multilang_weekdays": save_multilang_weekdays,
        "get_lang_bitmap_list": get_lang_bitmap_list,
        "write_multilang_styles": write_multilang_styles,
        "MULTILANG_DAYS_2": MULTILANG_DAYS_2,
    }

    p1n, p1a = build_watch_01()
    p2n, p2a = build_watch_02()
    p3n, p3a = build_watch_03()
    p4n, p4a = build_watch_04()
    p5n, p5a = build_watch_05()
    p6n, p6a = build_watch_06()
    p7n, p7a = pack2_builders.build_watch_07(helpers)
    p8n, p8a = pack2_builders.build_watch_08(helpers)
    p9n, p9a = pack2_builders.build_watch_09(helpers)
    p10n, p10a = pack2_builders.build_watch_10(helpers)
    p11n, p11a = pack2_builders.build_watch_11(helpers)
    p12n, p12a = pack2_builders.build_watch_12(helpers)

    results = [
        {"title": "#01 Analog Luminous", "short": "#01 Analog Luminous", "fname": "01_analog_luminous.face", "fid": "167220001", "sub": "Circular dial • 12 triangle & 3/6/9 pills • Battery % green / red <10% • No sec in AOD", "shot": "wf_01_analog_luminous.png", "norm": p1n, "aod": p1a},
        {"title": "#02 Casio F-91W Full", "short": "#02 Casio F-91W Full", "fname": "02_casio_f91w_fullscreen.face", "fid": "167220002", "sub": "Edge-to-edge R=101 Casio bezel • 0–100% battery • Touch shortcuts", "shot": "wf_02_casio_f91w_fullscreen.png", "norm": p2n, "aod": p2a},
        {"title": "#03 BIOS Setup Utility", "short": "#03 BIOS Setup", "fname": "03_bios_setup_utility.face", "fid": "167220003", "sub": "Celsius (°C) • 4 touch zones (Apps/Settings/Flashlight/Alarm) • Green/Yellow AOD", "shot": "wf_03_bios_setup_utility.png", "norm": p3n, "aod": p3a},
        {"title": "#04 Code Editor JSON", "short": "#04 Code JSON", "fname": "04_code_editor_json.face", "fid": "167220004", "sub": "Compact full-left tab • Live telemetry + sleep score • Pure black AMOLED AOD", "shot": "wf_04_code_editor_json.png", "norm": p4n, "aod": p4a},
        {"title": "#05 Apple Minimal HD", "short": "#05 Apple HD", "fname": "05_apple_minimal_hd.face", "fid": "167220005", "sub": "HD vector Apple logo • SF Pro Bold • Red battery % shown ONLY <10%", "shot": "wf_05_apple_minimal_hd.png", "norm": p5n, "aod": p5a},
        {"title": "#06 Casio World B&W", "short": "#06 Casio World", "fname": "06_casio_world_time_bw.face", "fid": "167220006", "sub": "24h Madrid UTC+1 dot-matrix night map • Alarms • Date/Bat/Steps/BPM", "shot": "wf_06_casio_world_time_bw.png", "norm": p6n, "aod": p6a},
        {"title": "#07 Audi TT Tachometer", "short": "#07 Audi TT", "fname": "07_audi_tt_tachometer.face", "fid": "167220007", "sub": "Red hour/min & white sweep sec • TT + Battery % + Date (dd-mm-yyyy)", "shot": "wf_07_audi_tt_tachometer.png", "norm": p7n, "aod": p7a},
        {"title": "#08 HAL 9000", "short": "#08 HAL 9000", "fname": "08_hal_9000.face", "fid": "167220008", "sub": "24h day/night red eye • AOD [HAL][HHMM] -> Awake intense eye + [HAL][9000]", "shot": "wf_08_hal_9000.png", "norm": p8n, "aod": p8a},
        {"title": "#09 Energy Star BIOS", "short": "#09 Energy Star", "fname": "09_energy_star_bios.face", "fid": "167220009", "sub": "Award Energy Star logo top-right • Compact AOD -> Full live BIOS POST awake", "shot": "wf_09_energy_star_bios.png", "norm": p9n, "aod": p9a},
        {"title": "#10 AMI BIOS", "short": "#10 AMI BIOS", "fname": "10_ami_bios.face", "fid": "167220010", "sub": "Official American Megatrends logo top-left • Compact AOD -> Full AMI POST awake", "shot": "wf_10_ami_bios.png", "norm": p10n, "aod": p10a},
        {"title": "#11 Terminator / Cyberdyne", "short": "#11 Terminator", "fname": "11_terminator_cyberdyne.face", "fid": "167220011", "sub": "Terminator Real NFI font • AOD half-T800 + T800 -> Awake full + Cyberdyne", "shot": "wf_11_terminator_cyberdyne.png", "norm": p11n, "aod": p11a},
        {"title": "#12 Aperture Laboratories", "short": "#12 Aperture Labs", "fname": "12_aperture_laboratories.face", "fid": "167220012", "sub": "Portal Blue/Orange rhomboid perimeter rings • AOD logo -> Awake Test Subject", "shot": "wf_12_aperture_laboratories.png", "norm": p12n, "aod": p12a},
    ]
    generate_screenshots(results)
    print("\nALL 12 WATCH FACES COMPILED AND VERIFIED SUCCESSFULLY!")


if __name__ == "__main__":
    main()

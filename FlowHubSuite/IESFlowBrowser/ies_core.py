# -*- coding: utf-8 -*-
"""
IES Flow Browser - Core Photometric Engine
Dual Preview:
1. Render 3D (Studio Wall Wash identical to iesguide.jpg catalog)
2. Polar Candela Curve (Beam angle spread)
"""

import os
import re
import math

try:
    from PIL import Image, ImageDraw, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def parse_ies_file(filepath):
    if not os.path.exists(filepath):
        return None

    try:
        with open(filepath, 'r', encoding='latin-1', errors='ignore') as f:
            lines = [line.strip() for line in f if line.strip()]

        metadata = {
            "manufacturer": "",
            "luminaire": "",
            "lamp": "",
            "lumcat": "",
            "filename": os.path.basename(filepath),
            "filepath": filepath
        }

        tilt_idx = -1
        for i, line in enumerate(lines):
            upper = line.upper()
            if upper.startswith('[MANUFAC]'):
                metadata["manufacturer"] = line[9:].strip()
            elif upper.startswith('[LUMINAIRE]'):
                metadata["luminaire"] = line[11:].strip()
            elif upper.startswith('[LAMP]'):
                metadata["lamp"] = line[6:].strip()
            elif upper.startswith('[LUMCAT]'):
                metadata["lumcat"] = line[8:].strip()
            elif line.startswith('TILT='):
                tilt_idx = i
                break

        if tilt_idx == -1:
            return None

        tokens = []
        for line in lines[tilt_idx + 1:]:
            tokens.extend(line.split())

        if len(tokens) < 13:
            return None

        num_lamps = int(float(tokens[0]))
        lumens_per_lamp = float(tokens[1])
        multiplier = float(tokens[2])
        num_v = int(float(tokens[3]))
        num_h = int(float(tokens[4]))

        idx = 10 + 3
        if idx + num_v + num_h > len(tokens):
            return None

        v_angles = [float(x) for x in tokens[idx:idx + num_v]]
        idx += num_v
        h_angles = [float(x) for x in tokens[idx:idx + num_h]]
        idx += num_h

        candela = []
        for h in range(num_h):
            if idx + num_v <= len(tokens):
                c_row = [float(x) * multiplier for x in tokens[idx:idx + num_v]]
                candela.append(c_row)
                idx += num_v
            else:
                break

        if not candela or not v_angles:
            return None

        actual_h = len(candela)
        avg_candela = [0.0] * num_v
        for h in range(actual_h):
            for v in range(min(num_v, len(candela[h]))):
                avg_candela[v] += candela[h][v]

        for v in range(num_v):
            avg_candela[v] /= max(1, actual_h)

        max_candela = max(avg_candela) if avg_candela else 1.0

        return {
            "metadata": metadata,
            "num_lamps": num_lamps,
            "lumens": lumens_per_lamp,
            "v_angles": v_angles,
            "h_angles": h_angles,
            "avg_candela": avg_candela,
            "max_candela": max_candela,
            "multiplier": multiplier
        }
    except Exception:
        return None


def extract_guide_crop(ies_number, guide_jpg_path):
    if not os.path.exists(guide_jpg_path) or not HAS_PIL:
        return None
    try:
        idx = ies_number - 1
        if not (0 <= idx < 30):
            return None

        guide = Image.open(guide_jpg_path)
        W, H = guide.size
        r = idx // 10
        c = idx % 10

        x0 = int(c * W / 10.0)
        x1 = int((c + 1) * W / 10.0)

        if r == 0:
            y0, y1 = 0, int(H * 0.328)
        elif r == 1:
            y0, y1 = int(H * 0.334), int(H * 0.660)
        else:
            y0, y1 = int(H * 0.668), H

        crop = guide.crop((x0, y0, x1, y1))
        return crop
    except Exception:
        return None


def simulate_render_wall_wash(ies_data, size=(136, 170)):
    if not HAS_PIL or not ies_data:
        return None

    W, H = size
    img = Image.new('L', (W, H), 26)
    v_angles = ies_data['v_angles']
    avg_candela = ies_data['avg_candela']
    max_c = ies_data['max_candela']
    if max_c <= 0:
        max_c = 1.0

    def get_candela(angle_deg):
        if angle_deg <= v_angles[0]:
            return avg_candela[0]
        if angle_deg >= v_angles[-1]:
            return avg_candela[-1]
        for i in range(len(v_angles) - 1):
            if v_angles[i] <= angle_deg <= v_angles[i + 1]:
                t = (angle_deg - v_angles[i]) / (v_angles[i + 1] - v_angles[i])
                return avg_candela[i] + t * (avg_candela[i + 1] - avg_candela[i])
        return 0.0

    light_x = W / 2.0
    light_y = 12.0
    d_wall = 12.0

    pixels = img.load()
    raw_vals = []
    for y in range(H):
        dy = max(0.1, y - light_y)
        row = []
        for x in range(W):
            dx = x - light_x
            dist_sq = dx * dx + dy * dy + d_wall * d_wall
            dist = math.sqrt(dist_sq)

            cos_nadir = dy / dist
            ang_deg = math.degrees(math.acos(max(-1.0, min(1.0, cos_nadir))))
            cd = get_candela(ang_deg)

            cos_inc = d_wall / dist
            illum = (cd / dist_sq) * cos_inc
            row.append(illum)
        raw_vals.append(row)

    all_illums = [v for r in raw_vals for v in r]
    all_illums.sort()
    norm_max = all_illums[int(len(all_illums) * 0.98)]
    if norm_max <= 0:
        norm_max = 1.0

    for y in range(H):
        for x in range(W):
            norm_val = raw_vals[y][x] / norm_max
            byte_val = int(24 + min(231, 231 * (norm_val ** 0.52)))
            pixels[x, y] = byte_val

    img = img.filter(ImageFilter.GaussianBlur(radius=0.9))
    return img


def generate_ies_render_preview(ies_filepath, output_png_path, guide_jpg_path=None, size=(136, 170)):
    os.makedirs(os.path.dirname(os.path.abspath(output_png_path)), exist_ok=True)

    fname = os.path.basename(ies_filepath)
    m = re.search(r'(\d+)', fname)
    if m and guide_jpg_path and os.path.exists(guide_jpg_path):
        num = int(m.group(1))
        if 1 <= num <= 30:
            crop = extract_guide_crop(num, guide_jpg_path)
            if crop:
                resample = getattr(Image, 'Resampling', Image).LANCZOS if hasattr(getattr(Image, 'Resampling', Image), 'LANCZOS') else Image.ANTIALIAS
                resized = crop.resize(size, resample)
                resized.save(output_png_path)
                return output_png_path

    parsed = parse_ies_file(ies_filepath)
    if parsed:
        sim_img = simulate_render_wall_wash(parsed, size=size)
        if sim_img:
            sim_img.save(output_png_path)
            return output_png_path

    return None


def generate_ies_curve_preview(ies_data_or_path, output_png_path, size=(136, 170)):
    if isinstance(ies_data_or_path, str):
        ies_data = parse_ies_file(ies_data_or_path)
    else:
        ies_data = ies_data_or_path

    os.makedirs(os.path.dirname(os.path.abspath(output_png_path)), exist_ok=True)
    width, height = size

    if HAS_PIL:
        img = Image.new('RGBA', (width, height), (26, 27, 30, 255))
        draw = ImageDraw.Draw(img)

        if not ies_data:
            img.save(output_png_path)
            return output_png_path

        v_angles = ies_data["v_angles"]
        avg_candela = ies_data["avg_candela"]
        max_c = ies_data["max_candela"] if ies_data["max_candela"] > 0 else 1.0

        cx = width // 2
        cy = 18
        plot_h = height - 28

        for r_ratio in [0.33, 0.66, 1.0]:
            r_px = int((plot_h - 10) * r_ratio)
            draw.arc([cx - r_px, cy - r_px, cx + r_px, cy + r_px], start=0, end=180, fill=(40, 43, 48))

        draw.line([(cx, cy), (cx, cy + plot_h - 5)], fill=(45, 50, 58), width=1)
        draw.line([(12, cy), (width - 12, cy)], fill=(40, 43, 48), width=1)

        pts_right = []
        for ang, cd in zip(v_angles, avg_candela):
            norm_r = (cd / max_c) * (plot_h - 12)
            rad = math.radians(ang)
            x = cx + norm_r * math.sin(rad)
            y = cy + norm_r * math.cos(rad)
            pts_right.append((x, y))

        pts_left = [(2 * cx - x, y) for (x, y) in pts_right]
        pts_left.reverse()
        poly = [(cx, cy)] + pts_left + pts_right + [(cx, cy)]

        if len(poly) > 3:
            draw.polygon(poly, fill=(255, 175, 45, 52))
            draw.line(pts_left, fill=(255, 195, 75, 235), width=2)
            draw.line(pts_right, fill=(255, 195, 75, 235), width=2)

        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 240, 180, 255))
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 255, 255, 255))
        draw.rectangle([0, 0, width - 1, height - 1], outline=(42, 45, 50), width=1)

        img.save(output_png_path)
        return output_png_path

    return None

# -*- coding: utf-8 -*-
"""
Generate multi-resolution icons for Smart Merge Pro in 3ds Max:
- .png (with transparency)
- _xxa.png (alpha mask)
- _xxi.png (color icon)
- _xxa.bmp, _xxi.bmp
For sizes: 16, 24, 30, 32, 36, 48, 64, 128
"""

import os
from PIL import Image, ImageDraw

ASSETS_DIR = r"c:\Users\Nick\Documents\Antigravity\Scripts\SmartMerge\assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

SIZES = [16, 20, 24, 28, 30, 32, 36, 48, 64, 128]

def draw_smart_merge_icon(size):
    # Canvas RGBA
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Color palette
    # Modern emerald / cyan tech gradient feel: #00E676 & #00B0FF, layers #FFD54F
    accent_green = (0, 230, 118, 255)
    accent_cyan = (0, 176, 255, 255)
    layer_line = (240, 240, 245, 240)
    layer_fill = (45, 52, 64, 230)
    arrow_color = (0, 230, 118, 255)

    scale = size / 32.0

    # Draw 2 stacked perspective layer planes (representing Layers)
    # Layer 1 (bottom)
    pts_l1 = [
        (6 * scale, 19 * scale),
        (20 * scale, 19 * scale),
        (26 * scale, 24 * scale),
        (12 * scale, 24 * scale)
    ]
    draw.polygon(pts_l1, fill=(35, 42, 54, 220), outline=(100, 115, 140, 255))

    # Layer 2 (top/middle)
    pts_l2 = [
        (6 * scale, 13 * scale),
        (20 * scale, 13 * scale),
        (26 * scale, 18 * scale),
        (12 * scale, 18 * scale)
    ]
    draw.polygon(pts_l2, fill=(48, 58, 76, 230), outline=accent_cyan)

    # Downward Merge Arrow pointing precisely into the selected layer
    # Stem
    x_c = 16 * scale
    stem_w = max(2 * scale, 2)
    draw.line([(x_c, 3 * scale), (x_c, 11 * scale)], fill=accent_green, width=int(round(stem_w)))

    # Arrow head
    head_size = 4 * scale
    head_pts = [
        (x_c - head_size, 10 * scale),
        (x_c + head_size, 10 * scale),
        (x_c, 15 * scale)
    ]
    draw.polygon(head_pts, fill=accent_green)

    # Highlight dot (smart selection)
    dot_r = max(1.5 * scale, 1.5)
    draw.ellipse([(21 * scale - dot_r, 15.5 * scale - dot_r), (21 * scale + dot_r, 15.5 * scale + dot_r)], fill=(255, 215, 64, 255))

    return img


for s in SIZES:
    icon = draw_smart_merge_icon(s)
    # Save standard png
    png_path = os.path.join(ASSETS_DIR, f"smart_merge_icon_{s}.png")
    icon.save(png_path)

    # Save 3ds Max CUI standard formats
    # IconName_XXi.png & IconName_XXa.png
    # Alpha mask (white = visible, black = transparent)
    alpha = icon.split()[3]
    mask = Image.new("L", (s, s), 0)
    mask.paste(alpha, (0, 0))

    # White alpha mask
    mask_rgb = Image.merge("RGB", (mask, mask, mask))

    # Color on dark background for bmp / i-file
    color_bg = Image.new("RGB", (s, s), (34, 34, 34))
    color_bg.paste(icon, (0, 0), icon)

    # Save files
    cui_name = "Smart_Merge"
    
    icon.save(os.path.join(ASSETS_DIR, f"{cui_name}_{s}i.png"))
    mask_rgb.save(os.path.join(ASSETS_DIR, f"{cui_name}_{s}a.png"))

    color_bg.save(os.path.join(ASSETS_DIR, f"{cui_name}_{s}i.bmp"))
    mask_rgb.save(os.path.join(ASSETS_DIR, f"{cui_name}_{s}a.bmp"))

# Main icon 128x128
main_icon = draw_smart_merge_icon(128)
main_icon.save(os.path.join(ASSETS_DIR, "Smart_Merge.png"))
print("Icons generated successfully!")

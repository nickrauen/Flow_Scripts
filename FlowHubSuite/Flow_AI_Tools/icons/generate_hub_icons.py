import os
from PIL import Image, ImageDraw
import numpy as np

ICONS_DIR = r"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\icons"
USER_ICONS_DIR = os.path.expandvars(r"%LOCALAPPDATA%\Autodesk\3dsMax\2024 - 64bit\ENU\usericons")
FLOW_WHITE_256 = r"c:\Users\Nick\Documents\Antigravity\Flow_Scripts\approved_white_suite\flow_hub_white_256.png"

os.makedirs(ICONS_DIR, exist_ok=True)
os.makedirs(USER_ICONS_DIR, exist_ok=True)

SIZES = [16, 20, 24, 28, 30, 32, 36, 48, 64, 128]


def _extract_flow_f():
    src = Image.open(FLOW_WHITE_256).convert("RGBA")
    arr = np.array(src).astype(np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    f_alpha = np.clip((200.0 - lum) / (200.0 - 30.0), 0.0, 1.0) * (arr[:, :, 3] / 255.0)
    f_alpha[:26, :] = 0
    f_alpha[-26:, :] = 0
    f_alpha[:, :26] = 0
    f_alpha[:, -26:] = 0
    mask = Image.fromarray((f_alpha * 255.0).astype(np.uint8), mode="L")
    return mask.crop(mask.getbbox())


def draw_hub_icon(size, f_crop):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pad = max(1, round(size * 0.03))
    r = max(2, round(size * 0.22))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([pad, pad, size - 1 - pad, size - 1 - pad], radius=r, fill=(63, 184, 175, 255))

    f_h = max(4, round(size * 0.58))
    f_w = max(4, round(f_h * (f_crop.width / f_crop.height)))
    f_resized = f_crop.resize((f_w, f_h), Image.Resampling.LANCZOS)
    white_f = Image.new("RGBA", (f_w, f_h), (255, 255, 255, 255))
    img.paste(white_f, (round(size * 0.16), round(size * 0.26)), f_resized)

    cx, cy = size * 0.76, size * 0.23
    outer, inner = size * 0.13, size * 0.13 * 0.28
    pts = [
        (cx, cy - outer), (cx + inner, cy - inner), (cx + outer, cy), (cx + inner, cy + inner),
        (cx, cy + outer), (cx - inner, cy + inner), (cx - outer, cy), (cx - inner, cy - inner),
    ]
    draw.polygon(pts, fill=(255, 255, 255, 255))
    return img


def export_all():
    f_crop = _extract_flow_f()
    master = draw_hub_icon(256, f_crop)
    base_name = "Flow_AI_Tools"
    for d in [ICONS_DIR, USER_ICONS_DIR]:
        master.resize((64, 64), Image.Resampling.LANCZOS).save(os.path.join(d, f"{base_name}.png"))
    for s in SIZES:
        img = master.resize((s, s), Image.Resampling.LANCZOS)
        alpha = img.split()[3]
        mask = Image.new("RGB", (s, s), (0, 0, 0))
        mask.paste(Image.new("RGB", (s, s), (255, 255, 255)), (0, 0), alpha)
        rgb = Image.new("RGB", (s, s), (45, 45, 45))
        rgb.paste(img, (0, 0), alpha)
        for d in [ICONS_DIR, USER_ICONS_DIR]:
            img.save(os.path.join(d, f"{base_name}_{s}.png"))
            rgb.save(os.path.join(d, f"{base_name}_{s}i.png"))
            mask.save(os.path.join(d, f"{base_name}_{s}a.png"))
            rgb.save(os.path.join(d, f"{base_name}_{s}i.bmp"))
            mask.save(os.path.join(d, f"{base_name}_{s}a.bmp"))
    print(f"Generated icons for {base_name} in {len(SIZES)} sizes.")


if __name__ == "__main__":
    export_all()

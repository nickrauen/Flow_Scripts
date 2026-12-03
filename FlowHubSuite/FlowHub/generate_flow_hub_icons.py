# -*- coding: utf-8 -*-
"""
Generate complete 3ds Max Toolbar Icon set for Flow Hub
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICONS_DIR = os.path.join(BASE_DIR, "icons")
USERICONS_DIR = os.path.expandvars(r"%LOCALAPPDATA%\Autodesk\3dsMax\2024 - 64bit\ENU\usericons")

os.makedirs(ICONS_DIR, exist_ok=True)
os.makedirs(USERICONS_DIR, exist_ok=True)

# 1. Cria a imagem mestre em 512x512
size = 512
img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Fundo arredondado dark
pad = 24
draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=110, fill=(24, 28, 38, 255), outline=(0, 210, 255, 230), width=18)

# Sombra/glow interno sutil
glow_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
glow_draw = ImageDraw.Draw(glow_img)
glow_draw.rounded_rectangle([pad + 6, pad + 6, size - pad - 6, size - pad - 6], radius=104, outline=(0, 210, 255, 120), width=8)
glow_img = glow_img.filter(ImageFilter.GaussianBlur(6))
img = Image.alpha_composite(img, glow_img)
draw = ImageDraw.Draw(img)

# Desenha o 'F' Estilizado (Flow Monogram)
# Haste vertical
draw.rounded_rectangle([150, 120, 195, 392], radius=18, fill=(255, 255, 255, 255))

# Barra superior ciano
draw.rounded_rectangle([150, 120, 360, 175], radius=18, fill=(0, 210, 255, 255))

# Barra central ciano
draw.rounded_rectangle([150, 230, 290, 280], radius=16, fill=(0, 210, 255, 255))

# Ponto de energia neon no topo
draw.ellipse([342, 128, 382, 168], fill=(255, 255, 255, 255), outline=(0, 210, 255, 255), width=4)

# Salva mestre 256
master_256 = img.resize((256, 256), Image.Resampling.LANCZOS)
master_256.save(os.path.join(ICONS_DIR, "FlowHub_256.png"))

# Gera todas as resoluções necessárias para a Toolbar do 3ds Max
sizes = [16, 20, 24, 28, 30, 32, 36, 40, 48, 64, 128]

for sz in sizes:
    resized = img.resize((sz, sz), Image.Resampling.LANCZOS)

    # Imagem base
    bg_dark = Image.new("RGB", (sz, sz), (45, 45, 45))
    bg_dark.paste(resized, mask=resized.split()[3])

    # Máscara Alpha (branco onde tem ícone, preto onde é transparente)
    alpha_mask = resized.split()[3]
    alpha_rgb = Image.merge("RGB", (alpha_mask, alpha_mask, alpha_mask))

    for target in [ICONS_DIR, USERICONS_DIR]:
        # PNG direto
        resized.save(os.path.join(target, f"FlowHub_{sz}.png"))
        # Imagem com fundo para Max
        bg_dark.save(os.path.join(target, f"FlowHub_{sz}i.png"))
        bg_dark.save(os.path.join(target, f"FlowHub_{sz}i.bmp"))
        # Máscara
        alpha_rgb.save(os.path.join(target, f"FlowHub_{sz}a.png"))
        alpha_rgb.save(os.path.join(target, f"FlowHub_{sz}a.bmp"))

# Salva também a imagem raiz FlowHub.png
master_64 = img.resize((64, 64), Image.Resampling.LANCZOS)
master_64.save(os.path.join(ICONS_DIR, "FlowHub.png"))
master_64.save(os.path.join(USERICONS_DIR, "FlowHub.png"))

print(f"Icons generated successfully in {ICONS_DIR} and {USERICONS_DIR}!")

import os
from PySide2 import QtGui, QtCore, QtSvg

PKG_DIR = r"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package"
ICONS_DIR = os.path.join(PKG_DIR, "icons")
BUTTONS_DIR = os.path.join(ICONS_DIR, "buttons_flat")

ENU_PKG_DIR = r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools"
ENU_BUTTONS_DIR = os.path.join(ENU_PKG_DIR, "icons", "buttons_flat")

ICONS_DEF = {
    # 1. Gerar Floor (Floor Generator com Raio de Geração)
    "btn_generate_floor": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <!-- Pranchas de Piso em Traço Branco -->
  <rect x="3" y="4" width="18" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <rect x="3" y="14" width="8.5" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <rect x="12.5" y="14" width="8.5" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <!-- Raio de Geração em Teal #3FB8AF -->
  <path d="M 13 2.5 L 7.5 11 L 11.5 11 L 10.5 19.5 L 16.5 10.5 L 12.5 10.5 Z" fill="#3FB8AF" stroke="#FFFFFF" stroke-width="0.8"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="4" width="18" height="6" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <rect x="3" y="14" width="8.5" height="6" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <rect x="12.5" y="14" width="8.5" height="6" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <path d="M 13 2.5 L 7.5 11 L 11.5 11 L 10.5 19.5 L 16.5 10.5 L 12.5 10.5 Z" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="4" width="18" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <rect x="3" y="14" width="8.5" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <rect x="12.5" y="14" width="8.5" height="6" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 13 2.5 L 7.5 11 L 11.5 11 L 10.5 19.5 L 16.5 10.5 L 12.5 10.5 Z" fill="#FFFFFF"/>
</svg>'''
    },

    # 2. Aplicar Multi-Sub (4 Slots / Amostras de Materiais em Grid)
    "btn_create_multisub": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <!-- Slot 1: Branco -->
  <rect x="3" y="3" width="8" height="8" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="7" cy="7" r="1.5" fill="#FFFFFF"/>
  <!-- Slot 2: Teal Sólido #3FB8AF -->
  <rect x="13" y="3" width="8" height="8" rx="1.5" fill="#3FB8AF" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="17" cy="7" r="1.5" fill="#FFFFFF"/>
  <!-- Slot 3: Teal Traço #3FB8AF -->
  <rect x="3" y="13" width="8" height="8" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="7" cy="17" r="1.5" fill="#3FB8AF"/>
  <!-- Slot 4: Branco -->
  <rect x="13" y="13" width="8" height="8" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="17" cy="17" r="1.5" fill="#FFFFFF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="3" width="8" height="8" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="7" cy="7" r="1.5" fill="#3FB8AF"/>
  <rect x="13" y="3" width="8" height="8" rx="1.5" fill="#3FB8AF" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="17" cy="7" r="1.5" fill="#141418"/>
  <rect x="3" y="13" width="8" height="8" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="7" cy="17" r="1.5" fill="#3FB8AF"/>
  <rect x="13" y="13" width="8" height="8" rx="1.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="17" cy="17" r="1.5" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="3" width="8" height="8" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="7" cy="7" r="1.5" fill="#FFFFFF"/>
  <rect x="13" y="3" width="8" height="8" rx="1.5" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="17" cy="7" r="1.5" fill="#141418"/>
  <rect x="3" y="13" width="8" height="8" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="7" cy="17" r="1.5" fill="#FFFFFF"/>
  <rect x="13" y="13" width="8" height="8" rx="1.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="17" cy="17" r="1.5" fill="#FFFFFF"/>
</svg>'''
    },

    # 3. Viewport Shader (Nitrous - Esfera 3D + Raio de Performance)
    "btn_viewport_shader": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <!-- Esfera Shader Ball em Traço Branco -->
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <!-- Linha de Contorno de Malha / Viewport Wire -->
  <path d="M 12 3.5 C 8 7 8 17 12 20.5" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <!-- Raio Nitrous em Teal #3FB8AF com contorno sutil -->
  <path d="M 13.5 3.5 L 7 12.5 L 11.5 12.5 L 10.5 20.5 L 17 11.5 L 12.5 11.5 Z" fill="#3FB8AF"/>
  <!-- Ponto de Brilho Especular em Branco -->
  <circle cx="8" cy="8" r="1.2" fill="#FFFFFF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <path d="M 12 3.5 C 8 7 8 17 12 20.5" stroke="#3FB8AF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <path d="M 13.5 3.5 L 7 12.5 L 11.5 12.5 L 10.5 20.5 L 17 11.5 L 12.5 11.5 Z" fill="#3FB8AF"/>
  <circle cx="8" cy="8" r="1.2" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 12 3.5 C 8 7 8 17 12 20.5" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <path d="M 13.5 3.5 L 7 12.5 L 11.5 12.5 L 10.5 20.5 L 17 11.5 L 12.5 11.5 Z" fill="#FFFFFF"/>
  <circle cx="8" cy="8" r="1.2" fill="#FFFFFF"/>
</svg>'''
    },

    # 4. Restaurar Material Original (Seta Circular + Esfera Central)
    "btn_restore_material": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 4.5 11 A 7.5 7.5 0 1 1 6.8 17.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 4.5 6 L 4.5 11 L 9.5 11" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Esfera de Material Restabelecido em Teal #3FB8AF -->
  <circle cx="12" cy="12" r="3.8" fill="#3FB8AF"/>
  <circle cx="13.5" cy="10.5" r="1.2" fill="#FFFFFF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 4.5 11 A 7.5 7.5 0 1 1 6.8 17.5" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 4.5 6 L 4.5 11 L 9.5 11" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="3.8" fill="#3FB8AF"/>
  <circle cx="13.5" cy="10.5" r="1.2" fill="#FFFFFF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 4.5 11 A 7.5 7.5 0 1 1 6.8 17.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 4.5 6 L 4.5 11 L 9.5 11" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="3.8" fill="#FFFFFF"/>
  <circle cx="13.5" cy="10.5" r="1.2" fill="#FFFFFF"/>
</svg>'''
    },

    # 5. Seed (Dado Flat Dual-Tone)
    "btn_floor_seed": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3.5" width="17" height="17" rx="3.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.6" fill="#3FB8AF"/>
  <circle cx="7.5" cy="7.5" r="1.4" fill="#FFFFFF"/>
  <circle cx="16.5" cy="16.5" r="1.4" fill="#FFFFFF"/>
  <circle cx="16.5" cy="7.5" r="1.4" fill="#3FB8AF"/>
  <circle cx="7.5" cy="16.5" r="1.4" fill="#3FB8AF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3.5" width="17" height="17" rx="3.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.6" fill="#3FB8AF"/>
  <circle cx="7.5" cy="7.5" r="1.4" fill="#3FB8AF"/>
  <circle cx="16.5" cy="16.5" r="1.4" fill="#3FB8AF"/>
  <circle cx="16.5" cy="7.5" r="1.4" fill="#3FB8AF"/>
  <circle cx="7.5" cy="16.5" r="1.4" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3.5" width="17" height="17" rx="3.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.6" fill="#FFFFFF"/>
  <circle cx="7.5" cy="7.5" r="1.4" fill="#FFFFFF"/>
  <circle cx="16.5" cy="16.5" r="1.4" fill="#FFFFFF"/>
  <circle cx="16.5" cy="7.5" r="1.4" fill="#FFFFFF"/>
  <circle cx="7.5" cy="16.5" r="1.4" fill="#FFFFFF"/>
</svg>'''
    },

    # 6. Modo Viewport
    "btn_mode_viewport": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="4" width="18" height="13" rx="2" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 8 20 L 16 20" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 12 17 L 12 20" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="12" cy="10.5" r="3" fill="#3FB8AF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="4" width="18" height="13" rx="2" stroke="#3FB8AF" stroke-width="1.8"/>
  <path d="M 8 20 L 16 20" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 12 17 L 12 20" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="12" cy="10.5" r="3" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="4" width="18" height="13" rx="2" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 8 20 L 16 20" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M 12 17 L 12 20" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="12" cy="10.5" r="3" fill="#FFFFFF"/>
</svg>'''
    },

    # 7. Modo Render
    "btn_mode_render": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 7 12 C 7 9 17 9 17 12 C 17 15 7 15 7 12 Z" stroke="#FFFFFF" stroke-width="1.2"/>
  <circle cx="12" cy="12" r="3.5" fill="#3FB8AF"/>
  <path d="M 12 3.5 L 12 6" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#3FB8AF" stroke-width="1.8"/>
  <path d="M 7 12 C 7 9 17 9 17 12 C 17 15 7 15 7 12 Z" stroke="#3FB8AF" stroke-width="1.2"/>
  <circle cx="12" cy="12" r="3.5" fill="#3FB8AF"/>
  <path d="M 12 3.5 L 12 6" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.8"/>
  <path d="M 7 12 C 7 9 17 9 17 12 C 17 15 7 15 7 12 Z" stroke="#FFFFFF" stroke-width="1.2"/>
  <circle cx="12" cy="12" r="3.5" fill="#FFFFFF"/>
  <path d="M 12 3.5 L 12 6" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
</svg>'''
    }
}

def render_svg_to_png(svg_content, out_png_path, size):
    renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_content.encode("utf-8")))
    img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32_Premultiplied)
    img.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(img)
    renderer.render(painter)
    painter.end()
    os.makedirs(os.path.dirname(out_png_path), exist_ok=True)
    img.save(out_png_path)

def generate_all():
    targets = [BUTTONS_DIR, ENU_BUTTONS_DIR]
    for bdir in targets:
        for name, styles in ICONS_DEF.items():
            for style_name, svg_code in styles.items():
                svg_folder = os.path.join(bdir, style_name)
                os.makedirs(svg_folder, exist_ok=True)
                svg_path = os.path.join(svg_folder, f"{name}.svg")
                with open(svg_path, "w", encoding="utf-8") as f:
                    f.write(svg_code)
                
                png_folder_name = f"png_{style_name}"
                png_folder = os.path.join(bdir, png_folder_name)
                os.makedirs(png_folder, exist_ok=True)
                
                for sz in [24, 32, 64]:
                    png_path = os.path.join(png_folder, f"{name}_{sz}.png")
                    render_svg_to_png(svg_code, png_path, sz)
                png_base = os.path.join(png_folder, f"{name}.png")
                render_svg_to_png(svg_code, png_base, 24)
                print(f"Generated {name} [{style_name}] in {bdir}")

if __name__ == "__main__":
    generate_all()

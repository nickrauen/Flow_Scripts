import os
from PySide2 import QtGui, QtCore, QtSvg

DEST_DIRS = [
    r"C:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons\buttons_flat",
    r"G:\Meu Drive\Flow_Script\Flow_AI_Tools_Package\icons\buttons_flat"
]

ICONS_DEF = {
    "btn_pick_face": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="12,3 20,7.5 12,12 4,7.5" fill="#3FB8AF" fill-opacity="0.25" stroke="#3FB8AF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="4,7.5 12,12 12,20.5 4,16" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="12,12 20,7.5 20,16 12,20.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="7.5" r="1.5" fill="#FFFFFF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="12,3 20,7.5 12,12 4,7.5" fill="#3FB8AF" fill-opacity="0.3" stroke="#3FB8AF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="4,7.5 12,12 12,20.5 4,16" stroke="#3FB8AF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="12,12 20,7.5 20,16 12,20.5" stroke="#3FB8AF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="7.5" r="1.5" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="12,3 20,7.5 12,12 4,7.5" fill="#FFFFFF" fill-opacity="0.25" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="4,7.5 12,12 12,20.5 4,16" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <polygon points="12,12 20,7.5 20,16 12,20.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="7.5" r="1.5" fill="#FFFFFF"/>
</svg>'''
    },

    "btn_catalog_people": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="2.5" y="3" width="19" height="18" rx="2.5" stroke="#FFFFFF" stroke-width="1.6"/>
  <circle cx="8" cy="8.5" r="1.8" fill="#FFFFFF"/>
  <path d="M 5 16 C 5 12.8 11 12.8 11 16 Z" fill="#FFFFFF"/>
  <circle cx="15.5" cy="9.5" r="1.8" fill="#3FB8AF"/>
  <path d="M 12.5 17 C 12.5 14 18.5 14 18.5 17 Z" fill="#3FB8AF"/>
  <path d="M 17 5.5 L 19 5.5 L 19 7.5" stroke="#3FB8AF" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="2.5" y="3" width="19" height="18" rx="2.5" stroke="#3FB8AF" stroke-width="1.6"/>
  <circle cx="8" cy="8.5" r="1.8" fill="#3FB8AF"/>
  <path d="M 5 16 C 5 12.8 11 12.8 11 16 Z" fill="#3FB8AF"/>
  <circle cx="15.5" cy="9.5" r="1.8" fill="#3FB8AF"/>
  <path d="M 12.5 17 C 12.5 14 18.5 14 18.5 17 Z" fill="#3FB8AF"/>
  <path d="M 17 5.5 L 19 5.5 L 19 7.5" stroke="#3FB8AF" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="2.5" y="3" width="19" height="18" rx="2.5" stroke="#FFFFFF" stroke-width="1.6"/>
  <circle cx="8" cy="8.5" r="1.8" fill="#FFFFFF"/>
  <path d="M 5 16 C 5 12.8 11 12.8 11 16 Z" fill="#FFFFFF"/>
  <circle cx="15.5" cy="9.5" r="1.8" fill="#FFFFFF"/>
  <path d="M 12.5 17 C 12.5 14 18.5 14 18.5 17 Z" fill="#FFFFFF"/>
  <path d="M 17 5.5 L 19 5.5 L 19 7.5" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
    },

    "btn_new_led": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="12" y1="7.5" x2="12" y2="16.5" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round"/>
  <line x1="7.5" y1="12" x2="16.5" y2="12" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#3FB8AF" stroke-width="1.6"/>
  <line x1="12" y1="7.5" x2="12" y2="16.5" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round"/>
  <line x1="7.5" y1="12" x2="16.5" y2="12" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <circle cx="12" cy="12" r="8.5" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="12" y1="7.5" x2="12" y2="16.5" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>
  <line x1="7.5" y1="12" x2="16.5" y2="12" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>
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
    app = QtGui.QGuiApplication.instance()
    if not app:
        app = QtGui.QGuiApplication([])
        
    for bdir in DEST_DIRS:
        if not os.path.exists(os.path.dirname(bdir)):
            continue
        print(f"Generating icons in {bdir}...")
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
                print(f"  ✓ {name} [{style_name}]")

if __name__ == "__main__":
    generate_all()

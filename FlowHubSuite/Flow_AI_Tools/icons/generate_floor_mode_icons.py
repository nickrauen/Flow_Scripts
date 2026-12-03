import os
import sys

try:
    from PySide6 import QtGui, QtCore, QtSvg
except ImportError:
    from PySide2 import QtGui, QtCore, QtSvg

DEST_DIRS = [
    r"C:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\icons\buttons_flat"
]

ICONS_DEF = {
    "btn_mode_floor_z": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="3,17 9,11 21,11 15,17" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M 12 14 L 12 3.5 M 8.5 7 L 12 3.5 L 15.5 7" stroke="#3FB8AF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="6" y1="21" x2="18" y2="21" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="3,17 9,11 21,11 15,17" fill="#3FB8AF" fill-opacity="0.25" stroke="#3FB8AF" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M 12 14 L 12 3.5 M 8.5 7 L 12 3.5 L 15.5 7" stroke="#3FB8AF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="6" y1="21" x2="18" y2="21" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <polygon points="3,17 9,11 21,11 15,17" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M 12 14 L 12 3.5 M 8.5 7 L 12 3.5 L 15.5 7" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="6" y1="21" x2="18" y2="21" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
</svg>'''
    },

    "btn_mode_wall_autogrid": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3" width="17" height="18" rx="2" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="12" y1="3" x2="12" y2="21" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <line x1="3.5" y1="12" x2="20.5" y2="12" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <path d="M 12 12 L 18 12 M 16 10 L 18 12 L 16 14" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="2.2" fill="#3FB8AF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3" width="17" height="18" rx="2" stroke="#3FB8AF" stroke-width="1.6"/>
  <line x1="12" y1="3" x2="12" y2="21" stroke="#3FB8AF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <line x1="3.5" y1="12" x2="20.5" y2="12" stroke="#3FB8AF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <path d="M 12 12 L 18 12 M 16 10 L 18 12 L 16 14" stroke="#3FB8AF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="2.2" fill="#3FB8AF"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3.5" y="3" width="17" height="18" rx="2" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="12" y1="3" x2="12" y2="21" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <line x1="3.5" y1="12" x2="20.5" y2="12" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <path d="M 12 12 L 18 12 M 16 10 L 18 12 L 16 14" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="2.2" fill="#FFFFFF"/>
</svg>'''
    }
}

def render_svg_to_png(svg_content, out_png_path, size):
    renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_content.encode("utf-8")))
    image = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32)
    image.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(image)
    painter.setRenderHint(QtGui.QPainter.Antialiasing, True)
    renderer.render(painter)
    painter.end()
    image.save(out_png_path)

def main():
    app = QtGui.QGuiApplication.instance()
    if not app:
        app = QtGui.QGuiApplication(sys.argv)

    for base_dir in DEST_DIRS:
        if not os.path.exists(os.path.dirname(base_dir)):
            continue
        for icon_key, variants in ICONS_DEF.items():
            for var_name, svg_code in variants.items():
                svg_dir = os.path.join(base_dir, var_name)
                os.makedirs(svg_dir, exist_ok=True)
                svg_path = os.path.join(svg_dir, f"{icon_key}.svg")
                with open(svg_path, "w", encoding="utf-8") as f:
                    f.write(svg_code)

                png_dir = os.path.join(base_dir, f"png_{var_name}")
                os.makedirs(png_dir, exist_ok=True)
                for sz in [24, 32, 64]:
                    suff = "" if sz == 24 else f"_{sz}"
                    png_path = os.path.join(png_dir, f"{icon_key}{suff}.png")
                    render_svg_to_png(svg_code, png_path, sz)
                    if sz == 24:
                        png_path24 = os.path.join(png_dir, f"{icon_key}_24.png")
                        render_svg_to_png(svg_code, png_path24, 24)

    print("Icons generated successfully!")

if __name__ == "__main__":
    main()

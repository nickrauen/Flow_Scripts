import os
import sys

try:
    from PySide2 import QtGui, QtCore, QtSvg
except ImportError:
    from PySide6 import QtGui, QtCore, QtSvg

DEST_DIRS = [
    r"C:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\icons\buttons_flat"
]

ICONS_DEF = {
    "btn_hide_guides": {
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M2 12C4.5 7 8 4.5 12 4.5C16 4.5 19.5 7 22 12C19.5 17 16 19.5 12 19.5C8 19.5 4.5 17 2 12Z" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="3" stroke="#FFFFFF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.2" fill="#FFFFFF"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M2 12C4.5 7 8 4.5 12 4.5C16 4.5 19.5 7 22 12C19.5 17 16 19.5 12 19.5C8 19.5 4.5 17 2 12Z" stroke="#3FB8AF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="3" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.2" fill="#3FB8AF"/>
</svg>''',
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M2 12C4.5 7 8 4.5 12 4.5C16 4.5 19.5 7 22 12C19.5 17 16 19.5 12 19.5C8 19.5 4.5 17 2 12Z" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="12" cy="12" r="3.2" fill="#3FB8AF" fill-opacity="0.25" stroke="#3FB8AF" stroke-width="1.8"/>
  <circle cx="12" cy="12" r="1.2" fill="#3FB8AF"/>
</svg>'''
    },
    "btn_lock_viewport": {
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="3.5" width="18" height="17" rx="2" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="3" y1="8" x2="21" y2="8" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <rect x="9" y="11" width="6" height="5" rx="1" stroke="#FFFFFF" stroke-width="1.5"/>
  <path d="M10 11V9.5C10 8.4 10.9 7.5 12 7.5C13.1 7.5 14 8.4 14 9.5V11" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="3.5" width="18" height="17" rx="2" stroke="#3FB8AF" stroke-width="1.6"/>
  <line x1="3" y1="8" x2="21" y2="8" stroke="#3FB8AF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <rect x="9" y="11" width="6" height="5" rx="1" stroke="#3FB8AF" stroke-width="1.5"/>
  <path d="M10 11V9.5C10 8.4 10.9 7.5 12 7.5C13.1 7.5 14 8.4 14 9.5V11" stroke="#3FB8AF" stroke-width="1.5" stroke-linecap="round"/>
</svg>''',
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <rect x="3" y="3.5" width="18" height="17" rx="2" stroke="#FFFFFF" stroke-width="1.6"/>
  <line x1="3" y1="8" x2="21" y2="8" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="2 1.5"/>
  <rect x="9" y="11" width="6" height="5" rx="1" fill="#3FB8AF" fill-opacity="0.3" stroke="#3FB8AF" stroke-width="1.5"/>
  <path d="M10 11V9.5C10 8.4 10.9 7.5 12 7.5C13.1 7.5 14 8.4 14 9.5V11" stroke="#3FB8AF" stroke-width="1.5" stroke-linecap="round"/>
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

    print("Comp icons generated successfully!")

if __name__ == "__main__":
    main()

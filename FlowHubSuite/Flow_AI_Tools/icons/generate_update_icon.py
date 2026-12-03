import os
from PySide2 import QtGui, QtCore, QtSvg

DEST_DIRS = [
    r"C:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\icons\buttons_flat",
    r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons\buttons_flat",
    r"G:\Meu Drive\Flow_Script\Flow_AI_Tools_Package\icons\buttons_flat",
    r"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\icons\buttons_flat"
]

ICONS_DEF = {
    "btn_check_updates": {
        "dualtone": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 6.5 16.5 C 4.5 16.5 3 15 3 13 C 3 11.2 4.3 9.7 6.1 9.5 C 6.6 7.2 8.6 5.5 11 5.5 C 13.8 5.5 16 7.7 16 10.5 C 17.7 10.7 19 12.1 19 13.8 C 19 15.6 17.5 17 15.7 17" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M 11 11 L 11 19.5 M 8 16.5 L 11 19.5 L 14 16.5" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>''',
        "accent": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 6.5 16.5 C 4.5 16.5 3 15 3 13 C 3 11.2 4.3 9.7 6.1 9.5 C 6.6 7.2 8.6 5.5 11 5.5 C 13.8 5.5 16 7.7 16 10.5 C 17.7 10.7 19 12.1 19 13.8 C 19 15.6 17.5 17 15.7 17" stroke="#3FB8AF" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M 11 11 L 11 19.5 M 8 16.5 L 11 19.5 L 14 16.5" stroke="#3FB8AF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>''',
        "white": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none">
  <path d="M 6.5 16.5 C 4.5 16.5 3 15 3 13 C 3 11.2 4.3 9.7 6.1 9.5 C 6.6 7.2 8.6 5.5 11 5.5 C 13.8 5.5 16 7.7 16 10.5 C 17.7 10.7 19 12.1 19 13.8 C 19 15.6 17.5 17 15.7 17" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M 11 11 L 11 19.5 M 8 16.5 L 11 19.5 L 14 16.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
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

def generate():
    app = QtGui.QGuiApplication.instance()
    if not app:
        app = QtGui.QGuiApplication([])
        
    for bdir in DEST_DIRS:
        if not os.path.exists(os.path.dirname(bdir)):
            continue
        print(f"Generating btn_check_updates in {bdir}...")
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
    generate()

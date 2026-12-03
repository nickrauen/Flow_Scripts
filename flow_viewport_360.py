"""Export a monoscopic, equirectangular PNG from the 3ds Max viewport."""

from math import atan, cos, degrees, hypot, isfinite, pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

# (forward, up) in panorama coordinates: right, forward, world up.
BLEND_START = 0.67
CAPTURE_OVERSCAN = 1.62
MIN_PANORAMA_WIDTH = 6144
MAX_PANORAMA_WIDTH = 8192
FACES = (
    ((1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1)),
    ((0, 1, 0), (0, 0, 1)), ((0, -1, 0), (0, 0, 1)),
    ((0, 0, 1), (0, -1, 0)), ((0, 0, -1), (0, 1, 0)),
)


def _cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def _signed_axis(vector):
    return next((axis, sign) for axis, sign in enumerate(vector) if sign)


def _sample_face(face, ray, depth):
    pixels, stride, cx, cy, fx, fy, (rx, rs), (uy, us) = face
    u = cx + fx * ray[rx] * rs / depth - 0.5
    v = cy + fy * ray[uy] * us / depth - 0.5
    left, top = int(u), int(v)
    du, dv = u - left, v - top
    a = top * stride + left * 4
    b = a + stride
    return tuple(
        (pixels[a + c] * (1 - du) + pixels[a + 4 + c] * du) * (1 - dv)
        + (pixels[b + c] * (1 - du) + pixels[b + 4 + c] * du) * dv
        for c in range(3)
    )


def _project(faces, width, QImage):
    """Blend overlapping captures in angular space, including cube corners."""
    height = width // 2
    longitude = [2*pi*(x + 0.5)/width - pi for x in range(width)]
    horizontal = [(sin(angle), cos(angle)) for angle in longitude]
    output = bytearray(width * height * 4)
    offset = 0
    for y in range(height):
        latitude = pi/2 - pi*(y + 0.5)/height
        radius, z = cos(latitude), sin(latitude)
        for sx, sy in horizontal:
            ray = (radius*sx, radius*sy, z)
            maximum = max(map(abs, ray))
            red = green = blue = total = 0.0
            for axis, component in enumerate(ray):
                depth = abs(component)
                ratio = depth / maximum
                if ratio < BLEND_START:
                    continue
                t = (ratio - BLEND_START) / (1 - BLEND_START)
                weight = t*t*(3 - 2*t)
                face = faces[2*axis + int(component < 0)]
                r, g, b = _sample_face(face, ray, depth)
                red += r * weight
                green += g * weight
                blue += b * weight
                total += weight
            output[offset] = round(red / total)
            output[offset + 1] = round(green / total)
            output[offset + 2] = round(blue / total)
            output[offset + 3] = 255
            offset += 4
    image = QImage(width, height, QImage.Format_RGBA8888)
    image.bits()[:] = output
    return image


def export_viewport_panorama(output_path, *, camera=None, origin=None, width=MIN_PANORAMA_WIDTH):
    """Export on Max's main thread. Camera is a pymxs node; origin is world XYZ.

    With neither supplied, use the active view's eye and heading. With an
    explicit origin, use world +Y for the center of the panorama. Return PNG path,
    dimensions and the smallest native cube-face span in viewport pixels.
    """
    from pymxs import runtime as rt
    viewport = rt.viewport
    original = viewport.activeViewport
    supported = (rt.Name("view_persp_user"), rt.Name("view_camera"))
    try:
        if viewport.getType() not in supported and (camera is not None or origin is not None):
            for index in range(1, viewport.numViews + 1):
                if viewport.getType(index=index) in supported:
                    viewport.activeViewport = index
                    break
        return _export(output_path, camera, origin, width, rt)
    finally:
        if viewport.activeViewport != original:
            viewport.activeViewport = original


def _export(output_path, camera, origin, width, rt):
    try:
        from PySide6.QtGui import QImage
    except ImportError:
        from PySide2.QtGui import QImage

    output_path = Path(output_path).resolve()
    if output_path.suffix.lower() != ".png" or not output_path.parent.is_dir():
        raise ValueError("Choose a PNG path in an existing folder.")
    if not isinstance(width, int) or not MIN_PANORAMA_WIDTH <= width <= MAX_PANORAMA_WIDTH or width % 4:
        raise ValueError("Width must be a multiple of 4 from 6144 to 8192 pixels.")
    if camera is not None and origin is not None:
        raise ValueError("Supply a camera or a world-space origin.")
    if origin is not None:
        origin = tuple(origin)
        if len(origin) != 3 or not all(isfinite(value) for value in origin):
            raise ValueError("Origin must be three finite world coordinates.")

    vp = rt.viewport
    view_type = vp.getType()
    perspective = view_type == rt.Name("view_persp_user")
    active_camera = vp.getCamera()
    if not perspective and active_camera is None:
        raise RuntimeError("Activate a perspective or camera viewport first.")
    if vp.isWire():
        raise RuntimeError("Switch the viewport to a shaded display mode.")
    old_tm = vp.getTM()
    old_world = rt.inverse(old_tm)
    old_fov = vp.getFOV()
    old_focal = vp.getFocalDistance() if perspective else None
    index = vp.activeViewport
    grid = vp.getGridVisibility(index)
    safe_frames = rt.displaySafeFrames
    overlays = ("cameras", "lights", "helpers")
    visibility = [getattr(rt.hideByCategory, category) for category in overlays]

    if camera is not None:
        if not rt.isValidNode(camera) or rt.superClassOf(camera) != rt.Camera:
            raise ValueError("Camera must be a valid camera node.")
        source = camera.transform
    else:
        source = old_world
    eye = source.row4 if origin is None else rt.Point3(*origin)
    forward = -source.row3
    heading_length = hypot(forward.x, forward.y)
    if origin is not None or heading_length < 1e-5:
        forward = rt.Point3(0, 1, 0)
    else:
        forward = rt.Point3(forward.x/heading_length, forward.y/heading_length, 0)
    up = rt.Point3(0, 0, 1)
    right = rt.cross(forward, up)

    def world(vector):
        return right*vector[0] + forward*vector[1] + up*vector[2]

    # Capture with diffuse shading while suppressing viewport lighting effects.
    settings = rt.NitrousGraphicsManager.GetActiveViewportSetting()
    original_style = settings.VisualStyleMode
    effects = ("ShadowsEnabled", "AmbientOcclusionEnabled", "BloomEnabled",
               "ShowHighlightEnabled", "ReflectionEnabled")
    original_effects = [getattr(settings, effect) for effect in effects]

    faces = []
    with TemporaryDirectory(prefix="flow_viewport360_") as scratch:
        try:
            if not perspective:
                vp.setType(rt.Name("view_persp_user"))
            vp.setGridVisibility(index, False)
            rt.displaySafeFrames = False
            settings.VisualStyleMode = rt.Name("Shaded")
            for effect in effects:
                setattr(settings, effect, False)
            for category in overlays:
                setattr(rt.hideByCategory, category, True)
            rt.completeRedraw()
            win_width, win_height = rt.gw.getWinSizeX(), rt.gw.getWinSizeY()
            if min(win_width, win_height) < 128:
                raise RuntimeError("Enlarge the active viewport before exporting.")
            # Overscan gives adjacent faces room to blend before reaching the bitmap edge.
            fov = degrees(2*atan(CAPTURE_OVERSCAN * max(1, win_width/win_height)))
            for face_index, (direction, face_up) in enumerate(FACES):
                face_right = _cross(direction, face_up)
                look, vertical, horizontal = map(world, (direction, face_up, face_right))
                view = rt.Matrix3(horizontal, vertical, -look, eye)
                if not vp.setTM(rt.inverse(view)) or not vp.setFOV(fov):
                    raise RuntimeError("Could not set the perspective viewport.")
                rt.completeRedraw()
                rt.gw.setTransform(rt.Matrix3(1))
                # Probe known perspective directions in physical pixel coordinates.
                probe = eye + look*100.0
                center = rt.gw.transPoint(probe, applyUIScaling=False)
                edge_x = rt.gw.transPoint(probe + horizontal*50.0, applyUIScaling=False)
                edge_y = rt.gw.transPoint(probe + vertical*50.0, applyUIScaling=False)
                fx, fy = 2*(edge_x.x - center.x), 2*(edge_y.y - center.y)
                filename = str(Path(scratch) / f"face_{face_index}.png")
                bitmap = rt.gw.getViewportDib()
                try:
                    bitmap.filename = filename
                    rt.save(bitmap)
                finally:
                    rt.close(bitmap)
                image = QImage(filename).convertToFormat(QImage.Format_RGBA8888)
                if (image.isNull() or fx <= 0 or fy >= 0
                        or center.x - abs(fx) / BLEND_START < 1 or center.x + abs(fx) / BLEND_START > image.width() - 1
                        or center.y - abs(fy) / BLEND_START < 1 or center.y + abs(fy) / BLEND_START > image.height() - 1):
                    raise RuntimeError("Viewport projection does not cover a full cube face. Maximize the viewport and retry.")
                faces.append((bytes(image.constBits()), image.bytesPerLine(),
                              center.x, center.y, fx, fy,
                              _signed_axis(face_right), _signed_axis(face_up)))
        finally:
            settings.VisualStyleMode = original_style
            for effect, enabled in zip(effects, original_effects):
                setattr(settings, effect, enabled)
            for category, hidden in zip(overlays, visibility):
                setattr(rt.hideByCategory, category, hidden)
            if perspective:
                vp.setFOV(old_fov)
                vp.setFocalDistance(old_focal)
                vp.setTM(old_tm)
            else:
                vp.setCamera(active_camera)
            vp.setGridVisibility(index, grid)
            rt.displaySafeFrames = safe_frames
            rt.completeRedraw()

    image = _project(faces, width, QImage)
    # Stage in the destination filesystem so an interrupted export cannot truncate a PNG.
    with TemporaryDirectory(prefix="flow_viewport360_", dir=output_path.parent) as scratch:
        staged = Path(scratch) / output_path.name
        if not image.save(str(staged), "PNG"):
            raise OSError(f"Could not write {output_path}")
        staged.replace(output_path)
    return {"path": str(output_path), "width": width, "height": width // 2,
            "face_pixels": round(2 * min(min(face[4], -face[5]) for face in faces))}


def main():
    from pymxs import runtime as rt
    try:
        from PySide6.QtWidgets import QFileDialog, QMessageBox
    except ImportError:
        from PySide2.QtWidgets import QFileDialog, QMessageBox
    from qtmax import GetQMaxMainWindow

    parent = GetQMaxMainWindow()
    path, _ = QFileDialog.getSaveFileName(parent, "Exportar panorama da viewport",
                                          "Viewport_360.png", "PNG (*.png)")
    if path:
        cameras = [node for node in rt.selection if rt.superClassOf(node) == rt.Camera]
        camera = cameras[0] if len(cameras) == 1 else None
        try:
            result = export_viewport_panorama(path, camera=camera)
        except Exception as exc:
            QMessageBox.critical(parent, "Panorama da viewport", str(exc))
        else:
            QMessageBox.information(parent, "Panorama da viewport",
                                    f"PNG salvo em\n{result['path']}")


if __name__ == "__main__":
    main()

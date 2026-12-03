"""Temporary planar mirror projections for the Flow viewport panorama."""

from contextlib import ExitStack, contextmanager
from itertools import product
from pathlib import Path
from uuid import uuid4

_EFFECTS = ("ShadowsEnabled", "AmbientOcclusionEnabled", "BloomEnabled",
            "ShowHighlightEnabled", "ReflectionEnabled")


def _mirror_view(rt, eye, bounds):
    lower, upper = bounds
    center = (lower + upper) * 0.5
    forward = rt.normalize(center - eye)
    reference = rt.Point3(0, 0, 1)
    if abs(rt.dot(forward, reference)) > 0.99:
        reference = rt.Point3(0, 1, 0)
    right = rt.normalize(rt.cross(forward, reference))
    up = rt.cross(right, forward)
    # The mirror engine reflects both the position and basis of this view.
    return rt.Matrix3(right, up, -forward, eye)


def _fit_projection(rt, view, bounds, aspect):
    lower, upper = bounds
    points = product((lower.x, upper.x), (lower.y, upper.y), (lower.z, upper.z))
    inverse = rt.inverse(view)
    sx = sy = 0.0
    for point in points:
        local = rt.Point3(*point) * inverse
        if local.z >= -0.0001:
            raise ValueError("O espelho está perto demais do centro do panorama.")
        sx = max(sx, abs(local.x / local.z))
        sy = max(sy, abs(local.y / local.z))
    return 2 * rt.atan(1.08 * max(sx, sy * aspect, 0.001))


@contextmanager
def temporary_panorama_mirror(camera, mirror, scratch_dir):
    """Retain the single-mirror interface and yield its texture path."""
    with temporary_panorama_mirrors(camera, [mirror], scratch_dir) as paths:
        yield paths[0]


@contextmanager
def temporary_panorama_mirrors(camera, mirrors, scratch_dir):
    """Apply independent projections to planar mirrors until capture ends."""
    from pymxs import runtime as rt

    mirrors = list(mirrors)
    if not rt.isValidNode(camera) or not mirrors or not all(rt.isValidNode(m) for m in mirrors):
        raise ValueError("Informe uma câmera e pelo menos um espelho válido.")
    handles = [mirror.handle for mirror in mirrors]
    if len(set(handles)) != len(handles):
        raise ValueError("Informe cada espelho apenas uma vez.")
    if rt.MirrorFlow_Rollout is None:
        engine_file = Path(rt.getDir(rt.Name("userScripts"))) / "Flow_AI_Tools" / "flow_ai_viewport_mirror.ms"
        if not engine_file.is_file():
            raise FileNotFoundError(engine_file)
        rt.fileIn(str(engine_file))
    if rt.MirrorFlow_Busy:
        raise RuntimeError("O motor de espelhos já está ocupado.")
    if not rt.viewport.isPerspView():
        raise RuntimeError("Ative uma viewport em perspectiva ou câmera.")

    engine = rt.MirrorFlow_Rollout
    settings = rt.NitrousGraphicsManager.GetActiveViewportSetting()
    style = settings.VisualStyleMode
    effects = [getattr(settings, key) for key in _EFFECTS]
    texture_limit = settings.TextureSizeLimit
    original_selection = list(rt.selection)
    registered = rt.MirrorFlow_RegisteredMirrors

    with ExitStack() as cleanup:
        cleanup.callback(rt.completeRedraw)
        cleanup.callback(rt.select, rt.Array(*original_selection))
        cleanup.callback(setattr, rt, "MirrorFlow_Busy", rt.MirrorFlow_Busy)
        rt.MirrorFlow_Busy = True
        cleanup.callback(setattr, settings, "TextureSizeLimit", texture_limit)
        settings.TextureSizeLimit = max(texture_limit, 2048)
        if settings.TextureSizeLimit < 2048:
            raise RuntimeError("O Nitrous não aceitou a resolução de textura de 2048 px.")
        captures = []
        try:
            # The engine suppresses stale projections from the other mirrors during capture.
            rt.MirrorFlow_RegisteredMirrors = rt.Array(*dict.fromkeys([*registered, *handles]))
            settings.VisualStyleMode = rt.Name("Shaded")
            for key in _EFFECTS:
                setattr(settings, key, False)
            eye = camera.transform.row4
            for mirror in mirrors:
                surface = engine.prepareSurface(mirror, eye)
                bounds = (surface.plane[3], surface.plane[4])
                view = _mirror_view(rt, eye, bounds)
                surface = engine.prepareSurface(mirror, eye, projectionTM=view)
                virtual_view = engine.reflectedCameraTM(view, surface.plane)
                # SpaceCameraMap evaluates using the scene aspect throughout capture.
                aspect = rt.renderWidth * rt.renderPixelAspect / rt.renderHeight
                fov = _fit_projection(rt, virtual_view, bounds, aspect)
                path = Path(scratch_dir) / f"mirror360_{uuid4().hex}.png"
                cleanup.callback(path.unlink, missing_ok=True)
                projection = engine.createProjection(
                    mirror, surface, virtual_view, fov, aspect, str(path)
                )[0]
                cleanup.callback(rt.delete, projection.cameraNode)
                captures.append((mirror, surface, projection, path))
        finally:
            rt.MirrorFlow_RegisteredMirrors = registered
            settings.VisualStyleMode = style
            for key, old_value in zip(_EFFECTS, effects):
                setattr(settings, key, old_value)
            rt.select(rt.Array(*original_selection))

        for mirror, surface, projection, _ in captures:
            old_baked = rt.MirrorFlow_GetModifier(mirror, "MirrorFlow_UVWMap")
            if old_baked is not None:
                cleanup.callback(setattr, old_baked, "enabled", old_baked.enabled)
                old_baked.enabled = False
            states = rt.Array()
            engine.assignMirrorPreview(mirror, surface, projection.cameraNode, projection.texture,
                                       temporaryStates=states)
            for state in states:
                cleanup.callback(engine.restorePreviewState, state)
        rt.completeRedraw()
        yield [entry[3] for entry in captures]

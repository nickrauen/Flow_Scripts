"""Camera operations shared by Camera & Format and the settings panel.

Version: 1.30.0
Last Updated: 2026-11-25
"""
import math

import pymxs
from pymxs import runtime as rt

__version__ = SCRIPT_VERSION = "1.30.0"

_FIELDS = ("focal", "aperture", "motion", "dof", "override", "distance",
           "tilt_h", "tilt_v", "shift_h", "shift_v", "clip", "near", "far")
_CAMERA_PROPERTIES = {
    "physical": ("focal_length_mm", "f_number", "motion_blur_enabled", "use_dof",
                 "specify_focus", "focus_distance", "horizontal_tilt_correction",
                 "vertical_tilt_correction", "horizontal_shift", "vertical_shift",
                 "clip_on", "clip_near", "clip_far"),
    "vrayphysicalcamera": ("focal_length", "f_number", "use_moblur", "use_dof",
                           "specify_focus", "focus_distance", "lens_horTilt", "lens_tilt",
                           "horizontal_shift", "vertical_shift", "clip_on", "clip_near", "clip_far"),
    "coronacam": ("focalLength", "fStop", "enableGeometryMb", "enableDof",
                  "overrideFocusDistance", "dofOverrideFocusDistance", "horizontalTilt",
                  "verticalTilt", "horizontalShift", "verticalShift", "enableClipping",
                  "clippingNear", "clippingFar"),
}
_FOCUS_SCRIPT = "if flowHubFocusNode == undefined or flowHubCamera == undefined then 0.0 else amax 0.0 (dot (flowHubFocusNode.pos - flowHubCamera.pos) (normalize (-flowHubCamera.transform.row3)))"


def create_camera_from_view():
    viewport = rt.viewport
    view = rt.inverse(viewport.getTM())
    perspective = viewport.isPerspView()
    fov = float(viewport.getFOV()) if perspective else 4.0
    if not 0 < fov < 180:
        raise ValueError("The active viewport has no usable field of view.")
    ortho_width = None
    if not perspective:
        size = rt.getViewSize()
        center_y = size.y / 2
        left = rt.mapScreenToWorldRay(rt.Point2(0, center_y))
        right = rt.mapScreenToWorldRay(rt.Point2(size.x, center_y))
        ortho_width = float(rt.distance(left.pos, right.pos))
        if ortho_width <= 0:
            raise ValueError("The active viewport has no usable width.")
    camera = None
    error = None
    with pymxs.undo(True, "Flow AI Tools: Camera from View"):
        try:
            camera = _create_camera(viewport, view, fov, ortho_width)
        except Exception as exc:
            error = exc
            raise
    if error:
        raise error
    return camera


def _create_camera(viewport, view, fov, ortho_width):
    name = rt.uniqueName("Flow_View")
    tangent = math.tan(math.radians(fov / 2))
    distance = ortho_width / (2 * tangent) if ortho_width is not None else max(
        1.0, float(viewport.getFocalDistance()))
    corona = getattr(rt, "CoronaCam", None)
    if corona is not None:
        camera = corona(name=name, targeted=False)
        camera.fovSource = 0
        camera.focalLength = camera.sensorWidth / (2 * tangent)
        camera.targetDistance = distance
    else:
        camera = rt.Physical(name=name, targeted=False)
        camera.focal_length_mm = camera.film_width_mm / (2 * tangent)
        camera.target_distance = distance
    if ortho_width is not None:
        view.row4 = view.row4 + rt.normalize(view.row3) * distance
    camera.transform = view
    rt.select(camera)
    viewport.setCamera(camera)
    return camera


def pick_face(prompt):
    prompt_literal = '"' + prompt.replace('"', '') + '"'
    return rt.execute("""
        (
            fn flowHubPickCameraFace message ir node face shift ctrl alt =
            (
                case message of
                (
                    #mouseAbort: #cancel
                    #mousePoint:
                    (
                        local ray = mapScreenToWorldRay mouse.pos
                        local best = undefined
                        local bestDistance = 1e30
                        for hit in (intersectRayScene ray) where not hit[1].isHiddenInVpt do
                        (
                            local d = distance ray.pos hit[2].pos
                            if d < bestDistance do (best = hit[2].pos; bestDistance = d)
                        )
                        if best == undefined then #miss else best
                    )
                    default: #continue
                )
            )
            mouseTrack prompt:""" + prompt_literal + """ trackCallback:flowHubPickCameraFace
        )
    """)


class CameraParameters:
    def __init__(self, camera):
        self.camera = camera
        self.kind = str(rt.classOf(camera.baseObject)).lower() if rt.isValidNode(camera) else ""
        self.fields = dict(zip(_FIELDS, _CAMERA_PROPERTIES.get(self.kind, ())))
        self.cm = float(rt.units.decodeValue("1cm"))

    def get(self, key):
        value = rt.getProperty(self.camera, self.fields[key])
        if key in ("distance", "near", "far"):
            return float(value) / self.cm
        return value

    def set(self, key, value):
        if key in ("distance", "near", "far"):
            value *= self.cm
        if key == "override" and self.kind == "physical":
            value = int(value)
        if key == "focal":
            if self.kind == "coronacam":
                self.camera.fovSource = 0
            else:
                self.camera.specify_fov = False
        if key == "tilt_v":
            auto_key = {"physical": "auto_vertical_tilt_correction",
                        "vrayphysicalcamera": "lens_tilt_auto", "coronacam": "autoVerticalTilt"}[self.kind]
            rt.setProperty(self.camera, auto_key, False)
        rt.setProperty(self.camera, self.fields[key], value)

    def reset_number(self, key):
        defaults = rt.createInstance(rt.classOf(self.camera.baseObject))
        value = rt.getProperty(defaults, self.fields[key])
        if key in ("distance", "near"):
            value = float(value) / self.cm
        self.set(key, value)

    @property
    def supports_visibility(self):
        return self.kind == "coronacam" and all(
            rt.isProperty(self.camera, name)
            for name in ("overrideVisibility", "excludeList", "excludeListIncludeMod")
        )

    def visibility_nodes(self):
        return [node for node in self.camera.excludeList if rt.isValidNode(node)]

    def add_visibility_selection(self, nodes):
        unique = {int(node.handle): node for node in nodes if rt.isValidNode(node)}
        for node in rt.selection:
            if node != self.camera:
                unique[int(node.handle)] = node
        return list(unique.values())

    def set_visibility_nodes(self, nodes):
        self.camera.excludeList = rt.Array(*(node for node in nodes if rt.isValidNode(node)))

    def _focus_controller(self):
        controller = rt.getPropertyController(self.camera, self.fields["distance"])
        if str(rt.classOf(controller)).lower() == "float_script" and str(controller.script) == _FOCUS_SCRIPT:
            return controller
        return None

    def object_mode(self):
        if self.kind == "coronacam":
            return int(self.camera.dofOverrideSource) == 1
        return self._focus_controller() is not None

    def focus_object(self):
        if self.kind == "coronacam":
            return self.camera.dofOverrideFocusNode
        controller = self._focus_controller()
        return controller.getNode("flowHubFocusNode") if controller is not None else None

    def set_focus_mode(self, object_mode):
        if self.kind == "coronacam":
            self.camera.dofOverrideSource = int(object_mode)
        elif not object_mode and self._focus_controller() is not None:
            value = self.get("distance")
            rt.setPropertyController(self.camera, self.fields["distance"], rt.Bezier_Float())
            self.set("distance", value)

    def set_focus_object(self, node):
        if node == self.camera:
            raise ValueError("Select an object other than the camera.")
        if self.kind == "coronacam":
            self.camera.dofOverrideFocusNode = node
            self.set_focus_mode(True)
        else:
            controller = rt.float_script()
            monitor = rt.nodeTransformMonitor(node=self.camera, forwardTransformChangeMsgs=True)
            if not controller.addObject("flowHubCamera", monitor):
                raise RuntimeError("Could not reference the camera transform.")
            if not controller.addNode("flowHubFocusNode", node):
                raise RuntimeError("Could not reference the focus object.")
            controller.script = _FOCUS_SCRIPT
            rt.setPropertyController(self.camera, self.fields["distance"], controller)
            if self._focus_controller() is None:
                raise RuntimeError("Could not assign the focus controller.")
        self.set("override", True)

    def set_near_from_face(self, point):
        transform = self.camera.transform
        axis = rt.normalize(-transform.row3)
        depth = float(rt.dot(point - transform.row4, axis))
        if depth <= 0:
            raise ValueError("The selected face is behind the camera.")
        near = depth / self.cm + 1.0
        if near >= self.get("far"):
            self.set("far", near + 5.0)
        self.set("near", near)
        self.set("clip", True)



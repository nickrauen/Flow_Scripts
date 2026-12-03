"""Object transforms and visibility saved per camera in the .max scene.

Version: 1.37.2
Last Updated: 2026-11-27
"""
import json

import pymxs
from pymxs import runtime as rt

__version__ = SCRIPT_VERSION = "1.37.2"

# Private Flow AI Tools storage, separate from Scene Manager's AppData.
APP_DATA_ID = 0x5FA10B


def load():
    raw = rt.getAppData(rt.rootNode, APP_DATA_ID)
    if raw is None or raw == rt.undefined:
        return {"base": {}, "cameras": {}}
    return json.loads(str(raw))


def store(data):
    rt.setAppData(rt.rootNode, APP_DATA_ID, json.dumps(data, allow_nan=False))
    rt.setSaveRequired(True)


def node_key(node):
    return str(int(node.handle))


def find_node(key):
    node = rt.maxOps.getNodeByHandle(int(key))
    return node if node and rt.isValidNode(node) else None


def group_root(node):
    while rt.isGroupMember(node):
        parent = node.parent
        if not parent or not rt.isGroupHead(parent):
            break
        node = parent
    return node


def group_members(node):
    for child in node.children:
        if rt.isGroupMember(child):
            yield child
            if rt.isGroupHead(child):
                yield from group_members(child)


def tracking_snapshot(node):
    state = snapshot(node)
    if rt.isGroupHead(node):
        state["member_visibility"] = {
            node_key(member): bool(member.isNodeHidden) for member in group_members(node)
        }
    return state


def snapshot(node):
    # Scene Manager also preserves all four Matrix3 rows, including scale.
    matrix = node.transform
    return {
        "transform": [
            [float(row.x), float(row.y), float(row.z)]
            for row in (matrix.row1, matrix.row2, matrix.row3, matrix.row4)
        ],
        "hidden": bool(node.isNodeHidden),
    }


def apply(data, camera_key, *, save_data=None):
    states = data["cameras"].get(camera_key, {})
    resolved = {}
    group_visibility = {}
    for key, base in data["base"].items():
        node = find_node(key)
        if node is None:
            continue
        state = states.get(key, base)
        resolved[key] = (node, state)
        if "hidden" in state and rt.isGroupHead(node):
            member_visibility = base.get("member_visibility", {})
            for member in group_members(node):
                member_key = node_key(member)
                hidden = state["hidden"] or member_visibility.get(member_key, False)
                prior = group_visibility.get(member_key)
                group_visibility[member_key] = (member, hidden or (prior is not None and prior[1]))

    for key, (member, hidden) in group_visibility.items():
        _, state = resolved.get(key, (member, {}))
        resolved[key] = (member, {**state, "hidden": hidden or state.get("hidden", False)})

    nodes = []
    for node, state in resolved.values():
        depth = 0
        parent = node.parent
        while parent and rt.isValidNode(parent):
            depth += 1
            parent = parent.parent
        nodes.append((depth, node, state))
    if not nodes:
        if save_data is not None:
            store(save_data)
        return

    # Child world transforms must be restored after tracked parents move.
    nodes.sort(key=lambda entry: entry[0])
    owns_hold = not rt.theHold.Holding()
    original = [(node, snapshot(node), state) for _, node, state in nodes] if not owns_hold else []
    if owns_hold:
        rt.theHold.Begin()
    try:
        with pymxs.animate(False), pymxs.redraw(False):
            for _, node, state in nodes:
                if "transform" in state and snapshot(node)["transform"] != state["transform"]:
                    node.transform = rt.matrix3(*(rt.point3(*row) for row in state["transform"]))
                if "hidden" in state and bool(node.isNodeHidden) != state["hidden"]:
                    node.isHidden = state["hidden"]
        if save_data is not None:
            store(save_data)
        if owns_hold:
            rt.theHold.Accept("Camera Objects")
    except Exception:
        if owns_hold:
            rt.theHold.Cancel()
        else:
            with pymxs.animate(False), pymxs.redraw(False):
                for node, previous, state in original:
                    if "transform" in state:
                        node.transform = rt.matrix3(*(rt.point3(*row) for row in previous["transform"]))
                    if "hidden" in state:
                        node.isHidden = previous["hidden"]
        raise

    # The camera selector redraws before applying objects. Draw the final state.
    rt.completeRedraw()

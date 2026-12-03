# -*- coding: utf-8 -*-
"""
Smart Merge Pro - Core Logic Engine
"""

import os
import sys
import json


def get_objects_summary_fast(max_file_path):
    """
    Ultra-fast listing of all objects inside the .max file using getMAXFileObjectNames.
    Takes < 0.5s even on large scenes.
    """
    if not os.path.exists(max_file_path):
        return []

    norm_path = max_file_path.replace("\\", "/")
    cmd = """(
        local names = getMAXFileObjectNames "%s"
        if names == undefined then #() else names
    )""" % norm_path

    try:
        import pymxs
        res = pymxs.runtime.execute(cmd)
        return [str(n) for n in res]
    except Exception as e:
        print("[SmartMerge] Fast scan error:", e)
        return []


def scan_file_structure_deep(max_file_path):
    """
    Silent background probe merge to map:
    - Layers and all objects inside each layer
    - Object classes (Geometry, Light, Camera, Shape, Helper, etc.)
    - Parents/Children (hierarchies/blocks)
    Outputs clean UTF-8 JSON directly to temporary file on disk with strict control-character escaping.
    """
    if not os.path.exists(max_file_path):
        return {"success": False, "error": "File does not exist", "layers": {}, "all_objects": [], "total_count": 0}

    norm_path = max_file_path.replace("\\", "/")

    ms_cmd = """(
        local maxF = "%%TARGET_MAX_FILE%%"
        local objNames = getMAXFileObjectNames maxF
        if objNames == undefined or objNames.count == 0 do (
            return "NO_OBJECTS"
        )

        local existingObjs = objects as array
        local mergeOk = mergeMAXFile maxF objNames #noRedraw #autoRenameDups #useMergedMtlDups
        if not mergeOk do return "MERGE_FAILED"

        local newObjs = for o in objects where (findItem existingObjs o == 0) collect o

        local ss = stringStream ""
        format "[\\n" to:ss

        for i = 1 to newObjs.count do (
            local o = newObjs[i]
            local layName = if o.layer != undefined then o.layer.name else "0"
            local superCls = (superClassOf o) as string
            local cls = (classOf o) as string
            local isGrpH = if (isGroupHead o) then "true" else "false"
            local isGrpM = if (isGroupMember o) then "true" else "false"
            local pName = if o.parent != undefined then o.parent.name else ""

            -- Clean string quotes and control characters for strict json compatibility
            local safeN = ""
            for ci = 1 to o.name.count do (
                local ch = o.name[ci]
                local code = bit.charAsInt ch
                if code >= 32 and ch != "\\"" and ch != "\\\\" then (
                    safeN += ch
                ) else if ch == "\\"" then (
                    safeN += "\\\\\\""
                ) else if ch == "\\\\" then (
                    safeN += "\\\\\\\\"
                )
            )

            local safeL = ""
            for ci = 1 to layName.count do (
                local ch = layName[ci]
                local code = bit.charAsInt ch
                if code >= 32 and ch != "\\"" and ch != "\\\\" then (
                    safeL += ch
                ) else if ch == "\\"" then (
                    safeL += "\\\\\\""
                ) else if ch == "\\\\" then (
                    safeL += "\\\\\\\\"
                )
            )

            local safeP = ""
            for ci = 1 to pName.count do (
                local ch = pName[ci]
                local code = bit.charAsInt ch
                if code >= 32 and ch != "\\"" and ch != "\\\\" then (
                    safeP += ch
                ) else if ch == "\\"" then (
                    safeP += "\\\\\\""
                ) else if ch == "\\\\" then (
                    safeP += "\\\\\\\\"
                )
            )

            format "{\\"name\\":\\"%\\",\\"layer\\":\\"%\\",\\"super_class\\":\\"%\\",\\"class\\":\\"%\\",\\"is_group_head\\":%,\\"is_group_member\\":%,\\"parent\\":\\"%\\"}" \
                safeN safeL superCls cls isGrpH isGrpM safeP to:ss

            if i < newObjs.count do format ",\\n" to:ss
        )
        format "\\n]" to:ss

        -- Delete probe objects immediately
        delete newObjs

        -- Save to temp file
        local tempJson = (getDir #temp) + "\\smart_merge_data.json"
        local f = createFile tempJson
        format "%" (ss as string) to:f
        close f
        tempJson
    )""".replace("%%TARGET_MAX_FILE%%", norm_path)

    try:
        import pymxs
        json_file_path = pymxs.runtime.execute(ms_cmd)
        if json_file_path in ("NO_OBJECTS", "MERGE_FAILED") or not json_file_path or not os.path.exists(str(json_file_path)):
            return {"success": True, "layers": {}, "all_objects": [], "total_count": 0}

        with open(str(json_file_path), "r", encoding="utf-8", errors="replace") as f:
            obj_list = json.load(f)

        # Group by layer
        layers_dict = {}
        for item in obj_list:
            l_name = item.get("layer", "0")
            if l_name not in layers_dict:
                layers_dict[l_name] = []
            layers_dict[l_name].append(item)

        return {
            "success": True,
            "layers": layers_dict,
            "all_objects": obj_list,
            "total_count": len(obj_list)
        }
    except Exception as e:
        print("[SmartMerge] Deep scan error:", e)
        return {"success": False, "error": str(e), "layers": {}, "all_objects": [], "total_count": 0}


def execute_merge_filtered(max_file_path, object_names_to_merge, options=None):
    """
    Executes selective merge of specific object names with customized options.
    """
    if not os.path.exists(max_file_path):
        return {"success": False, "message": "File not found"}

    if not object_names_to_merge:
        return {"success": False, "message": "No objects selected to merge"}

    if options is None:
        options = {}

    select_merged = options.get("select_merged", True)
    target_layer_mode = options.get("target_layer", "keep_source")
    custom_layer_name = options.get("custom_layer_name", "")
    dup_mode = options.get("duplicate_mode", "rename")
    mtl_mode = options.get("material_mode", "auto_rename")

    norm_path = max_file_path.replace("\\", "/")

    dup_flag = "#autoRenameDups" if dup_mode == "rename" else "#skipDups"
    
    if mtl_mode == "auto_rename" or mtl_mode == "rename":
        mtl_flag = "#renameMtlDups"
    elif mtl_mode == "use_merged":
        mtl_flag = "#useMergedMtlDups"
    else:
        mtl_flag = "#useSceneMtlDups"

    # Escape double quotes and backslashes for MAXScript string literals
    quoted_names = []
    for n in object_names_to_merge:
        safe_n = n.replace('\\', '\\\\').replace('"', '\\"')
        quoted_names.append('"' + safe_n + '"')
    names_str = "#(" + ", ".join(quoted_names) + ")"

    ms_script = """(
        local maxF = "%s"
        local toMerge = %s
        local existingObjs = objects as array
        
        -- Hold for Undo support
        holdMaxFile()

        local ok = mergeMAXFile maxF toMerge #noRedraw %s %s
        
        if not ok then (
            #(false, 0, #())
        ) else (
            local mergedObjs = for o in objects where (findItem existingObjs o == 0) collect o

            -- Target layer routing
            if "%s" == "active_scene_layer" then (
                local actLay = LayerManager.current
                for o in mergedObjs do actLay.addNode o
            ) else if "%s" == "custom_layer" and "%s" != "" then (
                local custLay = LayerManager.getLayerFromName "%s"
                if custLay == undefined do custLay = LayerManager.newLayerFromName "%s"
                for o in mergedObjs do custLay.addNode o
            )

            -- Selection handling
            if %s then (
                select mergedObjs
            )

            local mergedNames = for o in mergedObjs collect o.name
            redrawViews()
            #(true, mergedObjs.count, mergedNames)
        )
    )""" % (
        norm_path,
        names_str,
        dup_flag,
        mtl_flag,
        target_layer_mode,
        target_layer_mode,
        custom_layer_name,
        custom_layer_name,
        custom_layer_name,
        "true" if select_merged else "false"
    )

    try:
        import pymxs
        res = pymxs.runtime.execute(ms_script)
        status = bool(res[0])
        count = int(res[1])
        names = [str(n) for n in res[2]]
        return {
            "success": status,
            "count": count,
            "names": names,
            "message": "Successfully imported %d object(s)." % count if status else "Merge operation failed."
        }
    except Exception as e:
        return {"success": False, "count": 0, "message": "Execution error: %s" % e}

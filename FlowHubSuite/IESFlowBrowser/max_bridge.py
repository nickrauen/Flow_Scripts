# -*- coding: utf-8 -*-
"""
IES Flow Browser - 3ds Max Scene Bridge
Applies selected .ies file instantly to selected light(s) in 3ds Max.
Supports CoronaLight, VRayIES, VRayLight, PhotometricLight / Free_Light / Target_Light.
"""

import os

def apply_ies_to_selection(ies_filepath):
    if not os.path.exists(ies_filepath):
        return {"success": False, "count": 0, "message": "Arquivo IES não encontrado no disco."}

    norm_path = ies_filepath.replace("\\", "\\\\")

    maxscript_cmd = f"""(
        local ies_file = @\"{ies_filepath}\"
        local modified_count = 0
        local light_names = #()

        for obj in selection do (
            local cls = classOf obj as string
            local handled = false

            -- 1. CoronaLight
            if (matchPattern cls pattern:"CoronaLight*") or (hasProperty obj "iesFile") do (
                try (
                    obj.iesFile = ies_file
                    if (hasProperty obj "iesOn") do obj.iesOn = true
                    handled = true
                ) catch ()
            )

            -- 2. VRayIES
            if not handled and ((matchPattern cls pattern:"VRayIES*") or (hasProperty obj "ies_file")) do (
                try (
                    obj.ies_file = ies_file
                    if (hasProperty obj "enabled") do obj.enabled = true
                    handled = true
                ) catch ()
            )

            -- 3. VRayLight
            if not handled and (matchPattern cls pattern:"VRayLight*") do (
                try (
                    if (hasProperty obj "ies_file") do (
                        obj.ies_file = ies_file
                        handled = true
                    )
                ) catch ()
            )

            -- 4. 3ds Max Photometric Lights (Free Light, Target Light, etc.)
            if not handled and ((hasProperty obj "distribution") or (hasProperty obj "webfile") or (hasProperty obj "web_file")) do (
                try (
                    if (hasProperty obj "distribution") do (
                        try ( obj.distribution = 3 ) catch ()
                    )
                    if (hasProperty obj "webfile") do obj.webfile = ies_file
                    if (hasProperty obj "web_file") do obj.web_file = ies_file
                    handled = true
                ) catch ()
            )

            -- 5. Arnold Light
            if not handled and (matchPattern cls pattern:"*Arnold*" or matchPattern cls pattern:"*ai_*") do (
                try (
                    if (hasProperty obj "light_type") do (
                        try ( obj.photometry_file = ies_file ) catch ()
                    )
                    handled = true
                ) catch ()
            )

            if handled do (
                modified_count += 1
                append light_names obj.name
            )
        )

        #(modified_count, light_names)
    )"""

    try:
        import pymxs
        res = pymxs.runtime.execute(maxscript_cmd)
        count = int(res[0])
        names = [str(n) for n in res[1]]
        if count > 0:
            return {
                "success": True,
                "count": count,
                "names": names,
                "message": f"Aplicado a {count} luz(es): {', '.join(names)}"
            }
        else:
            return {
                "success": False,
                "count": 0,
                "names": [],
                "message": "Nenhuma luz compatível selecionada! Selecione uma CoronaLight, VRayIES ou Photometric."
            }
    except Exception as e:
        return {
            "success": False,
            "count": 0,
            "names": [],
            "message": f"Erro de comunicação com 3ds Max: {e}"
        }

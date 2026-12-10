
import UnityPy
from collections import Counter


def analyze_textures(file_path: str) -> dict:
    """
    Analyze texture assets inside a Unity bundle.
    This module only inspects assets; it does not convert them.
    """

    result = {
        "success": False,
        "engine": "CADENZZA TEXTURE ANALYZER",
        "total_textures": 0,
        "textures": [],
        "formats_found": {},
        "warnings": [],
        "conversion_completed": False,
    }

    try:
        env = UnityPy.load(file_path)
        format_counts = Counter()

        for obj in env.objects:
            if obj.type.name != "Texture2D":
                continue

            try:
                data = obj.read()

                width = getattr(data, "m_Width", 0)
                height = getattr(data, "m_Height", 0)
                texture_format = getattr(data, "m_TextureFormat", "UNKNOWN")

                item = {
                    "name": getattr(data, "m_Name", "") or "Unnamed",
                    "width": width,
                    "height": height,
                    "format": str(texture_format),
                    "path_id": str(obj.path_id),
                }

                result["textures"].append(item)
                format_counts[str(texture_format)] += 1

            except Exception as exc:
                result["warnings"].append(
                    f"Texture read error: {type(exc).__name__}"
                )

        result["total_textures"] = len(result["textures"])
        result["formats_found"] = dict(format_counts)
        result["success"] = True

        if result["total_textures"] == 0:
            result["warnings"].append(
                "No readable Texture2D assets found."
            )

    except Exception as exc:
        result["warnings"].append(
            f"Bundle analysis failed: {type(exc).__name__}: {exc}"
        )

    return result

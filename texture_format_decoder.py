
"""
CADENZZA Texture Format Decoder v1.0
Maps Unity TextureFormat numeric IDs to readable names.
"""

UNITY_TEXTURE_FORMATS = {
    1: "Alpha8",
    2: "ARGB4444",
    3: "RGB24",
    4: "RGBA32",
    5: "ARGB32",
    7: "RGB565",
    10: "DXT1",
    12: "DXT5",
    13: "RGBA4444",
    14: "BGRA32",
    25: "BC4",
    26: "BC5",
    27: "BC6H",
    28: "BC7",
    29: "BC7",
    30: "PVRTC_RGB2",
    31: "PVRTC_RGBA2",
    32: "PVRTC_RGB4",
    33: "PVRTC_RGBA4",
    34: "ETC_RGB4",
    41: "ETC2_RGB",
    42: "ETC2_RGBA1",
    43: "ETC2_RGBA8",
    48: "ASTC_4x4",
    49: "ASTC_5x5",
    50: "ASTC_6x6",
    51: "ASTC_8x8",
    52: "ASTC_10x10",
    53: "ASTC_12x12",
}


def decode_texture_format(format_id):
    try:
        numeric_id = int(format_id)
    except (TypeError, ValueError):
        return {
            "format_id": str(format_id),
            "format_name": "UNKNOWN",
            "known": False,
            "family": "UNKNOWN",
        }

    name = UNITY_TEXTURE_FORMATS.get(numeric_id, "UNKNOWN")

    if name.startswith("ASTC"):
        family = "ASTC"
    elif name.startswith("ETC"):
        family = "ETC"
    elif name.startswith(("DXT", "BC")):
        family = "DESKTOP_BLOCK_COMPRESSION"
    elif name.startswith("PVRTC"):
        family = "PVRTC"
    elif name == "UNKNOWN":
        family = "UNKNOWN"
    else:
        family = "UNCOMPRESSED_OR_OTHER"

    return {
        "format_id": numeric_id,
        "format_name": name,
        "known": name != "UNKNOWN",
        "family": family,
    }

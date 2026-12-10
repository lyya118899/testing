
import os
import zipfile

from core.platform_detector import (
    detect_platform,
    detect_unity_version,
)

UNITY_SIGNATURES = [
    b"UnityFS",
    b"UnityWeb",
    b"UnityRaw",
    b"UnityArchive",
]


def inspect_unity_bundle(data: bytes):
    signature = None

    for item in UNITY_SIGNATURES:
        if data.startswith(item):
            signature = item.decode("ascii")
            break

    return {
        "valid_signature": signature is not None,
        "bundle_format": signature,
        "unity_version": detect_unity_version(data),
        "platform": detect_platform(data),
    }


def analyze_file(path: str, filename: str):
    size = os.path.getsize(path)
    extension = os.path.splitext(filename)[1].lower()

    report = {
        "filename": filename,
        "file_size": size,
        "file_type": extension,
        "unity_version": None,
        "bundle_format": None,
        "platform": "UNKNOWN",
        "total_entries": 0,
        "unity3d_count": 0,
        "other_files_count": 0,
        "warnings": [],
        "status": "ANALYZED",
        "conversion_completed": False,
    }

    if extension == ".unity3d":
        with open(path, "rb") as file:
            header = file.read(262144)

        result = inspect_unity_bundle(header)

        report.update({
            "unity_version": result["unity_version"],
            "bundle_format": result["bundle_format"],
            "platform": result["platform"],
        })

        if not result["valid_signature"]:
            report["warnings"].append(
                "Unity bundle signature not recognized."
            )

        return report

    if extension == ".zip":
        try:
            with zipfile.ZipFile(path, "r") as archive:
                entries = archive.infolist()

                report["total_entries"] = len(entries)

                unity_count = 0
                other_count = 0

                for entry in entries:
                    name = entry.filename.lower()

                    if name.endswith(".unity3d"):
                        unity_count += 1
                    else:
                        other_count += 1

                    if entry.flag_bits & 0x1:
                        report["warnings"].append(
                            "ZIP contains encrypted entries."
                        )

                report["unity3d_count"] = unity_count
                report["other_files_count"] = other_count

                if len(entries) > 10000:
                    report["warnings"].append(
                        "ZIP contains many entries; detailed inspection limited."
                    )

                if unity_count == 0:
                    report["warnings"].append(
                        "No .unity3d files found in ZIP."
                    )

        except zipfile.BadZipFile:
            report["status"] = "INVALID_ZIP"
            report["warnings"].append(
                "The uploaded file is not a valid ZIP archive."
            )

        return report

    report["status"] = "UNSUPPORTED_FILE"
    return report


import os
import re
import zipfile

UNITY_SIGNATURES = (
    b"UnityFS",
    b"UnityWeb",
    b"UnityRaw",
    b"UnityArchive",
)

MAX_ENTRIES = 2000
MAX_TOTAL_UNCOMPRESSED = 500 * 1024 * 1024
HEADER_SIZE = 262144


def inspect_unity_bundle(data: bytes):
    signature = None

    for item in UNITY_SIGNATURES:
        if data.startswith(item):
            signature = item.decode("ascii")
            break

    sample = data.decode("latin-1", errors="ignore")
    lower = sample.lower()

    version = re.search(
        r"\b\d{4}\.\d+\.\d+[abfp]?\d*\b",
        sample
    )

    android = any(
        x in lower for x in ("android", "etc2")
    )

    ios = any(
        x in lower for x in ("iphone", "ios", "metal")
    )

    if android and ios:
        platform = "MIXED_OR_UNKNOWN"
    elif android:
        platform = "ANDROID_CANDIDATE"
    elif ios:
        platform = "IOS_CANDIDATE"
    else:
        platform = "UNKNOWN"

    return {
        "valid_signature": signature is not None,
        "bundle_format": signature,
        "unity_version": version.group(0) if version else None,
        "platform": platform,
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
        "unity3d_details": [],
        "warnings": [],
        "status": "ANALYZED",
        "conversion_completed": False,
    }

    if extension == ".unity3d":
        with open(path, "rb") as f:
            data = f.read(HEADER_SIZE)

        result = inspect_unity_bundle(data)
        report.update({
            "unity_version": result["unity_version"],
            "bundle_format": result["bundle_format"],
            "platform": result["platform"],
        })

        if not result["valid_signature"]:
            report["warnings"].append(
                "Unity signature not recognized."
            )

        return report

    if extension != ".zip":
        report["status"] = "UNSUPPORTED_FILE"
        return report

    try:
        with zipfile.ZipFile(path, "r") as archive:
            entries = archive.infolist()

            report["total_entries"] = len(entries)

            if len(entries) > MAX_ENTRIES:
                report["status"] = "LIMIT_EXCEEDED"
                report["warnings"].append(
                    "ZIP contains too many entries."
                )
                return report

            total_uncompressed = sum(
                item.file_size for item in entries
            )

            if total_uncompressed > MAX_TOTAL_UNCOMPRESSED:
                report["status"] = "LIMIT_EXCEEDED"
                report["warnings"].append(
                    "ZIP uncompressed size exceeds inspection limit."
                )
                return report

            unity_entries = [
                item for item in entries
                if item.filename.lower().endswith(".unity3d")
                and not item.is_dir()
            ]

            report["unity3d_count"] = len(unity_entries)
            report["other_files_count"] = (
                len(entries) - len(unity_entries)
            )

            versions = {}
            formats = {}
            platforms = {}
            valid_count = 0

            for item in unity_entries:
                try:
                    with archive.open(item) as f:
                        data = f.read(HEADER_SIZE)

                    result = inspect_unity_bundle(data)

                    if result["valid_signature"]:
                        valid_count += 1

                    version = result["unity_version"]
                    fmt = result["bundle_format"]
                    platform = result["platform"]

                    if version:
                        versions[version] = versions.get(version, 0) + 1

                    if fmt:
                        formats[fmt] = formats.get(fmt, 0) + 1

                    platforms[platform] = (
                        platforms.get(platform, 0) + 1
                    )

                    report["unity3d_details"].append({
                        "filename": item.filename,
                        **result,
                    })

                except Exception as error:
                    report["warnings"].append(
                        f"Could not inspect {item.filename}: "
                        f"{type(error).__name__}"
                    )

            report["valid_unity_bundles"] = valid_count
            report["unity_versions_found"] = versions
            report["bundle_formats_found"] = formats
            report["platform_candidates"] = platforms

            if versions:
                report["unity_version"] = max(
                    versions, key=versions.get
                )

            if formats:
                report["bundle_format"] = max(
                    formats, key=formats.get
                )

            if platforms:
                report["platform"] = max(
                    platforms, key=platforms.get
                )

            if valid_count == 0 and unity_entries:
                report["warnings"].append(
                    "No recognized Unity bundle signatures found."
                )

    except zipfile.BadZipFile:
        report["status"] = "INVALID_ZIP"
        report["warnings"].append(
            "Invalid ZIP archive."
        )

    return report

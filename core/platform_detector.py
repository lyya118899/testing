
import re


def detect_platform(data: bytes) -> str:
    sample = data[:262144].decode(
        "latin-1", errors="ignore"
    ).lower()

    android_markers = [
        "android",
        "etc2",
        "astc",
    ]

    ios_markers = [
        "iphone",
        "ios",
        "metal",
    ]

    android_found = any(
        marker in sample for marker in android_markers
    )

    ios_found = any(
        marker in sample for marker in ios_markers
    )

    if android_found and ios_found:
        return "MIXED_OR_UNKNOWN"

    if android_found:
        return "ANDROID_CANDIDATE"

    if ios_found:
        return "IOS_CANDIDATE"

    return "UNKNOWN"


def detect_unity_version(data: bytes):
    sample = data[:262144].decode(
        "latin-1", errors="ignore"
    )

    match = re.search(
        r"\b\d{4}\.\d+\.\d+[abfp]?\d*\b",
        sample
    )

    return match.group(0) if match else None

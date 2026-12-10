
from pydantic import BaseModel
from typing import Optional


class AssetReport(BaseModel):
    filename: str
    file_size: int
    file_type: str
    unity_version: Optional[str] = None
    bundle_format: Optional[str] = None
    platform: str = "UNKNOWN"
    total_entries: int = 0
    unity3d_count: int = 0
    other_files_count: int = 0
    warnings: list[str] = []
    status: str = "ANALYZED"
    conversion_completed: bool = False

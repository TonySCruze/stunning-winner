"""Fresh 3D baseline study continuing from the GENESIS-21 visual lineage."""
import os


def study_id() -> str:
    return os.environ.get("EVOMIND_STUDY_ID", "GENESIS-23")

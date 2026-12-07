"""Shared filters for safely scanning NAS directory trees.

Call prune_excluded_dirs on os.walk's dirs list before processing each root.
"""

EXCLUDED_DIRS = frozenset(
    {
        "immich-library",
        "immich",
        "google photos",
        "appdata",
        "compose",
        "dockerdata",
    }
)


def prune_excluded_dirs(dirs: list[str]) -> None:
    """Remove protected and hidden directories in place so os.walk skips them."""
    dirs[:] = [
        name
        for name in dirs
        if name.casefold() not in EXCLUDED_DIRS and not name.startswith(".")
    ]


def is_excluded_file(filename: str) -> bool:
    """Identify macOS metadata files that should be ignored during scans."""
    normalized = filename.casefold()
    return normalized.startswith("._") or normalized == ".ds_store"

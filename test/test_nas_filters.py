import os

import pytest

from src.nas_filters import is_excluded_file, prune_excluded_dirs


@pytest.mark.parametrize(
    "protected_name",
    ["immich-library", "immich", "Google Photos", "appdata", "compose", "dockerdata"],
)
def test_prune_excluded_dirs_removes_protected_names_case_insensitively(protected_name):
    dirs = ["normal", protected_name.swapcase(), protected_name + " archive"]
    original_dirs = dirs

    prune_excluded_dirs(dirs)

    assert dirs is original_dirs
    assert dirs == ["normal", protected_name + " archive"]


@pytest.mark.parametrize("hidden_name", [".Trash", ".Trashes", ".hidden"])
def test_prune_excluded_dirs_removes_dot_prefixed_dirs(hidden_name):
    dirs = [hidden_name, "normal"]

    prune_excluded_dirs(dirs)

    assert dirs == ["normal"]


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("._photo.jpg", True),
        ("._metadata", True),
        (".DS_Store", True),
        (".ds_store", True),
        ("report.pdf", False),
    ],
)
def test_is_excluded_file_identifies_mac_metadata(filename, expected):
    assert is_excluded_file(filename) is expected


def test_pruned_walk_never_yields_files_inside_excluded_dirs(tmp_path):
    pool = tmp_path / "MainPool"
    relative_files = (
        "immich-library/library/managed.jpg",
        "immich/thumbs/managed.jpg",
        "NAS_Main/Google Photos/takeout.zip",
        "appdata/container/state",
        "compose/project/compose.yml",
        "dockerdata/volume/data",
        ".Trash/old.txt",
        "normal/keep.txt",
        "._metadata",
        ".DS_Store",
    )

    for relative_file in relative_files:
        path = pool / relative_file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test")

    found_files = []
    for root, dirs, files in os.walk(pool, topdown=True):
        prune_excluded_dirs(dirs)
        found_files.extend(
            os.path.relpath(os.path.join(root, name), pool)
            for name in files
            if not is_excluded_file(name)
        )

    assert found_files == ["normal/keep.txt"]

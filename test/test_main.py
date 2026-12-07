from datetime import datetime

import src.main as main_module


def test_main_does_not_prompt_for_files_in_excluded_directories(monkeypatch, tmp_path):
    """Only offer files outside protected directories for interactive review."""
    pool = tmp_path / "MainPool"
    relative_files = (
        "immich-library/library/managed.pdf",
        "immich/thumbs/managed.pdf",
        "NAS_Main/Google Photos/takeout.zip",
        "appdata/container/state.pdf",
        "compose/project/compose.pdf",
        "dockerdata/volume/data.pdf",
        ".Trash/old.pdf",
        "normal.pdf",
    )

    for relative_file in relative_files:
        path = pool / relative_file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test")

    monkeypatch.setattr("builtins.input", lambda _: str(pool))
    monkeypatch.setattr(
        main_module, "get_creation_date", lambda _: datetime(2026, 10, 1)
    )
    prompted_files = []

    def record_prompt(filename):
        prompted_files.append(filename)
        return "s"

    monkeypatch.setattr(main_module, "prompt_user_action", record_prompt)

    main_module.main()

    assert prompted_files == ["normal.pdf"]

import src.check_size as check_size_module


def test_size_calculator_ignores_protected_dirs_and_metadata(
    monkeypatch, tmp_path, capsys
):
    """Count user files, but ignore protected trees and AppleDouble sidecars."""
    pool = tmp_path / "MainPool"
    relative_files = (
        "IMMICH-LIBRARY/library/DJI_managed.jpg",
        "Immich/thumbs/DJI_managed.jpg",
        "NAS_Main/Google Photos/DJI_takeout.zip",
        "APPDATA/container/DJI_state.mp4",
        "Compose/project/DJI_compose.mp4",
        "DockerData/volume/DJI_data.mp4",
        ".Trash/DJI_old.mp4",
        "normal/DJI_keep.mp4",
        "normal/._DJI_sidecar.jpg",
    )

    for relative_file in relative_files:
        path = pool / relative_file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test")

    monkeypatch.setattr("builtins.input", lambda _: str(pool))

    check_size_module.main()

    output = capsys.readouterr().out
    assert "Found 1 DJI files." in output

import os
from src.nas_filters import is_excluded_file, prune_excluded_dirs


def main():
    """Count DJI-named files outside protected folders in the selected path."""
    print("=== DJI Storage Calculator ===")
    scan_path = input("Drag and drop your NAS MainPool folder here, then press Enter: ").strip().strip("'").strip('"')

    total_bytes = 0
    count = 0

    print("\n--- Scanning for DJI files ---")
    for root, dirs, files in os.walk(scan_path):
        prune_excluded_dirs(dirs)

        for file in files:
            if is_excluded_file(file):
                continue
            if "DJI" in file.upper():
                filepath = os.path.join(root, file)
                total_bytes += os.path.getsize(filepath)
                count += 1

    total_gb = total_bytes / (1024 * 1024 * 1024)
    print(f"\nFound {count} DJI files.")
    print(f"Total size: {total_gb:.2f} GB")


if __name__ == "__main__":
    main()
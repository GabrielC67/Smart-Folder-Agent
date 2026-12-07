import os
from typing import Optional
from datetime import datetime
import subprocess


def get_creation_date(filepath):
    """
    Extracts the creation date of a file.
    Falls back to modification date if creation date is unavailable.
    """
    # macOS/Linux typically expose creation time via st_birthtime or st_ctime
    stat = os.stat(filepath)
    try:
        timestamp = stat.st_birthtime
    except AttributeError:
        timestamp = stat.st_mtime

    return datetime.fromtimestamp(timestamp)

def ensure_directory_exists(dir_path):
    """
    Creates the target directory if it does not already exist.
    """
    os.makedirs(dir_path, exist_ok=True)


def get_category(filename):
    """
    Categorizes a file based on its extension.
    """
    # Extract the extension and convert to lowercase (e.g., '.JPG' becomes '.jpg')
    _, ext = os.path.splitext(filename)
    ext = ext.lower()

    categories = {
        ".jpg": "Photos",
        ".jpeg": "Photos",
        ".png": "Photos",
        ".gif": "Photos",
        ".heic": "Photos",
        ".mp4": "Videos",
        ".mov": "Videos",
        ".avi": "Videos",
        ".mkv": "Videos",
        ".pdf": "Documents",
        ".doc": "Documents",
        ".docx": "Documents",
        ".xlsx": "Documents",
        ".txt": "Documents",
    }

    return categories.get(ext, "Etc.")


def determine_document_path(filename, base_category):
    """
    Handles routing for documents, preserving existing sub-directories.
    """
    # If the filename contains a slash, it means it's already inside a folder
    if "/" in filename:
        # Split the path into the folder name and the actual file
        folder_name, _ = os.path.split(filename)
        return f"{base_category}/{folder_name}"

    # If it's a loose file, just return the base category (e.g., 'Documents')
    return base_category


def test_prevents_file_collisions():
    # Simulate a file that already exists on the NAS
    existing_file = "REC_001.mp4"

    # Run it through our safe-rename function
    safe_name = get_safe_filename(existing_file)

    # Assert it appends the correct suffix to prevent overwriting
    assert safe_name == "REC_001_SD_Import.mp4"

def get_safe_filename(filename):
    """
    Appends a safe suffix to a filename to prevent overwriting existing files.
    """
    base, ext = os.path.splitext(filename)
    return f"{base}_Organized{ext}"

def prompt_user_action(filename):
    """
    Pauses execution to ask the user what to do with a file.
    Loops until a valid choice is entered.
    """
    print(f"\nFile: {filename}")
    while True:
        choice = input("[M]ove | [P]review | [S]kip: ").strip().lower()

        if choice in ['m', 'p', 's', '']:
            return choice

        print("Invalid input. Please enter M, P, or S.")

def preview_file(filepath):
    """
    Triggers macOS Quick Look for instant video/photo preview.
    """
    # We route stdout and stderr to DEVNULL to keep your terminal clean from qlmanage's verbose logging
    subprocess.run(['qlmanage', '-p', filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prompt_user_action_folder(folder_name, folder_date):
    """
        Pauses execution when a folder is found and asks the user how to handle it.
        """
    print(f"\nFolder found: {folder_name} (Created: {folder_date})")
    while True:
        print("What would you like to do?")
        print("[1] Move entire folder as-is | [2] Move & organize contents by file type | [S]kip")
        choice = input("Select an option (1, 2, S): ").strip().lower()

        if choice in ['1', '2', 's', '']:
            return choice
        print("Invalid input. Please enter 1, 2, or S.")


def get_custom_folder_name():
    """
    Prompts the user to enter the name of the folder they want to use or create.
    """
    while True:
        folder_name = input("Enter the target folder name (e.g., 'Password Manager Export'): ").strip()
        if folder_name:
            return folder_name
        print("Folder name cannot be empty.")


def get_move_as_is_destination(pool_path, year, month):
    """Ask for a folder destination, returning here when selection is canceled."""
    while True:
        print("\nWhere would you like to move this folder?")
        print("[A] Existing Folder | [B]New custom folder name | [C] 'Move to Folder Named: Other'")
        choice = input("Select an option (A, B, or C): ").strip().lower()

        if choice == 'a':
            folder_name = get_folder_name(pool_path, year, month)
            if folder_name is None:
                continue
            return folder_name
        if choice == 'b':
            return get_custom_folder_name()
        elif choice == 'c':
            return "Other"
        print("Invalid input. Please enter A, B, or C.")


def get_folder_name(pool_path, year, month) -> Optional[str]:
    """Return a selected/new folder name, or None when the user chooses Back."""
    target_dir = os.path.join(pool_path, year, month)

    if not os.path.isdir(target_dir):
        print(f"\nNo existing folders found in {year}/{month} yet.")
        existing_folders = []
    else:
        existing_folders = [
            name for name in os.listdir(target_dir)
            if os.path.isdir(os.path.join(target_dir, name))
        ]
        if not existing_folders:
            print(f"\nNo existing folders found in {year}/{month} yet.")

    print(
        f"\nPick the folder that you want to move the file/folder to "
        f"in {year}/{month}:"
    )
    if existing_folders:
        print(f"Existing folders in {year}/{month}:")
        for index, folder in enumerate(existing_folders, start=1):
            print(f"[{index}] {folder}")

    back_option = len(existing_folders) + 1
    new_folder_option = len(existing_folders) + 2
    print(f"[{back_option}] Cancel and move back to the previous question.")
    print(f"[{new_folder_option}] New folder")

    while True:
        choice = input(f"Select an option (1-{new_folder_option}): ").strip()
        if choice.isdigit():
            selected = int(choice)
            if 1 <= selected <= len(existing_folders):
                return existing_folders[selected - 1]
            if selected == back_option:
                return None
            if selected == new_folder_option:
                return get_custom_folder_name()

        print(f"Invalid input. Please enter a number between 1 and {new_folder_option}.")

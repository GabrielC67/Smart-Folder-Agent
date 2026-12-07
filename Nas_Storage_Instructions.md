---
applyTo: "**"
---

# Companion Context: NAS Storage Topology & Protected Directories

**Companion To:** `github_copilot_instructions.md` (Primary TDD & Core Logic Rules)  
**Scope:** Full-NAS scanning, MergerFS `MainPool` path handling, and Immich library protection for `smart-folder-agent`.

---

## 1. Relationship to `github_copilot_instructions.md`
This document supplements—and never overrides—`github_copilot_instructions.md`. All core directives in the primary file remain strictly enforced:
* Keep all **13 existing `pytest` unit tests** passing without altering `src/sorter.py` signatures.
* Preserve human-in-the-loop CLI prompts (`while True` confirmation loops) before moving, renaming, or deleting any file.
* Preserve existing collision prevention (`filename_Organized.ext`), category routing (`Videos`, `Photos`, `Documents`, `Etc.`), and cross-platform native previews (`qlmanage`, `os.startfile`, `xdg-open`).

---

## 2. NAS Storage Architecture (`MergerFS` `MainPool`)
When assisting with full-NAS scans or directory traversal in `src/main.py`, account for the Raspberry Pi OpenMediaVault storage layout:

* **Pooled Virtual Filesystem:** `MainPool` (`/srv/mergerfs/MainPool`) uses **MergerFS** with the `mfs` (*Most Free Space*) policy—not RAID—to combine independent physical partitions into one unified directory tree. New `YYYY/MM_Month/` directories created on `MainPool` automatically route to whichever member drive has the most free space.
* **Underlying Physical Drives:**
  * `/dev/sdc2` (`/srv/dev-disk-by-uuid-763EFECC3EFE8481`, 583 GB): Hosts `immich-library` (exposed at `MainPool/immich-library`).
  * `/dev/sdd1` (`/srv/dev-disk-by-uuid-EC0C52B40C527A12`, 932 GB): Hosts `NAS_Main` (exposed at `MainPool/NAS_Main`).
  * `/dev/sda1` (`/srv/dev-disk-by-uuid-801E156A1E155B0C`, 932 GB): Bulk data drive (~96% full).
  * `/dev/sdb3` (`/srv/dev-disk-by-uuid-A26CD9736CD94329`, 119 GB SSD): Dedicated to Docker containers and Compose app data.
* **Cross-Platform Mount Paths:**
  * **macOS/Windows (SMB):** Accessed via network mount (e.g., `/Volumes/MainPool/...` or a mapped drive letter).
  * **Linux / Raspberry Pi (Local/SSH):** Accessed at `/srv/mergerfs/MainPool/...`.
  * **Rule:** Never hardcode `/Volumes/MainPool` or `/srv/mergerfs/MainPool`. Always accept user-supplied target paths and build subpaths with `os.path.join()` and `os.path.normpath()`.

---

## 3. Mandatory Protected Directories (Do Not Scan, Move, or Rename)
In addition to `appdata`, `compose`, and hidden OS files (`._*`, `.DS_Store`) defined in `github_copilot_instructions.md`, the scanner **must strictly exclude** the self-hosted Immich library and active migration staging folders:

| Directory / Pattern | Underlying Location | Reason for Exclusion |
| :--- | :--- | :--- |
| **`immich-library`** (and any `immich` folder) | `/srv/dev-disk-by-uuid-763EFECC3EFE8481/immich-library` (`MainPool/immich-library`) | Contains Immich-managed `library/`, `upload/`, `thumbs/`, `encoded-video/`, `profile/`, and `backups/` folders tracked in PostgreSQL. Moving or renaming files breaks the Immich database. |
| **`Google Photos`** (Takeout staging) | `/srv/dev-disk-by-uuid-EC0C52B40C527A12/NAS_Main/Google Photos` (`MainPool/NAS_Main/Google Photos`) | Holds Google Takeout `.zip` migration archives; prevents `.zip` files from being swept into `Etc.` during full-pool scans. |
| **`appdata` / `compose` / `dockerdata`** | Individual physical drives / OS compose paths | Active Docker container volumes and OpenMediaVault Compose configs. |
| **`._*` / `.DS_Store` / `.Trash*`** | Any scanned folder | Hidden macOS/Linux system metadata files. |

### Implementation Rule for `os.walk()`
When expanding `src/main.py` to scan across `MainPool`, prune excluded directories in-place before Python descends into them:

```python
EXCLUDED_DIRS = {
    "immich-library",
    "immich",
    "google photos",
    "appdata",
    "compose",
    "dockerdata",
}

for root, dirs, files in os.walk(target_path):
    dirs[:] = [
        d for d in dirs
        if d.lower() not in EXCLUDED_DIRS and not d.startswith(".")
    ]

4. Testing Requirements for NAS Additions
Any new directory-filtering or full-NAS traversal logic added to src/main.py or src/sorter.py must:

Use pytest with tmp_path to simulate a mock MainPool containing immich-library/ (with nested library/ and thumbs/ files), NAS_Main/Google Photos/, appdata/, compose/, and normal user files.

Verify that files inside excluded directories are completely ignored while unorganized files outside excluded folders are surfaced for interactive user review.

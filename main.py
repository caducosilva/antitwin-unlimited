#!/usr/bin/env python3
"""
AntiTwin-Unlimited - High Performance Duplicate File Finder & Remover
Author: Carlos Eduardo
License: MIT License
Copyright (c) 2026 Carlos Eduardo
"""

import os
import sys
import hashlib
import time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

VERSION = "1.0.0"

def log(msg: str):
    print(msg, flush=True)

def get_header_hash(filepath: Path) -> str:
    """Reads first 64KB of file and computes MD5 header hash."""
    try:
        with open(filepath, 'rb') as f:
            chunk = f.read(65536)
            return hashlib.md5(chunk).hexdigest()
    except Exception:
        return ""

def get_full_hash(filepath: Path) -> str:
    """Computes full MD5 hash of file in 1MB chunks."""
    h = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(1048576):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return ""

def select_file_to_keep(cluster: list) -> Path:
    """
    Selects the best original file to keep from a group of identical files.
    Priority Rules:
    1. Prefer original file over numbered duplicate (e.g. 'file.mp4' over 'file_1.mp4')
    2. Prefer shorter file path length
    3. Prefer oldest creation / modification timestamp
    """
    def key_func(p: Path):
        stem = p.stem
        has_number_suffix = 1 if '_' in stem and stem.split('_')[-1].isdigit() else 0
        return (has_number_suffix, len(str(p)), p.stat().st_mtime)

    sorted_cluster = sorted(cluster, key=key_func)
    return sorted_cluster[0]

def deduplicate_directory(target_dir: Path, dry_run: bool = True, max_workers: int = 16):
    log("=" * 65)
    log(f"  AntiTwin Unlimited v{VERSION} - High Performance Duplicate Remover")
    log(f"  Author: Carlos Eduardo")
    log(f"  Target Folder: {target_dir}")
    log(f"  Mode: {'PREVIEW ONLY (Dry Run)' if dry_run else 'DELETE DUPLICATES'}")
    log("=" * 65)

    if not target_dir.exists():
        log(f"Error: Directory '{target_dir}' does not exist!")
        return

    start_time = time.time()
    
    # Phase 1: Group by file size
    log("\n[Phase 1] Indexing file sizes...")
    size_groups = defaultdict(list)
    total_files = 0
    total_bytes = 0

    for root, dirs, files in os.walk(target_dir):
        for f in files:
            p = Path(root) / f
            try:
                sz = p.stat().st_size
                if sz > 0:
                    size_groups[sz].append(p)
                    total_files += 1
                    total_bytes += sz
            except Exception:
                pass

    log(f"Scanned {total_files} total files ({total_bytes / (1024**3):.2f} GB).")
    potential_duplicates = {sz: paths for sz, paths in size_groups.items() if len(paths) > 1}
    candidate_count = sum(len(paths) for paths in potential_duplicates.values())
    log(f"Found {candidate_count} candidate files across {len(potential_duplicates)} size groups.")

    if not potential_duplicates:
        log("No duplicates found!")
        return

    # Phase 2: Header Hash (64KB)
    log("\n[Phase 2] Computing 64KB header hashes (Parallel)...")
    header_candidates = []
    for sz, paths in potential_duplicates.items():
        for p in paths:
            header_candidates.append((p, sz))

    header_groups = defaultdict(list)
    def check_header(item):
        p, sz = item
        hh = get_header_hash(p)
        return (sz, hh), p

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = executor.map(check_header, header_candidates)
        for key, p in results:
            if key[1]:
                header_groups[key].append(p)

    potential_full = {k: paths for k, paths in header_groups.items() if len(paths) > 1}
    full_candidate_count = sum(len(paths) for paths in potential_full.values())
    log(f"Filtered down to {full_candidate_count} candidate files matching header hashes.")

    # Phase 3: Full Hash
    log("\n[Phase 3] Computing full file hashes (Parallel)...")
    full_candidates = []
    for key, paths in potential_full.items():
        for p in paths:
            full_candidates.append(p)

    def check_full(p):
        fh = get_full_hash(p)
        return fh, p

    final_groups = defaultdict(list)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = executor.map(check_full, full_candidates)
        for fh, p in results:
            if fh:
                final_groups[fh].append(p)

    duplicate_clusters = [paths for paths in final_groups.values() if len(paths) > 1]
    
    files_to_delete = []
    bytes_to_freed = 0

    for cluster in duplicate_clusters:
        keep_file = select_file_to_keep(cluster)
        for p in cluster:
            if p != keep_file:
                files_to_delete.append(p)
                bytes_to_freed += p.stat().st_size

    elapsed = time.time() - start_time

    log("\n" + "=" * 65)
    log("  SUMMARY OF RESULTS")
    log("=" * 65)
    log(f"  - Total Files Scanned: {total_files}")
    log(f"  - Unique Duplicate Groups: {len(duplicate_clusters)}")
    log(f"  - Duplicate Files to Remove: {len(files_to_delete)}")
    log(f"  - Space to be Reclaimed: {bytes_to_freed / (1024**3):.2f} GB ({bytes_to_freed / (1024**2):.2f} MB)")
    log(f"  - Time Elapsed: {elapsed:.2f} seconds")
    log("=" * 65)

    if not files_to_delete:
        log("No duplicate files to delete.")
        return

    if dry_run:
        log("\n[PREVIEW MODE] No files were deleted.")
        log("Pass --delete to execute actual deletion.")
    else:
        log(f"\nDeleting {len(files_to_delete)} duplicate files...")
        deleted_count = 0
        failed_count = 0
        for p in files_to_delete:
            try:
                p.unlink()
                deleted_count += 1
            except Exception as e:
                failed_count += 1
                log(f"Failed to delete {p}: {e}")
        log(f"\nSuccessfully deleted {deleted_count} files ({bytes_to_freed / (1024**3):.2f} GB freed).")

def main():
    if len(sys.argv) < 2:
        log("Usage: python main.py <target_directory> [--delete]")
        log("Example: python main.py C:\\Users\\abobi\\Videos\\recu_organizado --delete")
        sys.exit(1)

    target = Path(sys.argv[1])
    execute_deletion = "--delete" in sys.argv
    deduplicate_directory(target, dry_run=not execute_deletion)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Isolated, cross-platform downloader and verifier for RunMat CLI + AOT runtime pack inside `shootout/.tools/`.
Supports Windows (x86_64), Linux (x86_64), and macOS (arm64/aarch64, x86_64).
Does NOT touch user/system PATH, registry, or %APPDATA% / ~/.config.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / ".tools"
DOWNLOADS_DIR = TOOLS_DIR / "downloads"
RUNMAT_ROOT = TOOLS_DIR / "runmat"
RUNMAT_BIN = RUNMAT_ROOT / "bin"
RUNMAT_AOT_CACHE = RUNMAT_ROOT / "aot-cache"
RUNMAT_USER_SETTINGS = RUNMAT_ROOT / "user-settings.json"

PINNED_VERSION = "0.7.5"


def detect_platform_assets(version: str) -> tuple[str, str, str]:
    """Return (cli_archive_name, aot_zip_name, exe_name) for the current OS & CPU."""
    mach = platform.machine().lower()
    is_arm = mach in ("arm64", "aarch64")
    is_x64 = mach in ("amd64", "x86_64", "x64")

    if sys.platform == "win32":
        if not is_x64:
            raise SystemExit(f"Unsupported Windows architecture: {mach}")
        return (
            f"runmat-v{version}-windows-x86_64.zip",
            f"runmat-aot-runtime-{version}-x86_64-pc-windows-msvc.zip",
            "runmat.exe",
        )
    if sys.platform.startswith("linux"):
        if not is_x64:
            raise SystemExit(f"Unsupported Linux architecture: {mach}")
        return (
            f"runmat-v{version}-linux-x86_64.tar.gz",
            f"runmat-aot-runtime-{version}-x86_64-unknown-linux-gnu.zip",
            "runmat",
        )
    if sys.platform == "darwin":
        arch_tag = "aarch64" if is_arm else "x86_64"
        return (
            f"runmat-v{version}-macos-{arch_tag}.tar.gz",
            f"runmat-aot-runtime-{version}-{arch_tag}-apple-darwin.zip",
            "runmat",
        )
    raise SystemExit(f"Unsupported platform: {sys.platform} ({mach})")


def release_url(version: str, asset_name: str) -> str:
    return f"https://github.com/runmat-org/runmat/releases/download/v{version}/{asset_name}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def download_file(url: str, dest: Path, expected_sha256: str | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and expected_sha256:
        if sha256_file(dest) == expected_sha256.lower():
            print(f"[setup] Cached verified: {dest.name}")
            return dest
        dest.unlink()
    elif dest.exists() and dest.stat().st_size > 0 and not expected_sha256:
        print(f"[setup] Cached: {dest.name}")
        return dest

    print(f"[setup] Downloading {url} -> {dest.name} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "numkit-shootout/1.0"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=180) as resp, tmp.open("wb") as out:
        total = resp.headers.get("Content-Length")
        total_int = int(total) if total and total.isdigit() else 0
        downloaded = 0
        last_pct = -10
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            downloaded += len(chunk)
            if total_int > 0:
                pct = int(downloaded * 100 / total_int)
                if pct >= last_pct + 10:
                    last_pct = pct
                    print(f"  ... {pct}% ({downloaded // (1024 * 1024)} / {total_int // (1024 * 1024)} MiB)")
    tmp.replace(dest)

    if expected_sha256:
        actual = sha256_file(dest)
        if actual != expected_sha256.lower():
            raise RuntimeError(
                f"SHA-256 mismatch for {dest.name}: expected {expected_sha256}, got {actual}"
            )
        print(f"[setup] Verified SHA-256: {actual}")
    return dest


def _extract_archive(archive_path: Path, dst_dir: Path) -> None:
    if archive_path.name.endswith(".zip"):
        with zipfile.ZipFile(archive_path, "r") as zf:
            zf.extractall(dst_dir)
    elif archive_path.name.endswith(".tar.gz") or archive_path.name.endswith(".tgz"):
        with tarfile.open(archive_path, "r:gz") as tf:
            tf.extractall(dst_dir)
    else:
        raise RuntimeError(f"Unsupported archive format: {archive_path.name}")


def install_cli(version: str = PINNED_VERSION, force: bool = False) -> Path:
    cli_asset, _aot_asset, exe_name = detect_platform_assets(version)
    runmat_exe = RUNMAT_BIN / exe_name
    if runmat_exe.exists() and not force:
        print(f"[setup] RunMat CLI already installed at {runmat_exe}")
        return runmat_exe

    archive_path = download_file(
        release_url(version, cli_asset),
        DOWNLOADS_DIR / cli_asset,
    )

    if RUNMAT_BIN.exists() and force:
        shutil.rmtree(RUNMAT_BIN, ignore_errors=True)
    extract_tmp = TOOLS_DIR / "_tmp_extract"
    if extract_tmp.exists():
        shutil.rmtree(extract_tmp)
    extract_tmp.mkdir(parents=True, exist_ok=True)
    _extract_archive(archive_path, extract_tmp)

    RUNMAT_BIN.mkdir(parents=True, exist_ok=True)
    for item in extract_tmp.rglob("*"):
        if item.is_file():
            rel = item.relative_to(extract_tmp)
            parts = rel.parts
            if len(parts) > 1 and parts[0].startswith("runmat"):
                rel = Path(*parts[1:])
            dst = RUNMAT_BIN / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dst)

    shutil.rmtree(extract_tmp, ignore_errors=True)
    if not runmat_exe.exists():
        found = list(RUNMAT_BIN.rglob(exe_name))
        if not found:
            raise RuntimeError(f"{exe_name} not found under {RUNMAT_BIN}")
        runmat_exe = found[0]
    if sys.platform != "win32":
        mode = runmat_exe.stat().st_mode
        runmat_exe.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"[setup] Installed RunMat CLI -> {runmat_exe}")
    return runmat_exe


def install_aot_pack(runmat_exe: Path, version: str = PINNED_VERSION, force: bool = False) -> None:
    _cli_asset, aot_asset, _exe_name = detect_platform_assets(version)
    RUNMAT_AOT_CACHE.mkdir(parents=True, exist_ok=True)
    RUNMAT_USER_SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    if not RUNMAT_USER_SETTINGS.exists():
        RUNMAT_USER_SETTINGS.write_text("{}\n", encoding="utf-8")

    if force and RUNMAT_AOT_CACHE.exists():
        shutil.rmtree(RUNMAT_AOT_CACHE, ignore_errors=True)
        RUNMAT_AOT_CACHE.mkdir(parents=True, exist_ok=True)

    if not force and any(RUNMAT_AOT_CACHE.rglob("*.json")):
        print(f"[setup] RunMat AOT runtime pack already cached in {RUNMAT_AOT_CACHE}")
        return

    bundled_aot = next(RUNMAT_BIN.glob("runmat-aot-runtime*.zip"), None)
    if bundled_aot is None:
        bundled_aot = DOWNLOADS_DIR / aot_asset
        if not bundled_aot.exists():
            download_file(release_url(version, aot_asset), bundled_aot)

    env = os.environ.copy()
    env["RUNMAT_AOT_CACHE_DIR"] = str(RUNMAT_AOT_CACHE)
    env["RUNMAT_USER_SETTINGS"] = str(RUNMAT_USER_SETTINGS)

    cmd = [str(runmat_exe), "aot", "install", "--offline", "--from", str(bundled_aot)]
    print(f"[setup] Installing AOT pack: {' '.join(cmd)}")
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode != 0:
        raise RuntimeError(f"runmat aot install failed ({proc.returncode}):\n{proc.stderr}\n{proc.stdout}")


def main() -> int:
    ap = argparse.ArgumentParser(description=f"Provision RunMat (default v{PINNED_VERSION}) locally into .tools/runmat")
    ap.add_argument("--version", default=PINNED_VERSION, help=f"RunMat release version tag without leading 'v' (default: {PINNED_VERSION})")
    ap.add_argument("--force", action="store_true", help="Re-extract CLI and re-install AOT pack")
    ap.add_argument("--skip-aot", action="store_true", help="Only install RunMat CLI")
    args = ap.parse_args()

    exe = install_cli(version=args.version, force=args.force)
    if not args.skip_aot:
        install_aot_pack(exe, version=args.version, force=args.force)

    env = os.environ.copy()
    env["RUNMAT_AOT_CACHE_DIR"] = str(RUNMAT_AOT_CACHE)
    env["RUNMAT_USER_SETTINGS"] = str(RUNMAT_USER_SETTINGS)
    ver = subprocess.run([str(exe), "--version"], env=env, capture_output=True, text=True)
    print(f"[setup] Verified version: {ver.stdout.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

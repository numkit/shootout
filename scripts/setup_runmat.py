#!/usr/bin/env python3
"""
Isolated downloader and verifier for RunMat CLI + AOT runtime pack inside `shootout/.tools/`.
Does NOT touch user/system PATH, registry, or %APPDATA%.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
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

MANIFEST_URL = "https://updates.runmat.com/prod/distribution-manifest.json"
PINNED_VERSION = "0.7.4"
PINNED_RELEASE_ZIP_URL = (
    f"https://github.com/runmat-org/runmat/releases/download/v{PINNED_VERSION}/"
    f"runmat-v{PINNED_VERSION}-windows-x86_64.zip"
)
PINNED_AOT_URL = (
    f"https://github.com/runmat-org/runmat/releases/download/v{PINNED_VERSION}/"
    f"runmat-aot-runtime-{PINNED_VERSION}-x86_64-pc-windows-msvc.zip"
)
PINNED_AOT_JSON_URL = (
    f"https://github.com/runmat-org/runmat/releases/download/v{PINNED_VERSION}/"
    f"runmat-aot-runtime-{PINNED_VERSION}-x86_64-pc-windows-msvc.json"
)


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
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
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


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "numkit-shootout/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def install_cli(version: str = PINNED_VERSION, force: bool = False) -> Path:
    runmat_exe = RUNMAT_BIN / "runmat.exe"
    if runmat_exe.exists() and not force:
        print(f"[setup] RunMat CLI already installed at {runmat_exe}")
        return runmat_exe

    zip_path = download_file(
        PINNED_RELEASE_ZIP_URL,
        DOWNLOADS_DIR / Path(PINNED_RELEASE_ZIP_URL).name,
    )

    if RUNMAT_BIN.exists() and force:
        shutil.rmtree(RUNMAT_BIN, ignore_errors=True)
    extract_tmp = TOOLS_DIR / "_tmp_extract"
    if extract_tmp.exists():
        shutil.rmtree(extract_tmp)
    extract_tmp.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_tmp)

    RUNMAT_BIN.mkdir(parents=True, exist_ok=True)
    for item in extract_tmp.rglob("*"):
        if item.is_file():
            rel = item.relative_to(extract_tmp)
            # If archive has a single top-level dir, strip it when copying
            parts = rel.parts
            if len(parts) > 1 and parts[0].startswith("runmat-"):
                rel = Path(*parts[1:])
            dst = RUNMAT_BIN / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dst)

    shutil.rmtree(extract_tmp, ignore_errors=True)
    if not runmat_exe.exists():
        found = list(RUNMAT_BIN.rglob("runmat.exe"))
        if not found:
            raise RuntimeError(f"runmat.exe not found under {RUNMAT_BIN}")
        runmat_exe = found[0]
    print(f"[setup] Installed RunMat CLI -> {runmat_exe}")
    return runmat_exe


def install_aot_pack(runmat_exe: Path, force: bool = False) -> None:
    RUNMAT_AOT_CACHE.mkdir(parents=True, exist_ok=True)
    RUNMAT_USER_SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    if not RUNMAT_USER_SETTINGS.exists():
        RUNMAT_USER_SETTINGS.write_text("{}\n", encoding="utf-8")

    # Check if already populated
    if not force and any(RUNMAT_AOT_CACHE.rglob("*.json")):
        print(f"[setup] RunMat AOT runtime pack already cached in {RUNMAT_AOT_CACHE}")
        return

    # Prefer the bundled runmat-aot-runtime.zip inside RUNMAT_BIN if present
    bundled_aot = next(RUNMAT_BIN.glob("runmat-aot-runtime*.zip"), None)
    if bundled_aot is None:
        bundled_aot = DOWNLOADS_DIR / f"runmat-aot-runtime-{PINNED_VERSION}-x86_64-pc-windows-msvc.zip"
        if not bundled_aot.exists():
            download_file(PINNED_AOT_URL, bundled_aot)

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
    ap = argparse.ArgumentParser(description="Provision RunMat v0.7.4 locally into .tools/runmat")
    ap.add_argument("--force", action="store_true", help="Re-extract CLI and re-install AOT pack")
    ap.add_argument("--skip-aot", action="store_true", help="Only install RunMat CLI")
    args = ap.parse_args()

    if sys.platform != "win32":
        raise SystemExit("This bootstrap script currently targets windows-x86_64.")

    exe = install_cli(force=args.force)
    if not args.skip_aot:
        install_aot_pack(exe, force=args.force)

    env = os.environ.copy()
    env["RUNMAT_AOT_CACHE_DIR"] = str(RUNMAT_AOT_CACHE)
    env["RUNMAT_USER_SETTINGS"] = str(RUNMAT_USER_SETTINGS)
    ver = subprocess.run([str(exe), "--version"], env=env, capture_output=True, text=True)
    print(f"[setup] Verified version: {ver.stdout.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Engine discovery, environment capture, isolated RunMat configuration, and AOT/CLI runners.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SHOOTOUT_ROOT = Path(__file__).resolve().parent.parent
_EXE = ".exe" if sys.platform == "win32" else ""
TOOLS_RUNMAT_BIN = SHOOTOUT_ROOT / ".tools" / "runmat" / "bin" / f"runmat{_EXE}"
TOOLS_RUNMAT_AOT_CACHE = SHOOTOUT_ROOT / ".tools" / "runmat" / "aot-cache"
TOOLS_RUNMAT_USER_SETTINGS = SHOOTOUT_ROOT / ".tools" / "runmat" / "user-settings.json"


@dataclass
class EngineInventory:
    numkit_exe: Path | None
    numkit_codegen_exe: Path | None
    runmat_exe: Path | None
    matlab_exe: Path | None
    conformance_dir: Path
    runmat_aot_cache: Path
    runmat_user_settings: Path


def discover_conformance_dir(explicit: str | None = None, *, required: bool = True) -> Path | None:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("NUMKIT_CONFORMANCE_DIR")
    if env:
        candidates.append(Path(env))
    candidates.extend([
        SHOOTOUT_ROOT / "external" / "conformance",
        SHOOTOUT_ROOT.parent / "conformance",
    ])
    for c in candidates:
        c = c.resolve()
        if (c / "suite").is_dir() and (c / "snapshots").is_dir():
            return c
    if not required:
        return None
    raise FileNotFoundError(
        "numkit/conformance directory not found. Run `git submodule update --init --recursive` "
        "(external/conformance), clone it to ../conformance, or set NUMKIT_CONFORMANCE_DIR."
    )


def _find_first(candidates: list[Path], which_name: str) -> Path | None:
    for c in candidates:
        if c.is_file():
            return c.resolve()
    w = shutil.which(which_name)
    return Path(w).resolve() if w else None


def discover_engines(
    numkit_arg: str | None = None,
    runmat_arg: str | None = None,
    matlab_arg: str | None = None,
    conformance_arg: str | None = None,
    *,
    require_conformance: bool = True,
) -> EngineInventory:
    home = Path.home()
    ws = SHOOTOUT_ROOT.parent

    nk_cands: list[Path] = []
    if numkit_arg:
        nk_cands.append(Path(numkit_arg))
    if os.environ.get("NUMKIT_EXE"):
        nk_cands.append(Path(os.environ["NUMKIT_EXE"]))
    nk_cands.extend([
        ws / "bundle" / "build" / "bin" / "Release" / f"numkit{_EXE}",
        ws / "bundle" / "build" / "bin" / f"numkit{_EXE}",
        ws / "numkit" / "build" / "Release" / f"numkit{_EXE}",
        home / ".numkit" / "bin" / f"numkit{_EXE}",
    ])
    numkit_exe = _find_first(nk_cands, "numkit")

    cg_cands: list[Path] = []
    if numkit_exe:
        cg_cands.append(numkit_exe.parent / f"numkit-codegen{_EXE}")
    cg_cands.extend([
        ws / "bundle" / "build" / "bin" / "Release" / f"numkit-codegen{_EXE}",
        ws / "bundle" / "build" / "bin" / f"numkit-codegen{_EXE}",
        home / ".numkit" / "bin" / f"numkit-codegen{_EXE}",
    ])
    numkit_codegen_exe = _find_first(cg_cands, "numkit-codegen")

    rm_cands: list[Path] = []
    if runmat_arg:
        rm_cands.append(Path(runmat_arg))
    if os.environ.get("RUNMAT_EXE"):
        rm_cands.append(Path(os.environ["RUNMAT_EXE"]))
    rm_cands.extend([
        TOOLS_RUNMAT_BIN,
        SHOOTOUT_ROOT / ".tools" / "runmat" / "bin" / f"runmat{_EXE}",
        home / ".runmat" / "bin" / f"runmat{_EXE}",
        home / ".cargo" / "bin" / f"runmat{_EXE}",
    ])
    runmat_exe = _find_first(rm_cands, "runmat")

    ml_cands: list[Path] = []
    if matlab_arg:
        ml_cands.append(Path(matlab_arg))
    if os.environ.get("MATLAB_EXE"):
        ml_cands.append(Path(os.environ["MATLAB_EXE"]))
    if sys.platform == "win32":
        prog = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "MATLAB"
        if prog.exists():
            ml_cands.extend(sorted(prog.glob("R*/bin/matlab.exe"), reverse=True))
    elif sys.platform == "darwin":
        apps = Path("/Applications")
        if apps.exists():
            ml_cands.extend(sorted(apps.glob("MATLAB_R*.app/bin/matlab"), reverse=True))
    else:
        for base in (Path("/usr/local/MATLAB"), Path("/opt/MATLAB")):
            if base.exists():
                ml_cands.extend(sorted(base.glob("R*/bin/matlab"), reverse=True))
    matlab_exe = _find_first(ml_cands, "matlab")

    conf_dir = discover_conformance_dir(conformance_arg, required=require_conformance)
    return EngineInventory(
        numkit_exe=numkit_exe,
        numkit_codegen_exe=numkit_codegen_exe,
        runmat_exe=runmat_exe,
        matlab_exe=matlab_exe,
        conformance_dir=conf_dir if conf_dir is not None else SHOOTOUT_ROOT,
        runmat_aot_cache=TOOLS_RUNMAT_AOT_CACHE,
        runmat_user_settings=TOOLS_RUNMAT_USER_SETTINGS,
    )


def runmat_env(inv: EngineInventory, extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env["RUNMAT_AOT_CACHE_DIR"] = str(inv.runmat_aot_cache)
    env["RUNMAT_USER_SETTINGS"] = str(inv.runmat_user_settings)
    if extra:
        env.update(extra)
    return env


def write_runmat_toml(
    directory: Path,
    *,
    compat: str = "matlab",
    gpu: bool = False,
    jit: bool = True,
    source_roots: list[str] | None = None,
    name: str = "shootout-work",
) -> Path:
    roots = source_roots if source_roots is not None else ["."]
    roots_toml = ", ".join(f'"{r}"' for r in roots)
    acc_enabled = "true" if gpu else "false"
    provider = "wgpu" if gpu else "inprocess"
    jit_enabled = "true" if jit else "false"
    content = (
        f'[package]\n'
        f'name = "{name}"\n'
        f'version = "0.1.0"\n\n'
        f'[sources]\n'
        f'roots = [{roots_toml}]\n\n'
        f'[runtime.language]\n'
        f'compat = "{compat}"\n\n'
        f'[runtime.jit]\n'
        f'enabled = {jit_enabled}\n'
        f'optimization_level = "speed"\n\n'
        f'[runtime.accelerate]\n'
        f'enabled = {acc_enabled}\n'
        f'provider = "{provider}"\n'
        f'allow_inprocess_fallback = true\n'
        f'wgpu_power_preference = "high-performance"\n\n'
        f'[runtime.plotting]\n'
        f'mode = "headless"\n'
        f'force_headless = true\n'
    )
    toml_path = directory / "runmat.toml"
    toml_path.write_text(content, encoding="utf-8")
    return toml_path


def m_quote(s: str) -> str:
    return "'" + s.replace("\\", "/").replace("'", "''") + "'"


def _safe_cmd_output(cmd: list[str], env: dict[str, str] | None = None, timeout: int = 20) -> str:
    try:
        p = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        txt = (p.stdout or p.stderr or "").strip()
        return txt.splitlines()[0].strip() if txt else f"exit={p.returncode}"
    except Exception as exc:
        return f"error: {exc}"


def _collect_hardware_info() -> dict[str, Any]:
    info: dict[str, Any] = {}
    sys_name = platform.system()
    if sys_name == "Windows":
        ps = (
            "$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed; "
            "$cs = Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory; "
            "$gpu = Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion; "
            "@{ cpu = $cpu; ram_bytes = $cs.TotalPhysicalMemory; gpus = @($gpu) } | ConvertTo-Json -Depth 4"
        )
        try:
            p = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
            )
            if p.returncode == 0 and p.stdout.strip():
                info = json.loads(p.stdout)
        except Exception:
            pass
    elif sys_name == "Linux":
        try:
            cpu_name = platform.processor() or "Unknown CPU"
            cpuinfo = Path("/proc/cpuinfo")
            if cpuinfo.is_file():
                for ln in cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines():
                    if ln.startswith("model name") and ":" in ln:
                        cpu_name = ln.split(":", 1)[1].strip()
                        break
            ram_bytes = 0
            meminfo = Path("/proc/meminfo")
            if meminfo.is_file():
                for ln in meminfo.read_text(encoding="utf-8", errors="replace").splitlines():
                    if ln.startswith("MemTotal:"):
                        kb = int(ln.split()[1])
                        ram_bytes = kb * 1024
                        break
            info = {
                "cpu": {
                    "Name": cpu_name,
                    "NumberOfCores": os.cpu_count() or 0,
                    "NumberOfLogicalProcessors": os.cpu_count() or 0,
                },
                "ram_bytes": ram_bytes,
                "gpus": [],
            }
        except Exception:
            pass
    elif sys_name == "Darwin":
        try:
            cpu_name = _safe_cmd_output(["sysctl", "-n", "machdep.cpu.brand_string"])
            mem_raw = _safe_cmd_output(["sysctl", "-n", "hw.memsize"])
            phys = _safe_cmd_output(["sysctl", "-n", "hw.physicalcpu"])
            logi = _safe_cmd_output(["sysctl", "-n", "hw.logicalcpu"])
            info = {
                "cpu": {
                    "Name": cpu_name,
                    "NumberOfCores": int(phys) if phys.isdigit() else (os.cpu_count() or 0),
                    "NumberOfLogicalProcessors": int(logi) if logi.isdigit() else (os.cpu_count() or 0),
                },
                "ram_bytes": int(mem_raw) if mem_raw.isdigit() else 0,
                "gpus": [],
            }
        except Exception:
            pass
    return info


def collect_environment_info(inv: EngineInventory) -> dict[str, Any]:
    hw = _collect_hardware_info()
    engines_meta: dict[str, Any] = {}

    if inv.numkit_exe:
        engines_meta["numkit"] = {
            "binary": inv.numkit_exe.name,
            "version": _safe_cmd_output([str(inv.numkit_exe), "--version"]),
            "size_mb": round(inv.numkit_exe.stat().st_size / (1024 * 1024), 2),
        }
    if inv.numkit_codegen_exe:
        engines_meta["numkit_codegen"] = {
            "binary": inv.numkit_codegen_exe.name,
            "size_mb": round(inv.numkit_codegen_exe.stat().st_size / (1024 * 1024), 2),
        }
    if inv.runmat_exe:
        env = runmat_env(inv)
        engines_meta["runmat"] = {
            "binary": inv.runmat_exe.name,
            "version": _safe_cmd_output([str(inv.runmat_exe), "--version"], env=env),
            "size_mb": round(inv.runmat_exe.stat().st_size / (1024 * 1024), 2),
        }
    if inv.matlab_exe:
        try:
            p = subprocess.run(
                [str(inv.matlab_exe), "-batch", "fprintf('__ML_VER__ R%s\\n', version('-release'))"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=45,
            )
            ver_str = "R2025b"
            for ln in (p.stdout or "").splitlines():
                if "__ML_VER__ " in ln:
                    ver_str = ln.split("__ML_VER__ ", 1)[1].strip()
                    break
        except Exception:
            ver_str = "R2025b"
        engines_meta["matlab"] = {
            "binary": inv.matlab_exe.name,
            "version": ver_str,
        }

    return {
        "schema_version": 1,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "hardware": hw,
        "engines": engines_meta,
    }


def run_engine_script(
    inv: EngineInventory,
    engine: str,
    script_path: Path,
    cwd: Path,
    *,
    timeout_s: int = 120,
    extra_env: dict[str, str] | None = None,
) -> tuple[int, str, str, float]:
    """Execute a script under a specific engine label and return (rc, stdout, stderr, wall_ms)."""
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)

    if engine == "numkit":
        assert inv.numkit_exe is not None
        cmd = [str(inv.numkit_exe), str(script_path)]
    elif engine == "numkit-aot-run":
        assert inv.numkit_exe is not None
        cmd = [str(inv.numkit_exe), "--aot", "--ops-kernels", str(script_path)]
    elif engine in ("runmat-cpu", "runmat-gpu"):
        assert inv.runmat_exe is not None
        toml = cwd / "runmat.toml"
        merged_extra = {"RUNMAT_CONFIG": str(toml)}
        if extra_env:
            merged_extra.update(extra_env)
        env = runmat_env(inv, merged_extra)
        cmd = [str(inv.runmat_exe), "--config", str(toml), "run", str(script_path)]
    elif engine == "matlab":
        assert inv.matlab_exe is not None
        cmd = [str(inv.matlab_exe), "-batch", f"run({m_quote(str(script_path))})"]
    else:
        raise ValueError(f"Unknown engine '{engine}'")

    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )
    wall_ms = (time.perf_counter() - t0) * 1000.0
    return proc.returncode, proc.stdout, proc.stderr, wall_ms


def copy_m_clean(src: Path, dst: Path) -> None:
    """Copy a .m file stripping any UTF-8 BOM so RunMat's lexer never fails on U+FEFF."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    text = src.read_text(encoding="utf-8-sig", errors="replace")
    dst.write_text(text, encoding="utf-8")


def write_m_clean(dst: Path, content: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(content.lstrip("\ufeff"), encoding="utf-8")

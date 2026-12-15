#!/usr/bin/env python3
"""
Shared snapshot parser and MATLAB-semantics variable comparator (`compare_var`).
Extracted from numkit/conformance (`0BSD`) so shootout has zero brittle path imports.
"""

from __future__ import annotations

import math
from typing import Any


def _encode_num_token(tok: str) -> float | str:
    if tok in ("NaN", "Inf", "-Inf", "-0.0"):
        return tok
    try:
        return float(tok)
    except ValueError:
        return "NaN"


def _decode_num(val: float | str) -> tuple[str, float]:
    if val == "NaN":
        return ("nan", math.nan)
    if val == "Inf":
        return ("inf", math.inf)
    if val == "-Inf":
        return ("-inf", -math.inf)
    if val == "-0.0":
        return ("-0.0", -0.0)
    return ("num", float(val))


def parse_var_stream(lines: list[str], start: int) -> tuple[str, dict[str, Any], int]:
    header = lines[start].strip()
    var_name = header[len("__VAR_BEGIN__ "):].strip()
    i = start + 1
    n_lines = len(lines)
    v: dict[str, Any] = {}
    while i < n_lines:
        ln = lines[i].strip()
        if ln == "__VAR_END__":
            return var_name, v, i + 1
        if ln.startswith("CLASS "):
            v["class"] = ln[6:].strip()
            i += 1
        elif ln.startswith("SIZE "):
            parts = [int(x) for x in ln.split()[1:]]
            nd = parts[0]
            v["size"] = parts[1:1 + nd]
            i += 1
        elif ln.startswith("SPARSE "):
            v["sparse"] = bool(int(ln.split()[1]))
            i += 1
        elif ln.startswith("KIND "):
            tokens = ln.split()
            kind = tokens[1]
            v["kind"] = kind
            i += 1
            if kind == "logical":
                cnt = int(tokens[2])
                data_l: list[bool] = []
                for k in range(cnt):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated logical stream ({k}/{cnt})"
                        cnt = k
                        break
                    data_l.append(bool(int(float(lines[i + k].strip()))))
                v["data"] = data_l
                i += cnt
            elif kind == "integer":
                cnt = int(tokens[2])
                vals: list[int | str] = []
                for k in range(cnt):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated integer stream ({k}/{cnt})"
                        cnt = k
                        break
                    try:
                        iv = int(lines[i + k].strip())
                    except ValueError:
                        iv = int(float(lines[i + k].strip()))
                    vals.append(str(iv) if abs(iv) > (1 << 53) else iv)
                v["data"] = vals
                i += cnt
            elif kind == "float":
                cnt = int(tokens[2])
                isc = bool(int(tokens[3]))
                v["complex"] = isc
                if isc:
                    reals: list[Any] = []
                    imags: list[Any] = []
                    for k in range(cnt):
                        if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                            v["parse_error"] = f"truncated complex stream ({k}/{cnt})"
                            cnt = k
                            break
                        parts = lines[i + k].strip().split()
                        if len(parts) < 2:
                            v["parse_error"] = f"malformed complex pair at {k}: {lines[i + k].strip()!r}"
                            reals.append(_encode_num_token(parts[0]) if parts else "NaN")
                            imags.append("NaN")
                        else:
                            reals.append(_encode_num_token(parts[0]))
                            imags.append(_encode_num_token(parts[1]))
                    v["real"] = reals
                    v["imag"] = imags
                else:
                    fdata: list[Any] = []
                    for k in range(cnt):
                        if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                            v["parse_error"] = f"truncated float stream ({k}/{cnt})"
                            cnt = k
                            break
                        fdata.append(_encode_num_token(lines[i + k].strip()))
                    v["data"] = fdata
                i += cnt
            elif kind == "char":
                cnt = int(tokens[2])
                cps: list[int] = []
                for k in range(cnt):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated char stream ({k}/{cnt})"
                        cnt = k
                        break
                    try:
                        cps.append(int(lines[i + k].strip()))
                    except ValueError:
                        cps.append(int(float(lines[i + k].strip())))
                v["text"] = "".join(chr(c) for c in cps)
                i += cnt
            elif kind == "string":
                cnt = int(tokens[2])
                items: list[str | None] = []
                for k in range(cnt):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated string stream ({k}/{cnt})"
                        cnt = k
                        break
                    row = lines[i + k].strip()
                    if row == "MISSING":
                        items.append(None)
                    elif row.startswith("CP "):
                        parts = [int(x) for x in row.split()[1:]]
                        ncp = parts[0]
                        items.append("".join(chr(c) for c in parts[1:1 + ncp]))
                    else:
                        items.append(row)
                v["data"] = items
                i += cnt
            elif kind == "sparse_logical":
                nnz = int(tokens[2])
                trips = []
                for k in range(nnz):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated sparse_logical ({k}/{nnz})"
                        nnz = k
                        break
                    r_s, c_s, val_s = lines[i + k].strip().split()
                    trips.append([int(r_s), int(c_s), bool(int(val_s))])
                v["triplets"] = trips
                i += nnz
            elif kind == "sparse_float":
                nnz = int(tokens[2])
                isc = bool(int(tokens[3]))
                v["complex"] = isc
                trips = []
                for k in range(nnz):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated sparse_float ({k}/{nnz})"
                        nnz = k
                        break
                    parts = lines[i + k].strip().split()
                    r_i, c_i = int(parts[0]), int(parts[1])
                    if isc:
                        trips.append([r_i, c_i, _encode_num_token(parts[2]), _encode_num_token(parts[3]) if len(parts) > 3 else "NaN"])
                    else:
                        trips.append([r_i, c_i, _encode_num_token(parts[2])])
                v["triplets"] = trips
                i += nnz
            elif kind == "struct":
                nf = int(tokens[3])
                fields = []
                for k in range(nf):
                    if i + k >= n_lines or lines[i + k].strip() == "__VAR_END__":
                        v["parse_error"] = f"truncated struct fields ({k}/{nf})"
                        nf = k
                        break
                    fields.append(lines[i + k].strip()[len("FIELD "):])
                v["fields"] = fields
                i += nf
            elif kind in ("cell", "object", "opaque"):
                pass
        else:
            i += 1
    return var_name, v, i


def compare_num(exp_val: float | str, act_val: float | str, tol: float) -> str | None:
    ek, ev = _decode_num(exp_val)
    ak, av = _decode_num(act_val)
    if ek == "nan":
        return None if ak == "nan" else f"expected NaN, got {act_val}"
    if ek in ("inf", "-inf"):
        return None if ak == ek else f"expected {exp_val}, got {act_val}"
    if ak in ("nan", "inf", "-inf"):
        return f"expected {exp_val}, got {act_val}"
    if ek == "-0.0" and tol == 0.0:
        return None if ak == "-0.0" else f"expected -0.0, got {act_val}"
    diff = abs(ev - av)
    scale = max(1.0, abs(ev), abs(av))
    if diff <= tol * scale:
        return None
    return f"expected {ev:.16g}, got {av:.16g} (diff={diff:.3e}, tol={tol:.1e})"


def compare_var(vname: str, exp: dict[str, Any], act: dict[str, Any], tol: float) -> list[str]:
    if act.get("parse_error"):
        return [f"{vname}: serialization error ({act['parse_error']})"]
    errs: list[str] = []
    if exp.get("class") != act.get("class"):
        return [f"{vname}: class mismatch (expected {exp.get('class')}, got {act.get('class')})"]
    if exp.get("size") != act.get("size"):
        return [f"{vname}: size mismatch (expected {exp.get('size')}, got {act.get('size')})"]
    if bool(exp.get("sparse", False)) != bool(act.get("sparse", False)):
        return [f"{vname}: sparse flag mismatch (expected {exp.get('sparse')}, got {act.get('sparse')})"]

    kind = exp.get("kind")
    if kind != act.get("kind"):
        return [f"{vname}: representation kind mismatch ({kind} vs {act.get('kind')})"]

    if kind in ("logical", "integer", "string"):
        if exp.get("data") != act.get("data"):
            for idx, (e_el, a_el) in enumerate(zip(exp.get("data", []), act.get("data", []))):
                if e_el != a_el:
                    errs.append(f"{vname}[{idx + 1}]: expected {e_el!r}, got {a_el!r}")
                    if len(errs) >= 3:
                        break
    elif kind == "char":
        if exp.get("text") != act.get("text"):
            errs.append(f"{vname}: char mismatch (expected {exp.get('text')!r}, got {act.get('text')!r})")
    elif kind == "float":
        if bool(exp.get("complex")) != bool(act.get("complex")):
            return [f"{vname}: complex flag mismatch (expected {exp.get('complex')}, got {act.get('complex')})"]
        if exp.get("complex"):
            for idx, (er, ei, ar, ai) in enumerate(
                zip(exp["real"], exp["imag"], act["real"], act["imag"])
            ):
                mr = compare_num(er, ar, tol)
                mi = compare_num(ei, ai, tol)
                if mr or mi:
                    errs.append(f"{vname}[{idx + 1}]: ({mr or 'real ok'}; {mi or 'imag ok'})")
                    if len(errs) >= 3:
                        break
        else:
            for idx, (ev, av) in enumerate(zip(exp["data"], act["data"])):
                m = compare_num(ev, av, tol)
                if m:
                    errs.append(f"{vname}[{idx + 1}]: {m}")
                    if len(errs) >= 3:
                        break
    elif kind == "sparse_logical":
        if exp.get("triplets") != act.get("triplets"):
            errs.append(f"{vname}: sparse logical triplets differ")
    elif kind == "sparse_float":
        if bool(exp.get("complex")) != bool(act.get("complex")):
            return [f"{vname}: sparse complex flag mismatch"]
        et = exp.get("triplets", [])
        at = act.get("triplets", [])
        if len(et) != len(at):
            return [f"{vname}: sparse nnz mismatch (expected {len(et)}, got {len(at)})"]
        isc = bool(exp.get("complex"))
        for idx, (erow, arow) in enumerate(zip(et, at)):
            if erow[:2] != arow[:2]:
                errs.append(f"{vname} nz#{idx + 1}: coords expected {erow[:2]}, got {arow[:2]}")
                break
            mr = compare_num(erow[2], arow[2], tol)
            mi = compare_num(erow[3], arow[3], tol) if isc else None
            if mr or mi:
                errs.append(f"{vname}({erow[0]},{erow[1]}): {mr or mi}")
                if len(errs) >= 3:
                    break
    elif kind == "struct":
        if exp.get("fields") != act.get("fields"):
            errs.append(f"{vname}: struct fieldnames mismatch (expected {exp.get('fields')}, got {act.get('fields')})")

    return errs

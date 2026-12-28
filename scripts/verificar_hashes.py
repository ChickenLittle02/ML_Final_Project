#!/usr/bin/env python3
"""Compara los hashes SHA-256 del manifiesto con los archivos del banco.

No regenera ninguna semilla. Solo lee data/banks/, manifests/ y
config/generator_v1.1.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BANKS = ROOT / "data" / "banks"
MANIFESTS = ROOT / "manifests"
CONFIG_PATH = ROOT / "config" / "generator_v1.1.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    drop_file_cache(path)
    return digest.hexdigest()


def drop_file_cache(path: Path) -> None:
    if not path.is_file():
        return
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    except (OSError, AttributeError):
        pass
    finally:
        os.close(fd)


def verify_config() -> int:
    if not CONFIG_PATH.is_file():
        print(f"falta {CONFIG_PATH}")
        return 1
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    ok = True
    if cfg.get("generator_version") != "1.1":
        print(f"configuración: versión {cfg.get('generator_version')}, se esperaba 1.1")
        ok = False
    if int(cfg.get("window_samples", -1)) != 65536:
        print(
            f"configuración: window_samples {cfg.get('window_samples')}, "
            "se esperaba 65536"
        )
        ok = False
    if int(cfg.get("samp_rate_hz", -1)) != 20_000_000:
        print(
            f"configuración: samp_rate_hz {cfg.get('samp_rate_hz')}, "
            "se esperaba 20000000"
        )
        ok = False
    if ok:
        print("configuración: versión 1.1, ventana 65536, 20 millones de muestras por segundo")
    return 0 if ok else 1


def verify_seed(seed: int) -> int:
    manifest_path = MANIFESTS / f"seed_{seed:02d}.json"
    bank = BANKS / f"seed_{seed:02d}"
    local_manifest = bank / "manifest.json"
    floor_path = bank / "floor.npy"
    if not manifest_path.is_file():
        print(f"falta {manifest_path}")
        return 1
    if not bank.is_dir():
        print(f"falta {bank}")
        return 1

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    n_bad = 0
    if manifest.get("generator_version") != "1.1":
        print(
            f"semilla {seed}: versión {manifest.get('generator_version')}, "
            "se esperaba 1.1"
        )
        n_bad += 1
    if int(manifest.get("seed")) != seed:
        print(f"semilla {seed}: el manifiesto dice {manifest.get('seed')}")
        n_bad += 1
    if manifest.get("smoke") is True:
        print(f"semilla {seed}: el manifiesto es de prueba mínima, no del banco completo")
        n_bad += 1

    if not local_manifest.is_file():
        print(f"semilla {seed}: falta {local_manifest}")
        n_bad += 1
    else:
        local = json.loads(local_manifest.read_text(encoding="utf-8"))
        if local != manifest:
            print(f"semilla {seed}: {local_manifest} no coincide con {manifest_path}")
            n_bad += 1

    if not floor_path.is_file():
        print(f"semilla {seed}: falta {floor_path}")
        n_bad += 1
    else:
        floor = np.load(floor_path)
        expected_floor = np.asarray(manifest["floor"], dtype=np.float64)
        if floor.shape != expected_floor.shape or not np.array_equal(floor, expected_floor):
            print(f"semilla {seed}: floor.npy no coincide con el piso del manifiesto")
            n_bad += 1

    n_ok = 0
    for part in manifest["partitions"].values():
        for filename, expected in part["files"].items():
            path = bank / filename
            if not path.is_file():
                print(f"semilla {seed}: falta {path}")
                n_bad += 1
                continue
            got = sha256_file(path)
            if got != expected:
                print(f"semilla {seed}: hash distinto en {filename}")
                print(f"  manifiesto {expected}")
                print(f"  archivo    {got}")
                n_bad += 1
            else:
                n_ok += 1
    if n_bad:
        print(f"semilla {seed}: {n_ok} hashes coinciden, {n_bad} fallos")
        return 1
    print(f"semilla {seed}: {n_ok} hashes coinciden, piso y manifiesto coinciden")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    status = verify_config()
    seeds = [args.seed] if args.seed is not None else list(range(11))
    for seed in seeds:
        status |= verify_seed(seed)
    return status


if __name__ == "__main__":
    sys.exit(main())

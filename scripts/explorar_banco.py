#!/usr/bin/env python3
"""Exploración ligera del banco ya generado.

No regenera semillas. Lee manifiestos, metadatos y espectrogramas con
mapas de memoria. El I/Q solo se abre para unas pocas ventanas de las
figuras y para buscar saturación en una muestra.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BANKS = ROOT / "data" / "banks"
MANIFESTS = ROOT / "manifests"
OUT_DIR = ROOT / "docs" / "figuras"
CFG = json.loads((ROOT / "config" / "generator_v1.1.json").read_text())

SEEDS = list(range(11))
PARTS = ("train", "val", "test_normal", "dev_ataques", "test_attack")
# Umbral de ocupación de esta exploración: 6 dB sobre el piso estimado.
# Queda por encima del ruido y por debajo del Wi-Fi, que la receta pone a 20 dB.
OCC_THR_DB = 6.0
# Franjas centrales del espectrograma, lejos de la caída del filtro.
CENTER_BINS = slice(12, 52)
SPEC_CHUNK = 250


def load_meta(seed: int, part: str) -> dict:
    path = BANKS / f"seed_{seed:02d}" / f"{part}_meta.npz"
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def load_spec(seed: int, part: str) -> np.ndarray:
    return np.load(BANKS / f"seed_{seed:02d}" / f"{part}_spec.npy", mmap_mode="r")


def load_iq(seed: int, part: str) -> np.ndarray:
    return np.load(BANKS / f"seed_{seed:02d}" / f"{part}_iq.npy", mmap_mode="r")


def counts_from_meta(meta: dict) -> dict:
    n = int(meta["is_attack"].shape[0])
    types = Counter(str(x) for x in meta["normal_type"])
    attacks = Counter(str(x) for x in meta["attack_type"])
    inr = meta["inr_db"]
    inr_est = meta["inr_db_estimado"]
    finite_inr = inr[np.isfinite(inr)]
    finite_est = inr_est[np.isfinite(inr_est)]
    return {
        "n": n,
        "n_attack": int(np.sum(meta["is_attack"] == 1)),
        "n_normal": int(np.sum(meta["is_attack"] == 0)),
        "normal_type": dict(types),
        "attack_type": dict(attacks),
        "inr_values": sorted({float(x) for x in finite_inr}),
        "inr_est_mean": float(np.mean(finite_est)) if finite_est.size else None,
        "inr_est_mae": (
            float(np.mean(np.abs(finite_est - finite_inr)))
            if finite_est.size and finite_est.size == finite_inr.size
            else None
        ),
        "seed_unique": sorted({int(x) for x in meta["seed"]}),
        "version_unique": sorted({str(x) for x in meta["generator_version"]}),
    }


def temporal_occupancy(window: np.ndarray) -> float:
    col = np.median(window[:, CENTER_BINS], axis=1)
    return float(np.mean(col > OCC_THR_DB))


def spec_quality_and_stats(spec: np.ndarray) -> dict:
    n = spec.shape[0]
    n_nan = 0
    n_inf = 0
    n_all_low = 0
    mins = []
    maxs = []
    means = []
    occ_cell = []
    occ_time = []
    silence_floor = []
    # Recorre por bloques para no copiar el espectrograma entero.
    for start in range(0, n, SPEC_CHUNK):
        block = np.asarray(spec[start : start + SPEC_CHUNK], dtype=np.float32)
        n_nan += int(np.isnan(block).sum())
        n_inf += int(np.isinf(block).sum())
        finite = np.isfinite(block)
        if not bool(finite.all()):
            block = np.where(finite, block, np.nan)
        mins.append(float(np.nanmin(block)))
        maxs.append(float(np.nanmax(block)))
        means.append(float(np.nanmean(block)))
        occupied = block > OCC_THR_DB
        occ_cell.append(occupied.mean(axis=(1, 2)))
        col = np.median(block[:, :, CENTER_BINS], axis=2)
        occ_time.append((col > OCC_THR_DB).mean(axis=1))
        # Ventana casi vacía: ninguna celda supera 3 dB sobre el piso.
        n_all_low += int(np.sum(np.nanmax(block, axis=(1, 2)) < 3.0))
    occ_cell = np.concatenate(occ_cell)
    occ_time = np.concatenate(occ_time)
    return {
        "n": n,
        "n_nan": n_nan,
        "n_inf": n_inf,
        "min_db": min(mins),
        "max_db": max(maxs),
        "mean_db": float(np.mean(means)),
        "occ_cell_mean": float(np.mean(occ_cell)),
        "occ_cell_p10": float(np.percentile(occ_cell, 10)),
        "occ_cell_p50": float(np.percentile(occ_cell, 50)),
        "occ_cell_p90": float(np.percentile(occ_cell, 90)),
        "occ_time_mean": float(np.mean(occ_time)),
        "n_almost_empty": n_all_low,
        "occ_cell": occ_cell,
        "occ_time": occ_time,
    }


def psd_from_iq(iq: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    nfft = CFG["stft_size"]
    frames = iq.reshape(-1, nfft)
    window = np.hanning(nfft).astype(np.float32)
    spec = np.fft.fftshift(np.fft.fft(frames * window, axis=1), axes=1)
    power = spec.real ** 2 + spec.imag ** 2
    mean_power = power.mean(axis=0)
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / CFG["samp_rate_hz"]))
    psd_db = 10.0 * np.log10(mean_power + 1e-20)
    return freqs / 1e6, psd_db


def iq_sample_stats(seed: int, part: str, indices: list[int]) -> dict:
    iq = load_iq(seed, part)
    abs_max = []
    power = []
    n_nonfinite = 0
    n_zero = 0
    for i in indices:
        w = np.asarray(iq[i])
        if not np.isfinite(w).all():
            n_nonfinite += 1
        if np.all(w == 0):
            n_zero += 1
        abs_max.append(float(np.max(np.abs(w))))
        power.append(float(np.mean(np.abs(w) ** 2)))
    return {
        "n_windows": len(indices),
        "indices": indices,
        "abs_max_max": max(abs_max),
        "abs_max_median": float(np.median(abs_max)),
        "power_median": float(np.median(power)),
        "n_nonfinite": n_nonfinite,
        "n_all_zero": n_zero,
    }


def pick_index(meta: dict, **want) -> int:
    mask = np.ones(meta["is_attack"].shape[0], dtype=bool)
    for key, value in want.items():
        col = meta[key]
        if isinstance(value, float) and math.isnan(value):
            mask &= ~np.isfinite(col)
        else:
            mask &= col == value
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        raise RuntimeError(f"no hay ventana con {want}")
    return int(idx[0])


def first_matching(meta: dict, pred) -> int:
    for i in range(meta["is_attack"].shape[0]):
        if pred(i):
            return i
    raise RuntimeError("no hubo ventana que cumpliera el criterio")


def save_figures(seed: int, picks: dict) -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    train_iq = load_iq(seed, "train")
    train_spec = load_spec(seed, "train")
    attack_spec = load_spec(seed, "test_attack")
    attack_iq = load_iq(seed, "test_attack")

    i_norm = picks["normal_wifi"]
    i_sil = picks["normal_silence"]
    i_weak = picks["weak_0_silence"]
    iq_n = np.asarray(train_iq[i_norm])
    iq_s = np.asarray(train_iq[i_sil])
    spec_n = np.asarray(train_spec[i_norm])
    spec_a = np.asarray(attack_spec[i_weak])
    iq_a = np.asarray(attack_iq[i_weak])

    freqs_mhz, psd_wifi = psd_from_iq(iq_n)
    _, psd_sil = psd_from_iq(iq_s)
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.plot(freqs_mhz, psd_sil, color="#666666", lw=1.2, label=f"silencio, train {i_sil}")
    ax.plot(freqs_mhz, psd_wifi, color="#1f4e79", lw=1.2, label=f"Wi-Fi, train {i_norm}")
    ax.set_xlabel("Frecuencia respecto de 2437 MHz (MHz)")
    ax.set_ylabel("Potencia media de la STFT (dB, escala del generador)")
    ax.set_title(f"PSD normal · semilla {seed} · partición train")
    ax.grid(True, alpha=0.3)
    ax.set_xlim(-10, 10)
    ax.legend(loc="lower right")
    fig.tight_layout()
    psd_path = OUT_DIR / f"psd_normal_seed{seed:02d}.png"
    fig.savefig(psd_path, dpi=140)
    plt.close(fig)

    extent = [0.0, 3.2768, -10.0, 10.0]

    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    im = ax.imshow(
        spec_n.T,
        origin="lower",
        aspect="auto",
        extent=extent,
        cmap="viridis",
    )
    ax.set_xlabel("Tiempo (ms)")
    ax.set_ylabel("Frecuencia respecto de 2437 MHz (MHz)")
    ax.set_title(f"Espectrograma normal · semilla {seed} · train · ventana {i_norm}")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("dB sobre el piso estimado")
    fig.tight_layout()
    spec_n_path = OUT_DIR / f"espectrograma_normal_seed{seed:02d}.png"
    fig.savefig(spec_n_path, dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    im = ax.imshow(
        spec_a.T,
        origin="lower",
        aspect="auto",
        extent=extent,
        cmap="viridis",
        vmin=-4.0,
        vmax=14.0,
    )
    ax.set_xlabel("Tiempo (ms)")
    ax.set_ylabel("Frecuencia respecto de 2437 MHz (MHz)")
    ax.set_title(
        f"Ataque débil · semilla {seed} · test_attack · ventana {i_weak} · INR 0 dB"
    )
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("dB sobre el piso estimado")
    fig.tight_layout()
    spec_a_path = OUT_DIR / f"espectrograma_ataque_debil_seed{seed:02d}.png"
    fig.savefig(spec_a_path, dpi=140)
    plt.close(fig)

    return {
        "psd": str(psd_path.relative_to(ROOT)),
        "spec_normal": str(spec_n_path.relative_to(ROOT)),
        "spec_weak": str(spec_a_path.relative_to(ROOT)),
        "normal_window": {
            "index": i_norm,
            "type": picks["normal_wifi_type"],
            "spec_min": float(spec_n.min()),
            "spec_max": float(spec_n.max()),
            "spec_mean": float(spec_n.mean()),
            "temp_occ": temporal_occupancy(spec_n),
            "iq_abs_max": float(np.max(np.abs(iq_n))),
            "psd_peak_db": float(psd_wifi.max()),
            "psd_median_db": float(np.median(psd_wifi)),
        },
        "silence_window": {
            "index": i_sil,
            "psd_median_db": float(np.median(psd_sil)),
            "psd_mid_median_db": float(np.median(psd_sil[64:192])),
        },
        "weak_window": {
            "index": i_weak,
            "normal_type": picks["weak_normal_type"],
            "inr_db": picks["weak_inr"],
            "inr_db_estimado": picks["weak_inr_est"],
            "spec_min": float(spec_a.min()),
            "spec_max": float(spec_a.max()),
            "spec_mean": float(spec_a.mean()),
            "iq_abs_max": float(np.max(np.abs(iq_a))),
        },
    }


def floor_summary(seed: int) -> dict:
    floor = np.load(BANKS / f"seed_{seed:02d}" / "floor.npy")
    # Franjas 8 a 55: zona plana del filtro, lejos de los bordes.
    mid = floor[8:56]
    edges = np.concatenate([floor[:8], floor[56:]])
    manifest = json.loads((MANIFESTS / f"seed_{seed:02d}.json").read_text())
    return {
        "floor_mid_median": float(np.median(mid)),
        "floor_mid_db": float(10.0 * np.log10(np.median(mid) + 1e-20)),
        "floor_edge_median": float(np.median(edges)),
        "floor_min": float(floor.min()),
        "floor_max": float(floor.max()),
        "capture_noise_offset_db": manifest["capture_noise_offset_db"],
        "generator_version": manifest["generator_version"],
        "counts": manifest["counts"],
    }


def silence_level(seed: int, part: str, meta: dict, spec: np.ndarray) -> dict:
    idx = np.flatnonzero(meta["normal_type"] == "silence")
    if idx.size == 0:
        return {"n": 0}
    # Muestra de hasta 200 ventanas de silencio, equiespaciadas.
    take = idx[np.linspace(0, idx.size - 1, num=min(200, idx.size), dtype=int)]
    block = np.asarray(spec[take], dtype=np.float32)
    return {
        "n_silence": int(idx.size),
        "n_sampled": int(take.size),
        "mean_db": float(block.mean()),
        "median_db": float(np.median(block)),
        "p10_db": float(np.percentile(block, 10)),
        "p90_db": float(np.percentile(block, 90)),
        "indices_sample": [int(take[0]), int(take[-1])],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "occupancy_threshold_db": OCC_THR_DB,
        "sample_seed_figures": 0,
        "seeds": {},
    }

    print("leyendo metadatos y pisos de las 11 semillas...")
    for seed in SEEDS:
        seed_rep = {"floor": floor_summary(seed), "partitions": {}}
        for part in PARTS:
            meta = load_meta(seed, part)
            seed_rep["partitions"][part] = counts_from_meta(meta)
        report["seeds"][str(seed)] = seed_rep
        print(f"  semilla {seed}: metadatos ok")

    print("midiendo espectrogramas de la semilla 0...")
    seed = 0
    spec_stats = {}
    silence_stats = {}
    for part in PARTS:
        spec = load_spec(seed, part)
        meta = load_meta(seed, part)
        stats = spec_quality_and_stats(spec)
        # Separar ocupación por tipo normal, solo en particiones normales.
        by_type = {}
        if part in ("train", "val", "test_normal"):
            for kind in ("silence", "wifi", "wifi_short"):
                idx = np.flatnonzero(meta["normal_type"] == kind)
                if idx.size:
                    by_type[kind] = {
                        "n": int(idx.size),
                        "occ_cell_mean": float(stats["occ_cell"][idx].mean()),
                        "occ_time_mean": float(stats["occ_time"][idx].mean()),
                        "occ_time_p10": float(np.percentile(stats["occ_time"][idx], 10)),
                        "occ_time_p50": float(np.percentile(stats["occ_time"][idx], 50)),
                        "occ_time_p90": float(np.percentile(stats["occ_time"][idx], 90)),
                        "mean_db": float(np.asarray(spec[idx[: min(400, idx.size)]]).mean()),
                    }
            silence_stats[part] = silence_level(seed, part, meta, spec)
        stats.pop("occ_cell")
        stats.pop("occ_time")
        stats["by_type"] = by_type
        spec_stats[part] = stats
        print(
            f"  {part}: n={stats['n']} min={stats['min_db']:.2f} "
            f"max={stats['max_db']:.2f} occ={stats['occ_cell_mean']:.3f} "
            f"empty={stats['n_almost_empty']} nan={stats['n_nan']}"
        )
        del spec

    print("comparando silencio y ocupación de train entre semillas...")
    cross = {}
    for seed in SEEDS:
        meta = load_meta(seed, "train")
        spec = load_spec(seed, "train")
        stats = spec_quality_and_stats(spec)
        sil = silence_level(seed, "train", meta, spec)
        wifi_idx = np.flatnonzero(meta["normal_type"] == "wifi")
        wifi_occ = float(stats["occ_cell"][wifi_idx].mean()) if wifi_idx.size else None
        # Deriva dentro de train: media de las primeras 200 y las últimas 200.
        first = float(np.asarray(spec[:200]).mean())
        last = float(np.asarray(spec[-200:]).mean())
        cross[str(seed)] = {
            "train_mean_db": stats["mean_db"],
            "train_occ_cell_mean": stats["occ_cell_mean"],
            "wifi_occ_cell_mean": wifi_occ,
            "silence": sil,
            "first_200_mean_db": first,
            "last_200_mean_db": last,
            "n_almost_empty": stats["n_almost_empty"],
            "max_db": stats["max_db"],
            "min_db": stats["min_db"],
        }
        print(
            f"  semilla {seed}: train mean {stats['mean_db']:.2f} dB, "
            f"silencio {sil.get('median_db', float('nan')):.2f} dB, "
            f"wifi occ {wifi_occ:.3f}"
        )
        del spec

    print("muestra de I/Q de la semilla 0...")
    iq_checks = {}
    rng = np.random.default_rng(0)
    for part, n in (
        ("train", 6000),
        ("val", 2000),
        ("test_normal", 3060),
        ("dev_ataques", 300),
        ("test_attack", 2940),
    ):
        idx = sorted(set([0, n // 2, n - 1] + rng.choice(n, size=12, replace=False).tolist()))
        iq_checks[part] = iq_sample_stats(0, part, idx)

    print("eligiendo ventanas de las figuras...")
    train_meta = load_meta(0, "train")
    attack_meta = load_meta(0, "test_attack")
    i_wifi = first_matching(
        train_meta,
        lambda i: train_meta["normal_type"][i] == "wifi" and train_meta["is_attack"][i] == 0,
    )
    i_sil = first_matching(
        train_meta,
        lambda i: train_meta["normal_type"][i] == "silence" and train_meta["is_attack"][i] == 0,
    )
    i_weak = first_matching(
        attack_meta,
        lambda i: attack_meta["attack_type"][i] == "weak"
        and float(attack_meta["inr_db"][i]) == 0.0
        and attack_meta["normal_type"][i] == "silence",
    )
    i_weak_m10 = first_matching(
        attack_meta,
        lambda i: attack_meta["attack_type"][i] == "weak"
        and float(attack_meta["inr_db"][i]) == -10.0
        and attack_meta["normal_type"][i] == "silence",
    )
    picks = {
        "normal_wifi": i_wifi,
        "normal_wifi_type": str(train_meta["normal_type"][i_wifi]),
        "normal_silence": i_sil,
        "weak_0_silence": i_weak,
        "weak_m10_silence": i_weak_m10,
        "weak_normal_type": str(attack_meta["normal_type"][i_weak]),
        "weak_inr": float(attack_meta["inr_db"][i_weak]),
        "weak_inr_est": float(attack_meta["inr_db_estimado"][i_weak]),
        "weak_m10_inr_est": float(attack_meta["inr_db_estimado"][i_weak_m10]),
    }
    figures = save_figures(0, picks)

    # Conteos agregados de ataques y desbalance, semilla 0 y suma 1-10.
    def attack_table(seed: int) -> dict:
        meta = load_meta(seed, "test_attack")
        table = {}
        for family in CFG["attack_families"]:
            table[family] = {}
            for inr in CFG["inr_db_test"]:
                n = int(
                    np.sum(
                        (meta["attack_type"] == family)
                        & np.isclose(meta["inr_db"], inr)
                    )
                )
                table[family][str(inr)] = n
        return table

    report["seed0_spec"] = spec_stats
    report["seed0_silence"] = silence_stats
    report["seed0_iq_sample"] = iq_checks
    report["cross_seed_train"] = cross
    report["seed0_attack_table"] = attack_table(0)
    report["figures"] = figures
    report["picks"] = picks

    # Totales de las 11 semillas, a partir de manifiestos.
    totals = Counter()
    for seed in SEEDS:
        for part, n in report["seeds"][str(seed)]["floor"]["counts"].items():
            if part in ("per_combo_test", "per_combo_dev"):
                continue
            totals[part] += n
    report["totals_11_seeds"] = dict(totals)
    report["windows_per_seed"] = 6000 + 2000 + 3060 + 300 + 2940

    out_json = OUT_DIR / "exploracion_banco.json"
    # El JSON no guarda arreglos grandes.
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"escrito {out_json}")
    print(json.dumps(figures, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

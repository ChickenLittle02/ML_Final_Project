#!/usr/bin/env python3
"""Genera el banco de una semilla del canal Wi-Fi cubano simulado.

    export PYTHONNOUSERSITE=1
    /usr/bin/python3 scripts/generate_dataset.py --seed 0
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import mmap
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from wifi_source import MAC_OVERHEAD, WifiBurstSource  # noqa: E402

CONFIG_PATH = ROOT / "config" / "generator_v1.1.json"
NORMAL_TYPES = ("silence", "wifi", "wifi_short")
ATTACK_FAMILIES = ("tone", "broadband", "sweep", "partial", "pulse", "weak")


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def db_to_amp(db: float) -> float:
    return float(10 ** (db / 20.0))


def mean_power(x: np.ndarray) -> float:
    if x.size == 0:
        return 0.0
    return float(np.mean(np.abs(x) ** 2))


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


def drop_tree_cache(folder: Path) -> None:
    if not folder.exists():
        return
    for path in folder.rglob("*"):
        if path.is_file():
            drop_file_cache(path)


def mem_available_gib() -> float:
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / (1024 * 1024)
    except OSError:
        return float("nan")
    return float("nan")


def noise_filter_gain(freqs: np.ndarray, cfg: dict) -> np.ndarray:
    mag = np.abs(freqs)
    gain = np.ones_like(freqs, dtype=np.float64)
    edge = cfg["bandwidth_hz"] / 2.0
    flat = cfg["noise_flat_hz"]
    drop = cfg["noise_edge_drop_db"]
    slope = (mag > flat) & (mag <= edge)
    gain[slope] = 10 ** ((-(mag[slope] - flat) / (edge - flat) * drop) / 20.0)
    gain[mag > edge] = 10 ** (-drop / 20.0)
    return gain


def make_noise(n: int, rng: np.random.Generator, cfg: dict, gain_db: float) -> np.ndarray:
    raw = rng.normal(size=n) + 1j * rng.normal(size=n)
    spec = np.fft.fft(raw)
    freqs = np.fft.fftfreq(n, d=1.0 / cfg["samp_rate_hz"])
    shaped = np.fft.ifft(spec * noise_filter_gain(freqs, cfg))
    power = mean_power(shaped)
    if power <= 0:
        raise RuntimeError("el ruido salió sin potencia")
    shaped = shaped / math.sqrt(power)
    shaped *= db_to_amp(gain_db)
    return shaped.astype(np.complex64)


def stft_power(iq: np.ndarray, cfg: dict) -> np.ndarray:
    n = cfg["stft_size"]
    frames = iq.reshape(-1, n)
    window = np.hanning(n).astype(np.float32)
    spec = np.fft.fftshift(np.fft.fft(frames * window, axis=1), axes=1)
    return (spec.real ** 2 + spec.imag ** 2).astype(np.float64)


def reduce_freq(power_256: np.ndarray) -> np.ndarray:
    return power_256.reshape(power_256.shape[0], 64, 4).sum(axis=2)


def spectrogram_64(iq: np.ndarray, cfg: dict, floor_lin: np.ndarray) -> np.ndarray:
    power = stft_power(iq, cfg)
    freq64 = reduce_freq(power)
    time64 = freq64.reshape(64, 4, 64).max(axis=1)
    db = 10.0 * np.log10(time64 + 1e-20)
    return (db - 10.0 * np.log10(floor_lin + 1e-20)).astype(np.float32)


def gap_mask_frames(occupied: np.ndarray, cfg: dict) -> np.ndarray:
    frames = occupied.reshape(-1, cfg["stft_size"])
    return ~np.any(frames, axis=1)


def band_power(x: np.ndarray, center_hz: float, bw_hz: float, fs: float) -> float:
    spec = np.fft.fftshift(np.fft.fft(x))
    freqs = np.fft.fftshift(np.fft.fftfreq(x.size, d=1.0 / fs))
    half = max(bw_hz, 1.0) / 2.0
    mask = (freqs >= center_hz - half) & (freqs <= center_hz + half)
    if not np.any(mask):
        return mean_power(x)
    # Potencia media de la banda, referida a toda la ventana.
    return float(np.sum(np.abs(spec[mask]) ** 2) / (x.size ** 2))


def n0_from_noise(noise: np.ndarray, fs: float) -> float:
    return mean_power(noise) / fs


def scale_to_power(wave: np.ndarray, target_power: float) -> np.ndarray:
    power = mean_power(wave)
    if power <= 0 or target_power <= 0:
        return np.zeros_like(wave)
    return (wave * math.sqrt(target_power / power)).astype(np.complex64)


def freq_shift(wave: np.ndarray, freq_hz: float, fs: float) -> np.ndarray:
    n = np.arange(wave.size, dtype=np.float64)
    osc = np.exp(1j * 2.0 * np.pi * freq_hz * n / fs).astype(np.complex64)
    return (wave * osc).astype(np.complex64)


def place_bursts(
    wifi: WifiBurstSource,
    rng: np.random.Generator,
    cfg: dict,
    occupancy: float,
) -> tuple[np.ndarray, np.ndarray]:
    n = cfg["window_samples"]
    fs = cfg["samp_rate_hz"]
    target = int(round(occupancy * n))
    canvas = np.zeros(n, dtype=np.complex64)
    occupied = np.zeros(n, dtype=bool)
    cursor = int(rng.integers(0, max(1, n // 20)))
    filled = 0
    guard = 0
    while filled < target and cursor < n and guard < 40:
        guard += 1
        psdu = int(rng.integers(cfg["psdu_min_bytes"], cfg["psdu_max_bytes"] + 1))
        payload = rng.integers(0, 256, size=psdu - MAC_OVERHEAD, dtype=np.uint8)
        burst = wifi.generate(psdu, payload)
        if cursor + burst.size > n:
            break
        canvas[cursor : cursor + burst.size] += burst
        occupied[cursor : cursor + burst.size] = True
        filled += burst.size
        gap_us = float(rng.uniform(20.0, 180.0))
        cursor += burst.size + int(round(gap_us * 1e-6 * fs))
    return canvas, occupied


def make_short_range(
    rng: np.random.Generator,
    cfg: dict,
    noise_power: float,
) -> tuple[np.ndarray, np.ndarray]:
    n = cfg["window_samples"]
    fs = cfg["samp_rate_hz"]
    dwell = int(round(cfg["short_range_dwell_s"] * fs))
    canvas = np.zeros(n, dtype=np.complex64)
    occupied = np.zeros(n, dtype=bool)
    # Saltos de 1 MHz en 2402–2480 MHz, como una PAN de 2,4 GHz.
    hops = 2402e6 + 1e6 * rng.integers(0, 79, size=int(math.ceil(n / dwell)))
    center = cfg["channel_hz"]
    half_obs = cfg["bandwidth_hz"] / 2.0
    half_bw = cfg["short_range_bw_hz"] / 2.0
    target = noise_power * (10 ** (cfg["short_range_snr_db"] / 10.0))
    t = 0
    for hop in hops:
        if t >= n:
            break
        end = min(n, t + dwell)
        offset = hop - center
        if abs(offset) + half_bw <= half_obs + 1.0:
            length = end - t
            baseband = rng.normal(size=length) + 1j * rng.normal(size=length)
            freqs = np.fft.fftfreq(length, d=1.0 / fs)
            spec = np.fft.fft(baseband)
            spec[np.abs(freqs) > half_bw] = 0
            wave = np.fft.ifft(spec).astype(np.complex64)
            wave = scale_to_power(wave, target)
            canvas[t:end] += freq_shift(wave, offset, fs)
            occupied[t:end] = True
        t = end
    return canvas, occupied


def attack_bandwidth(kind: str, cfg: dict) -> float:
    bin_hz = cfg["bandwidth_hz"] / cfg["spec_size"]
    widths = {
        "tone": bin_hz,
        "broadband": 16e6,
        "sweep": 5e6,
        "partial": 4e6,
        "pulse": bin_hz,
        "weak": 2e6,
    }
    return max(widths[kind], bin_hz)


def make_attack(kind: str, rng: np.random.Generator, cfg: dict) -> tuple[np.ndarray, dict]:
    n = cfg["window_samples"]
    fs = cfg["samp_rate_hz"]
    t = np.arange(n, dtype=np.float64) / fs
    meta = {"center_hz": 0.0, "ba_hz": attack_bandwidth(kind, cfg)}
    wave = np.zeros(n, dtype=np.complex64)

    if kind == "tone":
        freq = float(rng.uniform(-8e6, 8e6))
        wave = np.exp(1j * 2.0 * np.pi * freq * t).astype(np.complex64)
        meta["center_hz"] = freq
    elif kind == "broadband":
        raw = rng.normal(size=n) + 1j * rng.normal(size=n)
        freqs = np.fft.fftfreq(n, d=1.0 / fs)
        spec = np.fft.fft(raw)
        spec[np.abs(freqs) > 8e6] = 0
        wave = np.fft.ifft(spec).astype(np.complex64)
        meta["center_hz"] = 0.0
    elif kind == "sweep":
        start = float(rng.uniform(-8e6, 3e6))
        freq = start + (5e6 * t / t[-1])
        phase = 2.0 * np.pi * np.cumsum(freq) / fs
        wave = np.exp(1j * phase).astype(np.complex64)
        meta["center_hz"] = start + 2.5e6
    elif kind == "partial":
        center = float(rng.uniform(-6e6, 6e6))
        raw = rng.normal(size=n) + 1j * rng.normal(size=n)
        wave = freq_shift(
            np.fft.ifft(
                np.fft.fft(raw) * (np.abs(np.fft.fftfreq(n, d=1.0 / fs)) <= 2e6)
            ).astype(np.complex64),
            center,
            fs,
        )
        meta["center_hz"] = center
    elif kind == "pulse":
        freq = float(rng.uniform(-8e6, 8e6))
        width = int(rng.integers(1024, 4097))  # 51,2–204,8 µs
        period = 8192  # 409,6 µs
        tone = np.exp(1j * 2.0 * np.pi * freq * t).astype(np.complex64)
        mask = np.zeros(n, dtype=bool)
        start = int(rng.integers(0, period))
        while start < n:
            mask[start : min(n, start + width)] = True
            start += period
        wave = tone * mask.astype(np.float32)
        meta["center_hz"] = freq
        meta["pulse_present"] = bool(np.any(mask))
    elif kind == "weak":
        center = float(rng.uniform(-8e6, 8e6))
        raw = rng.normal(size=n) + 1j * rng.normal(size=n)
        wave = freq_shift(
            np.fft.ifft(
                np.fft.fft(raw) * (np.abs(np.fft.fftfreq(n, d=1.0 / fs)) <= 1e6)
            ).astype(np.complex64),
            center,
            fs,
        )
        meta["center_hz"] = center
    else:
        raise ValueError(kind)
    return wave.astype(np.complex64), meta


def apply_attack(
    normal_iq: np.ndarray,
    noise: np.ndarray,
    wifi_iq: np.ndarray,
    kind: str,
    inr_db: float,
    rng: np.random.Generator,
    cfg: dict,
) -> tuple[np.ndarray, dict]:
    attack, meta = make_attack(kind, rng, cfg)
    ba = meta["ba_hz"]
    n0 = n0_from_noise(noise, cfg["samp_rate_hz"])
    pa = mean_power(attack)
    if pa <= 0:
        raise RuntimeError("el ataque salió sin potencia")
    gain = math.sqrt((10 ** (inr_db / 10.0)) * n0 * ba / pa)
    scaled = (attack * gain).astype(np.complex64)
    mixed = (normal_iq + scaled).astype(np.complex64)
    wifi_power = mean_power(wifi_iq)
    attack_power = mean_power(scaled)
    isr_db = 10.0 * math.log10(attack_power / wifi_power) if wifi_power > 0 else np.nan
    # Piso estimado se completa después, cuando ya existe el piso de entrenamiento.
    meta.update(
        {
            "inr_db": float(inr_db),
            "isr_db": float(isr_db) if np.isfinite(isr_db) else np.nan,
            "n0": float(n0),
            "pa": float(attack_power),
            "ba_hz": float(ba),
        }
    )
    return mixed, meta


def choose_normal_type(rng: np.random.Generator, cfg: dict) -> str:
    u = float(rng.random())
    if u < cfg["mix"]["silence"]:
        return "silence"
    if u < cfg["mix"]["silence"] + cfg["mix"]["wifi"]:
        return "wifi"
    return "wifi_short"


def build_normal_window(
    wifi: WifiBurstSource,
    rng: np.random.Generator,
    cfg: dict,
    capture_db: float,
) -> dict:
    n = cfg["window_samples"]
    fs = cfg["samp_rate_hz"]
    kind = choose_normal_type(rng, cfg)
    window_db = float(rng.uniform(-cfg["noise_window_db"], cfg["noise_window_db"]))
    noise = make_noise(n, rng, cfg, capture_db + window_db)
    wifi_iq = np.zeros(n, dtype=np.complex64)
    occupied = np.zeros(n, dtype=bool)
    adjacent = False

    if kind != "silence":
        occupancy = float(rng.uniform(cfg["occupancy_min"], cfg["occupancy_max"]))
        burst, burst_occ = place_bursts(wifi, rng, cfg, occupancy)
        target = mean_power(noise) * (10 ** (cfg["wifi_snr_db"] / 10.0))
        active = burst_occ
        if np.any(active):
            wifi_iq[active] = scale_to_power(burst[active], target)
            occupied |= burst_occ
        if float(rng.random()) < cfg["mix"]["adjacent_of_wifi"]:
            adj, adj_occ = place_bursts(wifi, rng, cfg, occupancy)
            offset = cfg["adjacent_offset_hz"] * (1 if rng.random() < 0.5 else -1)
            adj = freq_shift(adj, offset, fs)
            if np.any(adj_occ):
                weaker = target / (10 ** (cfg["adjacent_below_wifi_db"] / 10.0))
                wifi_iq[adj_occ] += scale_to_power(adj[adj_occ], weaker)
                occupied |= adj_occ
                adjacent = True
        if kind == "wifi_short":
            hop, hop_occ = make_short_range(rng, cfg, mean_power(noise))
            wifi_iq += hop
            occupied |= hop_occ

    iq = (wifi_iq + noise).astype(np.complex64)
    return {
        "iq": iq,
        "noise": noise,
        "wifi": wifi_iq,
        "occupied": occupied,
        "normal_type": kind,
        "adjacent": adjacent,
        "noise_power": mean_power(noise),
    }


def empty_meta(n: int) -> dict:
    return {
        "is_attack": np.zeros(n, dtype=np.int8),
        "normal_type": np.array(["silence"] * n, dtype="<U16"),
        "attack_type": np.array(["none"] * n, dtype="<U16"),
        "inr_db": np.full(n, np.nan, dtype=np.float32),
        "inr_db_estimado": np.full(n, np.nan, dtype=np.float32),
        "isr_db": np.full(n, np.nan, dtype=np.float32),
        "seed": np.zeros(n, dtype=np.int16),
        "generator_version": np.array(["1.1"] * n, dtype="<U8"),
    }


def accumulate_gap_power(iq: np.ndarray, occupied: np.ndarray, cfg: dict, collected: list) -> None:
    freq64 = reduce_freq(stft_power(iq, cfg))
    selected = freq64[gap_mask_frames(occupied, cfg)]
    if selected.size == 0:
        return
    for k in range(64):
        collected[k].append(selected[:, k].astype(np.float64, copy=False))


def estimate_floor(collected: list) -> np.ndarray:
    floor = np.zeros(64, dtype=np.float64)
    for k in range(64):
        if not collected[k]:
            raise RuntimeError("no hubo huecos para estimar el piso")
        floor[k] = float(np.median(np.concatenate(collected[k])))
    return floor


def estimated_inr(noise_floor: np.ndarray, attack_meta: dict, cfg: dict) -> float:
    # Pasa el piso lineal de 64 franjas a una N0 aproximada de la banda del ataque.
    bin_hz = cfg["bandwidth_hz"] / cfg["spec_size"]
    centers = (np.arange(64) - 31.5) * bin_hz
    half = attack_meta["ba_hz"] / 2.0
    mask = np.abs(centers - attack_meta["center_hz"]) <= half + bin_hz
    if not np.any(mask):
        mask = np.ones(64, dtype=bool)
    pn = float(np.median(noise_floor[mask]))
    # El piso está en potencia de franja de 312,5 kHz. N0 ≈ P_bin / bin_hz.
    n0_est = pn / bin_hz
    if n0_est <= 0 or attack_meta["pa"] <= 0:
        return float("nan")
    return 10.0 * math.log10(attack_meta["pa"] / (n0_est * attack_meta["ba_hz"]))


def close_memmap(arr) -> None:
    if arr is None:
        return
    try:
        arr.flush()
    except (ValueError, OSError, AttributeError):
        pass
    mapping = getattr(arr, "_mmap", None)
    if mapping is not None:
        try:
            mapping.close()
        except (ValueError, OSError, BufferError):
            pass


def release_memmap_pages(arr) -> None:
    if arr is None:
        return
    try:
        arr.flush()
    except (ValueError, OSError, AttributeError):
        return
    mapping = getattr(arr, "_mmap", None)
    if mapping is None or not hasattr(mapping, "madvise"):
        return
    try:
        mapping.madvise(mmap.MADV_DONTNEED)
    except (OSError, ValueError, AttributeError):
        pass


class PartitionWriter:
    def __init__(
        self,
        folder: Path,
        name: str,
        n: int,
        cfg: dict,
        iq_path: Path | None = None,
        write_iq: bool = True,
    ):
        folder.mkdir(parents=True, exist_ok=True)
        self.n = n
        self.name = name
        self.folder = folder
        self.write_iq = write_iq
        self.iq_path = Path(iq_path) if iq_path is not None else folder / f"{name}_iq.npy"
        self.iq = np.lib.format.open_memmap(
            self.iq_path,
            mode="w+" if write_iq else "r+",
            dtype=np.complex64,
            shape=(n, cfg["window_samples"]),
        )
        self.spec = np.lib.format.open_memmap(
            folder / f"{name}_spec.npy",
            mode="w+",
            dtype=np.float32,
            shape=(n, cfg["spec_size"], cfg["spec_size"]),
        )
        self.meta = empty_meta(n)
        self.i = 0

    def add(self, iq, spec, meta_row: dict) -> None:
        i = self.i
        if self.write_iq:
            self.iq[i] = iq
        self.spec[i] = spec
        for key, value in meta_row.items():
            self.meta[key][i] = value
        self.i += 1
        if self.i % 200 == 0 or self.i == self.n:
            self.iq.flush()
            self.spec.flush()

    def close(self, iq_name: str | None = None) -> dict:
        if self.iq is not None:
            self.iq.flush()
        self.spec.flush()
        meta_path = self.folder / f"{self.name}_meta.npz"
        np.savez(meta_path, **self.meta)
        spec_path = self.folder / f"{self.name}_spec.npz"
        np.savez(spec_path, spec=np.asarray(self.spec), **self.meta)
        close_memmap(self.iq)
        close_memmap(self.spec)
        self.iq = None
        self.spec = None
        iq_file = self.folder / (iq_name or f"{self.name}_iq.npy")
        files = [
            iq_file,
            self.folder / f"{self.name}_spec.npy",
            meta_path,
            spec_path,
        ]
        hashes = {path.name: sha256_file(path) for path in files}
        for path in files:
            drop_file_cache(path)
        gc.collect()
        return {
            "n": self.n,
            "files": hashes,
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Genera el banco de una semilla")
    parser.add_argument("--seed", type=int, required=True, help="Semilla 0 a 10")
    parser.add_argument("--smoke", action="store_true", help="Genera un banco mínimo de prueba")
    return parser.parse_args()


def counts_for(cfg: dict, smoke: bool) -> dict:
    if not smoke:
        return {
            "train": cfg["n_train"],
            "val": cfg["n_val"],
            "test_normal": cfg["n_test_normal"],
            "test_attack": cfg["n_test_attack"],
            "dev": cfg["n_dev"],
            "per_combo_test": cfg["attacks_per_combo_test"],
            "per_combo_dev": cfg["attacks_per_combo_dev"],
        }
    return {
        "train": 12,
        "val": 6,
        "test_normal": 6,
        "test_attack": 42,
        "dev": 6,
        "per_combo_test": 1,
        "per_combo_dev": 1,
    }


def main() -> int:
    args = parse_args()
    if args.seed < 0 or args.seed > 10:
        raise SystemExit("la semilla tiene que estar entre 0 y 10")
    os.environ.setdefault("PYTHONNOUSERSITE", "1")
    cfg = load_config()
    counts = counts_for(cfg, args.smoke)
    rng = np.random.default_rng(args.seed)
    banks_root = ROOT / ("data/smoke" if args.smoke else "data/banks")
    out = banks_root / f"seed_{args.seed:02d}"
    drop_tree_cache(banks_root)
    gc.collect()
    print(f"memoria disponible al empezar: {mem_available_gib():.2f} GiB")
    if out.exists():
        for path in out.glob("*"):
            path.unlink()
    out.mkdir(parents=True, exist_ok=True)

    capture_db = float(rng.uniform(-cfg["noise_capture_db"], cfg["noise_capture_db"]))
    print(f"semilla {args.seed}  smoke={args.smoke}  salida={out}")
    t0 = time.time()
    wifi = WifiBurstSource(bandwidth=cfg["bandwidth_hz"], frequency=cfg["channel_hz"])

    try:
        train_iq = np.lib.format.open_memmap(
            out / "train_iq_build.npy",
            mode="w+",
            dtype=np.complex64,
            shape=(counts["train"], cfg["window_samples"]),
        )
        train_noise = np.lib.format.open_memmap(
            out / "train_noise.npy",
            mode="w+",
            dtype=np.complex64,
            shape=(counts["train"], cfg["window_samples"]),
        )
        train_types = []
        gap_power = [[] for _ in range(64)]

        print(f"generando {counts['train']} ventanas de entrenamiento...")
        for i in range(counts["train"]):
            window = build_normal_window(wifi, rng, cfg, capture_db)
            train_iq[i] = window["iq"]
            train_noise[i] = window["noise"]
            train_types.append(window["normal_type"])
            accumulate_gap_power(window["iq"], window["occupied"], cfg, gap_power)
            if (i + 1) % 200 == 0 or i + 1 == counts["train"]:
                release_memmap_pages(train_iq)
                release_memmap_pages(train_noise)
                print(f"  train {i + 1}/{counts['train']}")

        print("estimando piso con el entrenamiento...")
        floor = estimate_floor(gap_power)
        np.save(out / "floor.npy", floor.astype(np.float64))
        del gap_power
        gc.collect()
        # El ruido de entrenamiento solo hace falta otra vez en dev_ataques.
        # Si se deja mapeado mientras se guardan los espectrogramas, la RAM
        # de 7,5 GB vuelve a entrar en presión.
        close_memmap(train_noise)
        train_noise = None
        drop_file_cache(out / "train_noise.npy")
        gc.collect()

        def normal_meta(normal_type: str) -> dict:
            return {
                "is_attack": 0,
                "normal_type": normal_type,
                "attack_type": "none",
                "inr_db": np.nan,
                "inr_db_estimado": np.nan,
                "isr_db": np.nan,
                "seed": args.seed,
                "generator_version": cfg["generator_version"],
            }

        print("guardando entrenamiento...")
        # El I/Q de entrenamiento ya está en train_iq_build.npy. No se copia
        # otra vez a train_iq.npy: esa segunda copia de 3 GB llenaba la RAM.
        train_writer = PartitionWriter(
            out,
            "train",
            counts["train"],
            cfg,
            iq_path=out / "train_iq_build.npy",
            write_iq=False,
        )
        for i, normal_type in enumerate(train_types):
            spec = spectrogram_64(train_iq[i], cfg, floor)
            train_writer.add(train_iq[i], spec, normal_meta(normal_type))
            if (i + 1) % 200 == 0 or i + 1 == counts["train"]:
                release_memmap_pages(train_iq)
                print(f"  train spec {i + 1}/{counts['train']}")
        close_memmap(train_iq)
        train_iq = None
        close_memmap(train_writer.iq)
        train_writer.iq = None
        (out / "train_iq_build.npy").replace(out / "train_iq.npy")
        manifests = {"train": train_writer.close(iq_name="train_iq.npy")}
        gc.collect()

        print(f"generando {counts['val']} ventanas de validación...")
        val_writer = PartitionWriter(out, "val", counts["val"], cfg)
        for i in range(counts["val"]):
            window = build_normal_window(wifi, rng, cfg, capture_db)
            spec = spectrogram_64(window["iq"], cfg, floor)
            val_writer.add(window["iq"], spec, normal_meta(window["normal_type"]))
            if (i + 1) % 200 == 0 or i + 1 == counts["val"]:
                print(f"  val {i + 1}/{counts['val']}")
        manifests["val"] = val_writer.close()

        print(f"generando {counts['test_normal']} ventanas normales de prueba...")
        test_writer = PartitionWriter(out, "test_normal", counts["test_normal"], cfg)
        for i in range(counts["test_normal"]):
            window = build_normal_window(wifi, rng, cfg, capture_db)
            spec = spectrogram_64(window["iq"], cfg, floor)
            test_writer.add(window["iq"], spec, normal_meta(window["normal_type"]))
            if (i + 1) % 200 == 0 or i + 1 == counts["test_normal"]:
                print(f"  test normal {i + 1}/{counts['test_normal']}")
        manifests["test_normal"] = test_writer.close()

        print("generando dev_ataques...")
        train_iq = np.load(out / "train_iq.npy", mmap_mode="r")
        train_noise = np.load(out / "train_noise.npy", mmap_mode="r")
        dev_writer = PartitionWriter(out, "dev_ataques", counts["dev"], cfg)
        combos = [
            (family, inr)
            for family in cfg["dev_families"]
            for inr in cfg["inr_db_dev"]
        ]
        for family, inr in combos:
            for _ in range(counts["per_combo_dev"]):
                idx = int(rng.integers(0, counts["train"]))
                iq = np.asarray(train_iq[idx])
                noise = np.asarray(train_noise[idx])
                wifi_iq = (iq - noise).astype(np.complex64)
                mixed, meta = apply_attack(
                    iq, noise, wifi_iq, family, float(inr), rng, cfg
                )
                base = {"normal_type": train_types[idx]}
                spec = spectrogram_64(mixed, cfg, floor)
                dev_writer.add(
                    mixed,
                    spec,
                    {
                        "is_attack": 1,
                        "normal_type": base["normal_type"],
                        "attack_type": family,
                        "inr_db": meta["inr_db"],
                        "inr_db_estimado": estimated_inr(floor, meta, cfg),
                        "isr_db": meta["isr_db"],
                        "seed": args.seed,
                        "generator_version": cfg["generator_version"],
                    },
                )
        manifests["dev_ataques"] = dev_writer.close()
        close_memmap(train_iq)
        close_memmap(train_noise)
        train_iq = None
        train_noise = None
        drop_file_cache(out / "train_iq.npy")
        drop_file_cache(out / "train_noise.npy")
        (out / "train_noise.npy").unlink(missing_ok=True)
        (out / "train_iq_build.npy").unlink(missing_ok=True)

        print("generando prueba con ataques...")
        attack_writer = PartitionWriter(out, "test_attack", counts["test_attack"], cfg)
        combos = [
            (family, inr)
            for family in cfg["attack_families"]
            for inr in cfg["inr_db_test"]
        ]
        done = 0
        for family, inr in combos:
            for _ in range(counts["per_combo_test"]):
                base = build_normal_window(wifi, rng, cfg, capture_db)
                mixed, meta = apply_attack(
                    base["iq"], base["noise"], base["wifi"], family, float(inr), rng, cfg
                )
                spec = spectrogram_64(mixed, cfg, floor)
                attack_writer.add(
                    mixed,
                    spec,
                    {
                        "is_attack": 1,
                        "normal_type": base["normal_type"],
                        "attack_type": family,
                        "inr_db": meta["inr_db"],
                        "inr_db_estimado": estimated_inr(floor, meta, cfg),
                        "isr_db": meta["isr_db"],
                        "seed": args.seed,
                        "generator_version": cfg["generator_version"],
                    },
                )
                done += 1
                if done % 200 == 0 or done == counts["test_attack"]:
                    print(f"  ataques {done}/{counts['test_attack']}")
        manifests["test_attack"] = attack_writer.close()
    finally:
        wifi.close()

    manifest = {
        "seed": args.seed,
        "smoke": args.smoke,
        "generator_version": cfg["generator_version"],
        "capture_noise_offset_db": capture_db,
        "floor": floor.tolist(),
        "counts": counts,
        "partitions": manifests,
        "elapsed_s": time.time() - t0,
    }
    manifest_path = out / "manifest.json"
    with manifest_path.open("w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    repo_manifest = ROOT / "manifests" / f"seed_{args.seed:02d}{'_smoke' if args.smoke else ''}.json"
    repo_manifest.parent.mkdir(parents=True, exist_ok=True)
    with repo_manifest.open("w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")

    drop_tree_cache(out)
    gc.collect()
    print(f"listo en {manifest['elapsed_s']:.1f} s")
    print(f"manifiesto: {manifest_path}")
    print(f"memoria disponible al terminar: {mem_available_gib():.2f} GiB")
    print("caché de esta semilla soltada")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

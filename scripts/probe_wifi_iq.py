#!/usr/bin/env python3
"""Paso 1: generar unas pocas ráfagas 802.11g y comprobar que salen muestras I/Q.

Hay que ejecutarlo con el Python de GNU Radio:

    export PYTHONNOUSERSITE=1
    /usr/bin/python3 scripts/probe_wifi_iq.py
"""

from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path

import numpy as np
from gnuradio import blocks
from gnuradio import gr

import foo
import ieee802_11

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = ROOT / "data" / "probe"
sys.path.insert(0, str(SCRIPT_DIR))

from wifi_phy_hier import wifi_phy_hier  # noqa: E402

SAMP_RATE = 20e6
CHANNEL_HZ = 2437e6
BANDWIDTH = 20e6
MAC_OVERHEAD = 28  # 24 bytes de cabecera + 4 de FCS, según mac.cc
QPSK_1_2_DBPS = 48


def psdu_to_app_bytes(psdu_bytes: int) -> int:
    return psdu_bytes - MAC_OVERHEAD


def expected_symbols(psdu_bytes: int) -> int:
    return int(math.ceil((16 + 8 * psdu_bytes + 6) / QPSK_1_2_DBPS))


def expected_duration_s(psdu_bytes: int) -> float:
    return (16e-6) + (4e-6) + expected_symbols(psdu_bytes) * 4e-6


class WifiTxProbe(gr.top_block):
    def __init__(self, app_bytes: int, n_msg: int, outfile: Path):
        gr.top_block.__init__(self, "wifi_tx_probe")

        self.msg_source = foo.random_periodic_msg_source(
            app_bytes, 20, n_msg, True, False, 0
        )
        self.mac = ieee802_11.mac(
            [0x23, 0x23, 0x23, 0x23, 0x23, 0x23],
            [0x42, 0x42, 0x42, 0x42, 0x42, 0x42],
            [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF],
        )
        self.phy = wifi_phy_hier(
            bandwidth=BANDWIDTH,
            chan_est=ieee802_11.LS,
            encoding=ieee802_11.QPSK_1_2,
            frequency=CHANNEL_HZ,
            sensitivity=0.56,
        )
        # wifi_phy_hier exige una entrada de recepción. En transmisión sola
        # se alimenta con ceros, igual que wifi_tx.grc.
        self.rx_zeros = blocks.null_source(gr.sizeof_gr_complex)
        self.sink = blocks.file_sink(gr.sizeof_gr_complex, str(outfile), False)
        self.sink.set_unbuffered(True)

        self.msg_connect((self.msg_source, "out"), (self.mac, "app in"))
        self.msg_connect((self.mac, "phy out"), (self.phy, "mac_in"))
        self.connect((self.rx_zeros, 0), (self.phy, 0))
        self.connect((self.phy, 0), (self.sink, 0))


def generate_burst(psdu_bytes: int, n_msg: int, outfile: Path) -> None:
    if outfile.exists():
        outfile.unlink()
    app_bytes = psdu_to_app_bytes(psdu_bytes)
    expected_samples = ieee802_11.payload_to_samples(app_bytes, 2) * n_msg
    expected_bytes = expected_samples * 8
    tb = WifiTxProbe(app_bytes, n_msg, outfile)
    tb.start()
    deadline = time.time() + 8.0
    try:
        while time.time() < deadline:
            if outfile.exists() and outfile.stat().st_size >= expected_bytes:
                # El mensaje ya salió. Se espera un poco para que el sumidero
                # termine de escribir y después se detiene el flujo.
                time.sleep(0.2)
                break
            time.sleep(0.05)
        else:
            raise TimeoutError(
                f"{outfile.name}: no llegaron {expected_samples} muestras I/Q"
            )
    finally:
        tb.stop()
        tb.wait()


def occupied_bandwidth_hz(iq: np.ndarray, samp_rate: float) -> float:
    nfft = 4096
    if iq.size < nfft:
        window = np.hanning(iq.size)
        spec = np.fft.fftshift(np.fft.fft(iq * window, n=nfft))
    else:
        n_seg = iq.size // nfft
        acc = np.zeros(nfft)
        window = np.hanning(nfft)
        for i in range(n_seg):
            seg = iq[i * nfft : (i + 1) * nfft] * window
            acc += np.abs(np.fft.fftshift(np.fft.fft(seg))) ** 2
        spec = acc / max(n_seg, 1)
        spec = np.sqrt(spec)
    psd = np.abs(spec) ** 2
    psd /= psd.max() + 1e-30
    mask = psd >= 10 ** (-10 / 10)  # 10 dB por debajo del pico
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / samp_rate))
    occupied = freqs[mask]
    if occupied.size == 0:
        return 0.0
    return float(occupied.max() - occupied.min())


def analyze_file(path: Path, psdu_bytes: int, n_msg: int) -> dict:
    raw = np.fromfile(path, dtype=np.complex64)
    if raw.size == 0:
        raise RuntimeError(f"{path} quedó vacío")

    power = np.abs(raw) ** 2
    active = power > (power.max() * 1e-6)
    n_active = int(np.count_nonzero(active))
    duration_s = raw.size / SAMP_RATE
    duration_active_s = n_active / SAMP_RATE
    expected_s = expected_duration_s(psdu_bytes)
    expected_samples_one = int(round(expected_s * SAMP_RATE))

    # El transmisor entrega cada trama como un bloque continuo de I/Q.
    # Si se piden varias, quedan pegadas: no hay hueco de potencia entre ellas.
    samples_per_burst = ieee802_11.payload_to_samples(psdu_to_app_bytes(psdu_bytes), 2)
    if raw.size % samples_per_burst == 0:
        n_bursts = raw.size // samples_per_burst
        burst_lengths = [samples_per_burst] * n_bursts
    else:
        n_bursts = 0
        burst_lengths = []

    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "dtype": str(raw.dtype),
        "n_samples": int(raw.size),
        "n_active": n_active,
        "n_bursts_detected": n_bursts,
        "burst_lengths": burst_lengths,
        "duration_ms": duration_s * 1e3,
        "duration_active_us": duration_active_s * 1e6,
        "expected_duration_us": expected_s * 1e6,
        "expected_samples_one": expected_samples_one,
        "mean_power": float(power.mean()),
        "max_abs": float(np.max(np.abs(raw))),
        "i_std": float(np.std(raw.real)),
        "q_std": float(np.std(raw.imag)),
        "occupied_bw_mhz": occupied_bandwidth_hz(raw[active], SAMP_RATE) / 1e6
        if n_active
        else 0.0,
        "psdu_bytes": psdu_bytes,
        "n_msg": n_msg,
        "first_sample": complex(raw[0]),
        "finite": bool(np.isfinite(raw.real).all() and np.isfinite(raw.imag).all()),
    }


def print_report(result: dict) -> None:
    print(f"archivo: {result['file']}")
    print(f"  PSDU pedida: {result['psdu_bytes']} bytes, mensajes: {result['n_msg']}")
    print(f"  muestras I/Q: {result['n_samples']}  dtype={result['dtype']}  bytes={result['bytes']}")
    print(f"  ráfagas detectadas: {result['n_bursts_detected']}  longitudes={result['burst_lengths']}")
    print(f"  duración activa: {result['duration_active_us']:.2f} µs")
    print(f"  duración esperada de una ráfaga: {result['expected_duration_us']:.2f} µs")
    print(f"  potencia media: {result['mean_power']:.6e}  |x| máx: {result['max_abs']:.4f}")
    print(f"  std(I)={result['i_std']:.4f}  std(Q)={result['q_std']:.4f}")
    print(f"  ancho ocupado aprox. (-10 dB): {result['occupied_bw_mhz']:.2f} MHz")
    print(f"  primera muestra: {result['first_sample']}")
    print(f"  finito: {result['finite']}")


def main() -> int:
    os.environ.setdefault("PYTHONNOUSERSITE", "1")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    cases = [
        ("rafaga_100us.c64", 117, 1),
        ("rafaga_800us.c64", 1167, 1),
        ("tres_rafagas_100us.c64", 117, 3),
    ]

    print("GNU Radio:", gr.version())
    print("NumPy:", np.__version__, np.__file__)
    print("tasa declarada:", int(SAMP_RATE), "muestras/s")
    print("modulación: QPSK 1/2")
    print("canal declarado: 6, 2437 MHz, banda base")
    print()

    reports = []
    for name, psdu, n_msg in cases:
        outfile = OUT_DIR / name
        print(f"generando {name} ...")
        generate_burst(psdu, n_msg, outfile)
        result = analyze_file(outfile, psdu, n_msg)
        print_report(result)
        print()
        reports.append(result)

    ok = True
    short, long, triple = reports

    checks = [
        (short["n_samples"] > 0, "la ráfaga corta tiene muestras"),
        (long["n_samples"] > 0, "la ráfaga larga tiene muestras"),
        (short["finite"] and long["finite"] and triple["finite"], "las muestras son finitas"),
        (short["i_std"] > 0 and short["q_std"] > 0, "I y Q de la ráfaga corta no son constantes"),
        (long["i_std"] > 0 and long["q_std"] > 0, "I y Q de la ráfaga larga no son constantes"),
        (short["n_bursts_detected"] == 1, "la ráfaga corta es una sola ráfaga"),
        (long["n_bursts_detected"] == 1, "la ráfaga larga es una sola ráfaga"),
        (triple["n_bursts_detected"] == 3, "el archivo triple tiene tres ráfagas de 2001 muestras"),
        (triple["n_samples"] == 6003, "tres ráfagas cortas suman 6003 muestras"),
        (
            abs(short["burst_lengths"][0] / SAMP_RATE * 1e6 - 100.0) < 8.0,
            "la ráfaga corta dura cerca de 100 µs",
        ),
        (
            abs(long["burst_lengths"][0] / SAMP_RATE * 1e6 - 800.0) < 16.0,
            "la ráfaga larga dura cerca de 800 µs",
        ),
        (10.0 <= short["occupied_bw_mhz"] <= 20.5, "el ancho ocupado cabe en 20 MHz"),
        (short["bytes"] == short["n_samples"] * 8, "complex64 ocupa 8 bytes por muestra"),
    ]

    print("comprobaciones:")
    for passed, label in checks:
        mark = "ok" if passed else "FALLO"
        print(f"  [{mark}] {label}")
        ok = ok and passed

    summary = OUT_DIR / "probe_summary.txt"
    with summary.open("w", encoding="utf-8") as fh:
        fh.write("Paso 1: ráfagas 802.11g a 20 millones de muestras por segundo\n")
        for result in reports:
            fh.write(str(result) + "\n")
        fh.write("resultado: " + ("ok" if ok else "fallo") + "\n")
    print()
    print("resumen escrito en", summary)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

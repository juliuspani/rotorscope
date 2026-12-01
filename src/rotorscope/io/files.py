"""Lectura de una señal de vibración desde CSV, WAV, MAT o NPY, con errores accionables."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio
from scipy.io import wavfile

from rotorscope.api import RotorscopeError
from rotorscope.dsp import Array

FORMATS = (".csv", ".wav", ".mat", ".npy")


def _matrix(path: Path) -> tuple[np.ndarray, float | None]:
    ext = path.suffix.lower()
    if ext == ".wav":
        rate, data = wavfile.read(path)
        return np.asarray(data), float(rate)
    if ext == ".npy":
        return np.asarray(np.load(path, allow_pickle=False)), None
    if ext == ".mat":
        try:
            m = sio.loadmat(path)
        except (NotImplementedError, ValueError) as e:
            raise RotorscopeError(f"{path.name}: cannot be read as .mat ({e}). If it is MATLAB v7.3 (HDF5), "
                                  "save it with -v7 or export it to .npy/.csv.") from e
        arrays = {k: np.asarray(v) for k, v in m.items() if not k.startswith("__")}
        numeric = {k: v for k, v in arrays.items() if np.issubdtype(v.dtype, np.number) and v.ndim in (1, 2)}
        if not numeric:
            raise RotorscopeError(f"{path.name}: it contains no 1-D or 2-D numeric array.")
        return max(numeric.values(), key=lambda a: a.size), None
    if ext == ".csv":
        sep_hint = ("Rotorscope reads comma-separated CSV with a decimal point; a file with ';' separators or a "
                    "decimal comma must be converted first.")
        try:
            df = pd.read_csv(path, header=None, low_memory=False)
            if not all(pd.api.types.is_numeric_dtype(t) for t in df.dtypes):
                df = pd.read_csv(path, low_memory=False)  # primera fila = cabecera
        except (pd.errors.ParserError, UnicodeDecodeError) as e:  # ISSUES 59
            raise RotorscopeError(f"{path.name}: cannot be read as CSV ({e}). {sep_hint}") from e
        if not all(pd.api.types.is_numeric_dtype(t) for t in df.dtypes):
            raise RotorscopeError(f"{path.name}: there are non-numeric columns; keep only numbers (and an optional "
                                  f"header). {sep_hint}")
        return df.to_numpy(dtype=np.float64), None
    raise RotorscopeError(f"{path.name}: format '{ext}' is not supported. Use one of: {', '.join(FORMATS)}.")


def read_signal(path: str | Path, fs: float | None = None, channel: int | None = None) -> tuple[Array, float]:
    """Devuelve (señal 1-D en float64, fs). La fs sale del WAV o de `fs`; si hay varios canales, de `channel`."""
    p = Path(path)
    if not p.exists():
        raise RotorscopeError(f"The file '{p}' does not exist.")
    data, fs_file = _matrix(p)
    if fs_file is not None and fs is not None and not np.isclose(fs, fs_file):
        raise RotorscopeError(f"{p.name}: the WAV says fs = {fs_file:g} Hz and --fs = {fs:g} Hz. Drop --fs or fix it.")
    rate = fs_file if fs_file is not None else fs
    if rate is None:
        raise RotorscopeError(f"{p.name}: unknown sampling rate. Give it with --fs (in Hz, e.g. "
                              "--fs 42000).")
    if data.ndim == 2 and min(data.shape) == 1:
        data = data.ravel()
    if data.ndim == 2:
        if data.shape[0] < data.shape[1]:
            data = data.T  # filas = muestras
        n_ch = data.shape[1]
        if channel is None:
            hint = (" If it is a single-column CSV with a decimal comma (0,123), the comma was read as a column "
                    "separator: convert it to a decimal point first.") if p.suffix.lower() == ".csv" else ""
            raise RotorscopeError(f"{p.name}: it has {n_ch} columns/channels. Choose the vibration one with "
                                  f"--channel N (0 = the first, up to {n_ch - 1}).{hint}")
        if not 0 <= channel < n_ch:
            raise RotorscopeError(f"{p.name}: --channel {channel} does not exist; there are {n_ch} (0 to {n_ch - 1}).")
        data = data[:, channel]
    elif data.ndim != 1:
        raise RotorscopeError(f"{p.name}: the signal has {data.ndim} dimensions; 1 or 2 are expected.")
    x = np.asarray(data, dtype=np.float64)
    if not np.all(np.isfinite(x)):
        raise RotorscopeError(f"{p.name}: the signal has NaN or infinite values; clean it before analysing it.")
    return x, float(rate)

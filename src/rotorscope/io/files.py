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
            raise RotorscopeError(f"{path.name}: no se puede leer como .mat ({e}). Si es MATLAB v7.3 (HDF5), "
                                  "guárdalo con -v7 o expórtalo a .npy/.csv.") from e
        arrays = {k: np.asarray(v) for k, v in m.items() if not k.startswith("__")}
        numeric = {k: v for k, v in arrays.items() if np.issubdtype(v.dtype, np.number) and v.ndim in (1, 2)}
        if not numeric:
            raise RotorscopeError(f"{path.name}: no contiene ninguna matriz numérica 1-D o 2-D.")
        return max(numeric.values(), key=lambda a: a.size), None
    if ext == ".csv":
        df = pd.read_csv(path, header=None)
        if not all(pd.api.types.is_numeric_dtype(t) for t in df.dtypes):
            df = pd.read_csv(path)  # primera fila = cabecera
        if not all(pd.api.types.is_numeric_dtype(t) for t in df.dtypes):
            raise RotorscopeError(f"{path.name}: hay columnas no numéricas; deja solo números (y una cabecera "
                                  "opcional).")
        return df.to_numpy(dtype=np.float64), None
    raise RotorscopeError(f"{path.name}: formato '{ext}' no soportado. Usa uno de: {', '.join(FORMATS)}.")


def read_signal(path: str | Path, fs: float | None = None, channel: int | None = None) -> tuple[Array, float]:
    """Devuelve (señal 1-D en float64, fs). La fs sale del WAV o de `fs`; si hay varios canales, de `channel`."""
    p = Path(path)
    if not p.exists():
        raise RotorscopeError(f"No existe el fichero '{p}'.")
    data, fs_file = _matrix(p)
    if fs_file is not None and fs is not None and not np.isclose(fs, fs_file):
        raise RotorscopeError(f"{p.name}: el WAV dice fs = {fs_file:g} Hz y --fs = {fs:g} Hz. Quita --fs o corrígelo.")
    rate = fs_file if fs_file is not None else fs
    if rate is None:
        raise RotorscopeError(f"{p.name}: no sé la frecuencia de muestreo. Indícala con --fs (en Hz, p. ej. "
                              "--fs 42000).")
    if data.ndim == 2 and min(data.shape) == 1:
        data = data.ravel()
    if data.ndim == 2:
        if data.shape[0] < data.shape[1]:
            data = data.T  # filas = muestras
        n_ch = data.shape[1]
        if channel is None:
            raise RotorscopeError(f"{p.name}: tiene {n_ch} columnas/canales. Elige el de vibración con --channel N "
                                  f"(0 = el primero, hasta {n_ch - 1}).")
        if not 0 <= channel < n_ch:
            raise RotorscopeError(f"{p.name}: --channel {channel} no existe; hay {n_ch} (de 0 a {n_ch - 1}).")
        data = data[:, channel]
    elif data.ndim != 1:
        raise RotorscopeError(f"{p.name}: la señal tiene {data.ndim} dimensiones; se espera 1 o 2.")
    x = np.asarray(data, dtype=np.float64)
    if not np.all(np.isfinite(x)):
        raise RotorscopeError(f"{p.name}: la señal tiene valores NaN o infinitos; límpiala antes de analizarla.")
    return x, float(rate)

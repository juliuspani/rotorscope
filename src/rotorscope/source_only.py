"""Referencia "source-only": XGBoost con 9 features temporales, entrenado en CWRU y aplicado sin adaptar a otro banco.

Clases comunes: normal (0), pista interna (1), pista externa (2). Los fallos de bola de CWRU no se usan.
Entrenamiento: ventanas de 2048 muestras a 12 kHz (≈ 0,17 s). Aplicación: las MISMAS ventanas de 0,1 s que el resto
de métodos, sobre la señal remuestreada a 12 kHz (PROTOCOL.md §S3).
"""

from __future__ import annotations

from typing import Any

import numpy as np
from xgboost import XGBClassifier

from rotorscope.dsp import Array
from rotorscope.features import time_features, to_source_fs
from rotorscope.io import Recording

CLASSES = ["normal", "inner", "outer"]
TRAIN_WINDOW = 2048
XGB_PARAMS: dict[str, Any] = {"n_estimators": 200, "max_depth": 4, "learning_rate": 0.1, "subsample": 1.0,
                              "tree_method": "hist", "n_jobs": 1}


def training_set(recs: list[Recording]) -> tuple[Array, Array]:
    """Ventanas de 2048 muestras (a 12 kHz) de las grabaciones con clase común; y = índice en CLASSES."""
    X, y = [], []
    for r in recs:
        cls = "normal" if r.meta["state"] == "healthy" else str(r.meta["fault_type"])
        if cls not in CLASSES:
            continue
        x = to_source_fs(r.signal, r.fs)
        k = len(x) // TRAIN_WINDOW
        X.append(time_features(x[: k * TRAIN_WINDOW].reshape(k, TRAIN_WINDOW)))
        y.append(np.full(k, CLASSES.index(cls)))
    return np.vstack(X), np.concatenate(y)


def train(X: Array, y: Array, seed: int) -> XGBClassifier:
    """Pesos equilibrados por clase (hay muchas menos ventanas sanas que con fallo)."""
    counts = np.bincount(np.asarray(y, dtype=np.int64), minlength=len(CLASSES))
    w = (len(y) / (len(CLASSES) * counts))[y]
    model = XGBClassifier(**XGB_PARAMS, random_state=seed)
    model.fit(X, y, sample_weight=w)
    return model


def abnormality(model: XGBClassifier, tf9: Array) -> Array:
    """Score de detección por ventana: 1 − P(normal)."""
    return np.asarray(1.0 - model.predict_proba(tf9)[:, CLASSES.index("normal")], dtype=np.float64)


def predict_recording(model: XGBClassifier, tf9: Array) -> str:
    """Clase de la grabación por mayoría de ventanas (empate → orden de CLASSES)."""
    votes = np.bincount(model.predict(tf9).astype(int), minlength=len(CLASSES))
    return CLASSES[int(np.argmax(votes))]


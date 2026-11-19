"""Línea base robusta: MinCovDet sobre features sanas y score de Mahalanobis (al cuadrado)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.covariance import MinCovDet

from rotorscope.dsp import Array


@dataclass
class RobustBaseline:
    location: Array
    precision: Array

    @classmethod
    def fit(cls, X: Array, seed: int = 0) -> RobustBaseline:
        if X.shape[0] <= 2 * X.shape[1]:
            raise ValueError(f"Línea base insuficiente: {X.shape[0]} ventanas para {X.shape[1]} features")
        mcd = MinCovDet(random_state=seed).fit(X)
        return cls(np.asarray(mcd.location_), np.asarray(mcd.get_precision()))

    def score(self, X: Array) -> Array:
        d = X - self.location
        return np.asarray(np.einsum("ij,jk,ik->i", d, self.precision, d), dtype=np.float64)

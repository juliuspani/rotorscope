"""Anexo S4_v5 (Paderborn con PROTOCOL_v5) con datos sintéticos: reparto LOHO, combinado de 3 y ejecución completa."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from test_s4 import COND, _meas

from rotorscope.bench import s4, s4_v5
from rotorscope.io import paderborn


@pytest.fixture(autouse=True)
def _small(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(s4.CONFIG, "n_boot", 100)
    monkeypatch.setitem(s4.CONFIG, "conditions", [COND])
    monkeypatch.setitem(s4.CONFIG, "C_blocks", {"baseline": [1, 4], "calibration": [5, 8], "test": [9, 12]})
    s4._IDX_CACHE.clear()


def test_loho_split_and_inverter_band() -> None:
    assert s4_v5.loho_split("K001") == (["K003", "K005"], ["K002", "K004", "K006"])
    assert s4_v5.loho_split("K006") == (["K002", "K004"], ["K001", "K003", "K005"])
    for h in paderborn.HEALTHY:
        b, c = s4_v5.loho_split(h)
        assert h not in b + c and len(set(b + c)) == 5
    mask = s4_v5.allowed()
    assert mask.sum() == 7 and not mask[4]  # solo se excluye la banda 14,65–18,19 kHz (contiene 15–17 kHz)


def test_loho_combo3_and_folds() -> None:
    meas = _meas()
    agg, folds = s4_v5.scenario_loho(meas, ["combo3", "rms"], s4_v5.allowed())
    r = agg[COND]["combo3"]
    assert r.n_cal_meas == 36 and len(folds) == 12
    assert min(x.p_meas for x in r.results) >= 3 / 37 - 1e-12  # p mínima de Bonferroni con 3 detectores
    n_damaged = len(paderborn.ARTIFICIAL) + len(paderborn.REAL)
    assert len(r.results) == 6 * (1 + n_damaged) * 12
    assert set(s4_v5.fold_fpr(folds, "combo3")[COND]) == set(paderborn.HEALTHY)
    alarms = s4_v5.id_alarms(folds)
    assert len(alarms) == n_damaged * 12
    m = s4.config_metrics(r)
    assert m["p_min_measurement"] == pytest.approx(3 / 37) and m["auroc_score"]["real"] is None


def test_run_final_synthetic(tmp_path: Path) -> None:
    out = tmp_path / "s4_v5"
    msg = s4_v5.run_final(_meas(), out, "abc123", {})
    assert "conclusión" in msg
    res = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert set(res["loho"][COND]["methods"]) == set(s4_v5.CONFIG["methods"])
    assert (out / "per_window.parquet").exists() and (out / "report.md").exists()
    rep = (out / "report.md").read_text(encoding="utf-8")
    assert "NO independiente" in rep and np.isfinite(res["loho"][COND]["methods"]["combo3"]["measurement_fpr"]["mean"])

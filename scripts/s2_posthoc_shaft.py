"""Diagnóstico A POSTERIORI (descriptivo, no altera S2): pico 1x observado en el espectro de envolvente frente a la
velocidad registrada en el fichero. Uso: uv run python scripts/s2_posthoc_shaft.py → results/s2/posthoc/shaft.json"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from rotorscope.dsp import envelope_spectrum, max_sk_band
from rotorscope.io import ottawa

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    files = ottawa.find_files(ROOT / "data" / "ottawa")
    out = []
    for b in [*range(1, 11), *range(16, 21)]:
        for s in (1, 2):
            rec = ottawa.load(files[(b, s)])
            rpm = rec.meta["rpm"]
            assert isinstance(rpm, float)
            f_rec = rpm / 60.0
            f, a = envelope_spectrum(rec.signal, rec.fs, max_sk_band(rec.signal, rec.fs))
            sel = (f >= 0.9 * f_rec) & (f <= 1.1 * f_rec)
            f_obs = float(f[sel][np.argmax(a[sel])])
            out.append({"bearing": b, "state": s, "f_shaft_recorded": round(f_rec, 3), "peak_1x_observed": f_obs,
                        "diff_hz": round(f_obs - f_rec, 3), "diff_2x_hz": round(2 * (f_obs - f_rec), 3)})
    dst = ROOT / "results" / "s2" / "posthoc" / "shaft.json"
    dst.parent.mkdir(parents=True, exist_ok=True)  # en un clon nuevo la carpeta no existe (Paso 12)
    dst.write_text(json.dumps(out, indent=1))
    d = np.array([o["diff_hz"] for o in out])
    print(f"n = {len(out)}; diferencia 1x observada - registrada [Hz]: mediana {np.median(d):.2f}, "
          f"min {d.min():.2f}, max {d.max():.2f}; |dif. en 2x| > 0,5 Hz en {int(np.sum(np.abs(2 * d) > 0.5))}")


if __name__ == "__main__":
    main()

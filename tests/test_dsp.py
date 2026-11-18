import numpy as np

from rotorscope.dsp import candidate_bands, defect_multiples, envelope, envelope_spectrum, frame
from rotorscope.io import cwru


def test_envelope_recovers_am_modulator():
    fs, fc, fm = 12000.0, 3000.0, 87.0
    t = np.arange(int(2 * fs)) / fs
    mod = 1 + 0.5 * np.sin(2 * np.pi * fm * t)
    x = mod * np.sin(2 * np.pi * fc * t)
    env = envelope(x, fs, (2000.0, 4000.0))
    core = slice(2000, -2000)  # sin bordes del filtro
    assert np.corrcoef(env[core], mod[core])[0, 1] > 0.99
    f, a = envelope_spectrum(x, fs, (2000.0, 4000.0))
    sel = f > 5
    assert abs(f[sel][np.argmax(a[sel])] - fm) < 1.0


def test_bpfo_reference_cwru():
    # 6205-2RS: d = 0.3126", D = 1.537", 9 bolas → múltiplos publicados por CWRU (BPFO 3.5848, BPFI 5.4152).
    m = defect_multiples(9, 0.3126, 1.537, 0.0)
    assert abs(m["BPFO"] - cwru.DEFECT_MULTIPLES["BPFO"]) < 1e-3
    assert abs(m["BPFI"] - cwru.DEFECT_MULTIPLES["BPFI"]) < 1e-3
    assert abs(m["FTF"] - cwru.DEFECT_MULTIPLES["FTF"]) < 1e-3
    # CWRU publica "Rolling Element" = 2·BSF (la bola toca ambas pistas en cada vuelta sobre sí misma).
    assert abs(2 * m["BSF"] - cwru.DEFECT_MULTIPLES["BSF"]) < 1e-3


def test_frame_and_bands():
    x = np.arange(10_050, dtype=float)
    w = frame(x, 1000.0, 1.0)
    assert w.shape == (10, 1000) and w[1, 0] == 1000
    bands = candidate_bands(12000.0)
    assert len(bands) == 8 and bands[0][0] == 500.0 and abs(bands[-1][1] - 5400.0) < 1e-9

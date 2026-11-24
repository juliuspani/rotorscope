# Referencia de la API

```python
import numpy as np
from rotorscope import Baseline, diagnose

base = Baseline.fit([sano_1, sano_2, sano_3], fs=20000, rpm=1500, asset_id="bomba-7")  # señales 1-D, en orden
d = diagnose(medida, 20000, base, rpm=1500, asset_id="bomba-7")             # detector="combo" por defecto
print(d.alarm, d.p_value, d.state, d.defect, d.abstain_reasons, d.warnings)
base.save("base-bomba-7")                                                   # .npz + .json
```

Las puntuaciones no son probabilidades; el p-valor conformal solo tiene garantía bajo las
[hipótesis](hipotesis.md).

::: rotorscope.api.Baseline
    options:
      members: [fit, from_stats, save, load, scores, n_cal, detectors]

::: rotorscope.api.diagnose

::: rotorscope.api.Diagnosis
    options:
      members: [state, to_dict, to_json, from_json]

::: rotorscope.api.check_validity

::: rotorscope.api.Validity

::: rotorscope.api.n_cal_required

::: rotorscope.api.reduced_hint

::: rotorscope.api.RotorscopeError

::: rotorscope.physics.BearingGeometry

## Regla de validez de las falsas alarmas

::: rotorscope.stats.false_alarm_verdict

::: rotorscope.stats.false_alarm_ci

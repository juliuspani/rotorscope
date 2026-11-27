# API reference

```python
import numpy as np
from rotorscope import Baseline, diagnose

base = Baseline.fit([healthy_1, healthy_2, healthy_3], fs=20000, rpm=1500, asset_id="pump-7")  # 1-D signals, in order
d = diagnose(measurement, 20000, base, rpm=1500, asset_id="pump-7")         # detector="combo" by default
print(d.alarm, d.p_value, d.state, d.defect, d.abstain_reasons, d.warnings)
base.save("base-pump-7")                                                    # .npz + .json
```

Scores are not probabilities; the conformal p-value has a guarantee only under the [assumptions](hipotesis.md).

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

## False-alarm validity rule

::: rotorscope.stats.false_alarm_verdict

::: rotorscope.stats.false_alarm_ci

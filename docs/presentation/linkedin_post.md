# LinkedIn post (English)

Image: `docs/assets/figures/hoja-ensayo-en.png` (the test sheet from the README). Alt text: "Test sheet with four
views of Rotorscope: the HTML report, a run-to-failure warning, an envelope spectrum and promised versus real false
alarms."

---

I have released Rotorscope v0.1.0, an open-source tool to diagnose bearings from vibration.

It does three things: it raises an alarm calibrated against the machine's own healthy history, it names a part only
when the physical evidence is there, and otherwise it says "I don't know" and why.

Every evaluation protocol was committed before loading the test data. The results are modest and stated as such: on
15 laboratory bearings, false alarms are "compatible with the promise" (2.7 % per window, 95 % CI up to 29.2 %), but
with today's public rigs "meets" cannot be certified. Calibrating on other machines fails.

One lesson: a simulation showed that our first confidence intervals covered the true rate in as few as 27.6 % of
cases with 3 machines. We replaced them.

Lab rigs only, not validated in industry. Feedback and data welcome:
github.com/juliuspani/rotorscope

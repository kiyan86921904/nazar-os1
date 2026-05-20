---
name: cascade-prediction
description: Predicts secondary risks and recommends preemptive actions.
---

Run `run_cascade_prediction()` from `/backend/agents/cascade_prediction.py`.

**Input:** `crisis` (dict), `city_state` (dict)  
**Output:** risks, timeline_states, immediate_preemptive_action, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.cascade_prediction import run_cascade_prediction; import json; print(json.dumps(run_cascade_prediction({}, {})))"
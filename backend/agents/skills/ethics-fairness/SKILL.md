---
name: ethics-fairness
description: Audits resource allocations for geographic and demographic equity.
---

Run `run_ethics_audit()` from `/backend/agents/ethics_fairness.py`.

**Input:** `allocation` (dict), `city_state` (dict)  
**Output:** equity statuses, overall_verdict, conditions, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.ethics_fairness import run_ethics_audit; import json; print(json.dumps(run_ethics_audit({}, {})))"
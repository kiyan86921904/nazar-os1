---
name: devils-advocate
description: Generates alternative hypotheses and determines ambiguity.
---

Run using `run_devils_advocate()` from `/backend/agents/devils_advocate.py`.

**Input:** `hypothesis` (JSON dict – CrisisHypothesis)  
**Output:** `primary`, `alternatives`, `verdict`, `recommended_action`, `reasoning_trace`.

**Command example:**
```bash
cd /backend && python -c "from agents.devils_advocate import run_devils_advocate; import json; print(json.dumps(run_devils_advocate(json.loads('{\"inferred_type\":\"urban_flood\",\"confidence\":0.71}'))))"
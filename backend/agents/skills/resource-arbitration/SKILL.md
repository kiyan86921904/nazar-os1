---
name: resource-arbitration
description: Allocates constrained resources across crises with ethics conditions.
---

Run `run_resource_arbitration()` from `/backend/agents/resource_arbitration.py`.

**Input:** `crises` (list), `resources` (dict), `ethics_conditions` (list)  
**Output:** allocations, priority_scores, trade_off_statement, unmet_needs, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.resource_arbitration import run_resource_arbitration; import json; print(json.dumps(run_resource_arbitration([], {}, [])))"
---
name: correction-retraction
description: Handles field report contradictions and updates classification.
---

Run `run_correction()` from `/backend/agents/correction_retraction.py`.

**Input:** `original_hypothesis` (dict), `field_report` (dict), `current_allocation` (dict)  
**Output:** new_confidence, reclassified_type, retraction, reassigned_resources, audit_log, stakeholder_messages, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.correction_retraction import run_correction; import json; print(json.dumps(run_correction({}, {}, {})))"
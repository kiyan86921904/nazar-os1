---
name: post-incident-learning
description: Generates learnings and policy recommendations after incident resolution.
---

Run `run_post_incident_learning()` from `/backend/agents/post_incident_learning.py`.

**Input:** `incident_id` (str), `original_classification` (str), `final_classification` (str), `confidence_timeline` (list), `time_to_correct_seconds` (int)  
**Output:** learning_outcomes, policy_recommendation, model_update, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.post_incident_learning import run_post_incident_learning; import json; print(json.dumps(run_post_incident_learning('demo', 'a', 'b', [], 0)))"
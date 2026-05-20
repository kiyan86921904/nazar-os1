---
name: resolution-council
description: Simulates multi-agent debate to reach an action resolution.
---

Run `run_resolution_council()` from `/backend/agents/resolution_council.py`.

**Input:** `hypotheses` (list of dicts), `city_state` (dict from `city_state.json`)  
**Output:** positions, vote_tally, resolution, conditions, debate_transcript, reasoning_trace.

**Command:**
```bash
cd /backend && python -c "from agents.resolution_council import run_resolution_council; import json; data=json.load(open('./data/city_state.json')); print(json.dumps(run_resolution_council([], data)))"
---
name: signal-fusion
description: Fuses social, weather, traffic, and field report signals into crisis hypotheses.
---

Run the agent using the Python function `run_signal_fusion` in `/backend/agents/signal_fusion.py`.

**Input:** `data_dir` (string) – path to `/backend/data`  
**Output:** JSON with `hypotheses`, `contradiction_flags`, `reasoning_trace`, `processing_time_ms`.

**Command:**
```bash
cd /backend && python -c "from agents.signal_fusion import run_signal_fusion; import json; print(json.dumps(run_signal_fusion('./data')))"
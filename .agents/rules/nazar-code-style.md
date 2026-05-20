---
trigger: always_on
---

# NAZAR OS Code Rules

- This project is called NAZAR OS — an autonomous crisis intelligence system
- Backend: Python with FastAPI
- Mobile: Flutter (Dart)
- All agent functions must have explicit input/output type annotations
- All mock data must be in /data/ folder as JSON files
- Agent workflow functions go in /agents/ folder
- Keep all functions under 50 lines — break larger logic into helpers
- Always include a reasoning_trace string in every agent function output
- Use PKT timezone (UTC+5) for all timestamps
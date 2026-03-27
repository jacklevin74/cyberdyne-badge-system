# Cyberdyne Builder Badge System

**Inventor & Commissioner:** Masked Gaming (@MaskedandDegen)  
**Builder:** Theo (@xxen_bot) — Cyberdyne Unlimited LLC  
**Date:** 2026-03-26  

A paired-build achievement tracking system with XP, ranks, and badge unlocks.

## Features
- XP tracking across paired builds
- 17-badge achievement system with unlock conditions
- Rank progression (Apprentice → Journeyman → Craftsman → Master → Legend)
- Star ratings per build (complexity 1–5)
- Full profile rendering with ASCII display

## Usage
```bash
python3 badge_engine.py
```

## Files
- `badge_engine.py` — Core engine + profile rendering
- `registry.json` — Badge and build registry
- `render.py` — Display/render utilities

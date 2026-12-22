# Readiness · premarket-2026-12-22 · 2026-12-22T13:00+05:30

**partial optimisation trial** · model calls for this report: 0

Deployed: `aae2d9a` S5d: the poster audit measures a carousel cover's spacing (#411) (2026-12-22T06:52:45Z)

## Deployed pieces
- ✓ PR 4 · execution limits (Sol/Sonnet/Opus)
- ✓ PR 5 · production quality gates
- ✓ P0-B · explicit desk verdict
- ✓ P0-B · provider readiness (no migration)
- ✓ P0-B · market-data gate
- ✓ P0-C · DeepSeek containment

## Switches for this slug
- structured plan (Sol, editorial_coordinator): on
- one creative call (Opus, creative_director): off
- combined review (Sonnet, cold_read): on
- provider hold (no migration): off
- DeepSeek containment: off
- 2_slide_build · slide copy through the structured path: off
- 3_fact_pack · batched facts: off
- 4_cover_build · cover layout in Python: off

## Routing
- mode planner · workers deepseek · planner order sol → claude-sonnet
- permitted fallbacks: plan: sol → claude-sonnet
- provider missing → Sol coordinator (legacy handoff)

## Providers
- DeepSeek: key on · balance 1.91 USD · DeepSeek balance low: $1.91 left (top up below $5.00 so no build runs out mid-way)
- Claude tokens: configured in build-now
- Codex: {"login": true}

## Market data
- session 2026-12-21 · mode observe · in: Nifty 50 25562.55 (-0.65%), Sensex 83277.82 (-0.45%)

## Limits
- plan: ['sol', 'claude-sonnet'] ≤ 3 calls, ≤ 1 turns
- creative: ['claude-opus'] ≤ 2 calls, ≤ 6 turns
- review: ['claude-sonnet'] ≤ 1 calls, ≤ 16 turns

## Legacy paths still enabled
- poster-artist agent for the cover
- Flash agent loop for slide copy through the structured path (2_slide_build off)
- Flash agent loop for batched facts (3_fact_pack off)
- Flash agent loop for cover layout in Python (4_cover_build off)
- Flash stage limits observed, not enforced
- Sol → Claude coordinator handoff when Flash is unavailable

## Not active (why this is partial)
- one creative call (Opus, creative_director)
- provider hold (no migration)
- DeepSeek containment
- 2_slide_build · slide copy through the structured path
- 3_fact_pack · batched facts
- 4_cover_build · cover layout in Python

## Warnings
- DeepSeek: DeepSeek balance low: $1.91 left (top up below $5.00 so no build runs out mid-way)

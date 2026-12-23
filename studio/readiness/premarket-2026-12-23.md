# Readiness · premarket-2026-12-23 · 2026-12-23T12:42+05:30

**partial optimisation trial** · model calls for this report: 0

Deployed: `9cef1ba` S8d: flow reel facts from Python on for every flow reel (#477) (2026-12-23T06:52:22Z)

## Deployed pieces
- ✓ PR 4 · execution limits (Sol/Sonnet/Opus)
- ✓ PR 5 · production quality gates
- ✓ P0-B · explicit desk verdict
- ✓ P0-B · provider readiness (no migration)
- ✓ P0-B · market-data gate
- ✓ P0-C · DeepSeek containment

## Switches for this slug
- structured plan (Sol, editorial_coordinator): on
- one creative call (Opus, creative_director): on
- combined review (Sonnet, cold_read): on
- provider hold (no migration): on
- DeepSeek containment: on
- 2_slide_build · slide copy through the structured path: off
- 3_fact_pack · batched facts: off
- 4_cover_build · cover layout in Python: off

## Routing
- mode planner · workers deepseek · planner order sol → claude-sonnet
- permitted fallbacks: plan: sol → claude-sonnet
- provider missing → waiting-provider (no Sol/Claude coordinator)

## Providers
- DeepSeek: key on · balance 1.66 USD · DeepSeek balance low: $1.66 left (top up below $5.00 so no build runs out mid-way)
- Claude tokens: configured in build-now
- Codex: {"login": true}

## Market data
- session 2026-12-22 · mode observe · missing: no completed 22 Dec session yet for Nifty 50, Sensex (read failed: RuntimeError: Nifty 50: ValueError no 22 Dec close (last rows: 21 Dec=25562.55, 22 Dec=null, 23 Dec=25443.55; market time 23 Dec 12:42 IST); Sensex: ValueError no 22 Dec clos)

## Limits
- plan: ['sol', 'claude-sonnet'] ≤ 3 calls, ≤ 1 turns
- creative: ['claude-opus'] ≤ 2 calls, ≤ 6 turns
- review: ['claude-sonnet'] ≤ 1 calls, ≤ 16 turns
- DeepSeek on this post: kind limits enforced, ≤ 5 repairs per edition, ≤ 2 attempts per slide, identical repairs refused

## Legacy paths still enabled
- Flash agent loop for slide copy through the structured path (2_slide_build off)
- Flash agent loop for batched facts (3_fact_pack off)
- Flash agent loop for cover layout in Python (4_cover_build off)

## Not active (why this is partial)
- 2_slide_build · slide copy through the structured path
- 3_fact_pack · batched facts
- 4_cover_build · cover layout in Python

## Warnings
- DeepSeek: DeepSeek balance low: $1.66 left (top up below $5.00 so no build runs out mid-way)
- market data: no completed 22 Dec session yet for Nifty 50, Sensex (mode observe)

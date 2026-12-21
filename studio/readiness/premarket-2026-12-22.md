# Readiness · premarket-2026-12-22 · 2026-12-21T23:56+05:30

**partial optimisation trial** · model calls for this report: 0

Deployed: `4b9fd98` Merge pull request #395 from Arcbha/claude/p0-readiness (2026-12-21T23:28:08+05:30)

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
- DeepSeek: key on · balance 1.99 USD · DeepSeek balance low: $1.99 left (top up below $5.00 so no build runs out mid-way)
- Claude tokens: none here
- Codex: {"login": true}

## Market data
- session 2026-12-21 · mode observe · in: Nifty 50 25562.55 (-0.65%), Sensex 83165.62 (-0.58%)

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
- no Claude token in this environment (Sonnet review / Opus creative cannot run)

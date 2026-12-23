# Readiness · premarket-2026-12-23-v9 · 2026-12-23T05:49+05:30

**partial optimisation trial** · model calls for this report: 0

Deployed: `185dc620` build-now: running build-20261223-054153-premarket-2026-12-23-v9 (2026-12-23T05:48:16+05:30)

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
- DeepSeek: key off · balance —  · no DEEPSEEK_API_KEY in this environment (GitHub secret; checked in the Action)
- Claude tokens: CLAUDE_TOKEN_B
- Codex: {"login": true}

## Market data
- session 2026-12-22 · mode observe · missing: no completed 22 Dec session yet for Nifty 50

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
- DeepSeek: no DEEPSEEK_API_KEY in this environment (GitHub secret; checked in the Action)
- market data: no completed 22 Dec session yet for Nifty 50 (mode observe)

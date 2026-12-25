# Readiness · postmarket-2026-12-16-v2 · 2026-12-26T03:54+05:30

**optimised trial** · model calls for this report: 0

Deployed: `8525230ac` build-now: running build-20261226-025755-postmarket-2026-12-16-v2 (2026-12-26T03:53:31+05:30)

## Deployed pieces
- ✓ PR 4 · execution limits (Sol/Sonnet/Opus)
- ✓ PR 5 · production quality gates
- ✓ P0-B · explicit desk verdict
- ✓ P0-B · provider readiness (no migration)
- ✓ P0-B · market-data gate
- ✓ P0-C · DeepSeek containment

## Who makes each stage
**every stage runs from code, at most 10 model calls before any repair round; a failure stops with its cause**

- readiness: Python
- market: Python
- selection: Python
- facts: DeepSeek, structured call (≤ 2)
- plan: Sol, structured call (≤ 2)
- slides: DeepSeek, structured call (≤ 3)
- copy: Python
- creative: Opus, structured call (≤ 2)
- layout: Python
- dry: Python
- options: Seedream pictures, ordered by Python
- pick: Python
- art: Seedream pictures, ordered by Python
- render: Python
- loop: Seedance clip, ordered by Python
- review: Sonnet, structured call (≤ 1)
- certify: Python
- done: Python

## Switches for this slug
- structured plan (Sol, editorial_coordinator): on
- one creative call (Opus, creative_director): on
- combined review (Sonnet, cold_read): on
- provider hold (no migration): on
- DeepSeek containment: on
- 2_slide_build · slide copy through the structured path: on
- 3_fact_pack · batched facts: on
- 4_cover_build · cover layout in Python: on

## Routing
- mode planner · workers deepseek · planner order sol → claude-sonnet
- permitted fallbacks: plan: sol → claude-sonnet
- provider missing → waiting-provider (no Sol/Claude coordinator)

## Providers
- DeepSeek: key off · balance —  · no DEEPSEEK_API_KEY in this environment (GitHub secret; checked in the Action)
- Claude tokens: CLAUDE_TOKEN_B
- Codex: {"login": true}

## Market data
- session 2026-12-16 · mode enforce · missing: before 16:00 IST: the post-market edition starts at 16:00

## Limits
- plan: ['sol', 'claude-sonnet'] ≤ 2 calls, ≤ 1 turns
- creative: ['claude-opus'] ≤ 2 calls, ≤ 6 turns
- review: ['claude-sonnet'] ≤ 1 calls, ≤ 16 turns
- DeepSeek on this post: kind limits enforced, ≤ 5 repairs per edition, ≤ 2 attempts per slide, identical repairs refused

## Legacy paths still enabled
- none

## Warnings
- DeepSeek: no DEEPSEEK_API_KEY in this environment (GitHub secret; checked in the Action)
- market data: before 16:00 IST: the post-market edition starts at 16:00 (mode enforce)

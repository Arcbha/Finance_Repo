# The Rupee Magazine · V2 production guide

## Plan the story once

The Sonnet planner (Sol fallback) owns story selection, evidence and approval. Use the existing facts stage for source collection and slide assignments. Keep the existing desk review. The reviewer should be able to repeat what changed, how the effect travels, who feels it and what could interrupt it. Drop decorative figures. Separate observed moves from explanations, name uncertainty, and never imply the Fed sets an Indian mortgage rate.

| Edition | Main question | Evidence and shape |
| --- | --- | --- |
| pre | What might reach India today? | Timestamped overseas close, India connection, conditional watchlist. |
| post | What changed since the previous session? | Distinct index rows, sourced drivers, numbered moves on 6 and global watch bullets on 7. |
| explained | How does it work? | Label the hypothetical example, show the arithmetic, finish with the relevant risk. |
| stock | What changed for this business? | Name the company and dated filing, distinguish proposal from completion, explain revenue, cost or cash impact, a risk and next milestone. Skip on weak news. |
| Sankey | Where does the money go? | Keep the separate flowviz workflow and measured labels and totals. Use one period and unit. |

Keep the current build count during the two-week account transition. Start V2.2 and V2.3 immediately. Alternate explained and stock in a discretionary deep-dive slot on trading days with verified company news. The editor chooses the story. Do not add a recurring job. Retain the existing Sankey cadence. No Meta feedback integration.

## Draft and render

Use edition on carousel.json for pre, post, explained or stock. The main audit also checks new dated carousels from 15 December 2026 under the slide grammar rollout. Daily News follows its submitted text. Never update archival dates to trigger new checks.

Example excerpt for slide 2 of an educational post. The planner records the worked calculation as EX-01 in notes.md and supplies the other ordinary slide properties and art plan separately.

```json
{
  "block": "rows",
  "fact": "Illustration. On ₹1,000 lent for one year, 7% pays ₹70 and 8% pays ₹80. Both loans pay as promised.",
  "cite": "EX-01",
  "who": "lenders",
  "heading": "What does one extra percentage point pay?",
  "dek": "In this example, lenders earn more interest on the same ₹1,000 loan.",
  "comparison": "Compare annual interest on equal loans over the same year",
  "rows": [{"name":"7% loan","value":"₹70"},{"name":"8% loan","value":"₹80"}]
}
```

1. Mark each main story and body paragraph with fact, cite and who. Include exact signed figures and units used in the copy. Keep explanations in plain English. Give every row its own named subject. Omit comparison for incomparable amounts, mixed signs, differing periods or a weak visual payoff.
2. With the existing relay running, call `python3 engine/edition.py SLUG --draft` once in place of split copy workers. It returns proposed fields by slide number. Maximum payload 8,000 bytes plus fixed instructions, maximum output 2,400 tokens. An identical successful brief can reuse the local runner cache. No tools or automatic retries. Review before merging. On rejection fix the flagged text locally or hold. Titles and captions outside the draft still need the usual review.
3. Run `python3 engine/edition.py SLUG` offline and inspect `python3 engine/copy_lines.py SLUG`. Text matching catches some mistakes but cannot establish truth, causal support or clarity. Check source dates, numbers, attribution, whether the audience is plausible and whether the consequence is explained.
4. Opus directs art and palette in the existing cover call. Preserve distinct art, the cover selection, slide 3 and the wild slide. Flash composes the approved plan. For a comparison, insert the output of `python3 engine/edition.py SLUG --bars 2` inside .g-text instead of ordinary rows. Use 3 only if it leaves the signature picture intact. The approved accent must contrast with the ground. Use the V2.2 modes below. Check the final render at phone size including feet and logo. Keep normal grammar, freshness, desk and carousel checks.
5. Run `python3 engine/edition_usage.py` after builds. Compare total logged language model tokens per slug including failed attempts and cover selections. Media, ratings and subsequent manual revisions are separate. Missing readings mean the comparison is provisional. Compare like formats, inspect any overrun, review total weekly spend and monitor first-pass acceptance and factual corrections. Investigate upward changes in comparable median usage or editorial errors. A provider dollar limit cannot cap all models' tokens.

## V2.2 · Visual decisions

Use one optional infographic on slide 2 or 3. Each uses the existing rows block and the same --bars command. The graphic should answer a question faster than prose. Give the title a subject, use the dek to explain the consequence and keep the original picture in a separate zone. Retain signature and wild art direction. Never repeat a cropped image. Keep these charts separate from the Sankey reel pipeline.

| graphic | Question | Supply two to four rows with name and value strings |
| --- | --- | --- |
| compare | How much larger? | Plain non-negative values, ₹ or %. Shared zero and common maximum. |
| before-after | How did this change? | Exactly two comparable, dated values in chronological order. |
| markets | Who gained and who fell? | Signed percentages around a common zero. |
| allocation | Where does ₹100 go? | Positive or zero rupee amounts totalling ₹100. |
| revenue | Where do sales come from? | Shares totalling 100%, one accounting period. |
| margin | Did profitability improve? | Comparable margin percentages on a common signed scale. Explain percentage-point changes separately. |
| rates | How can policy reach a borrower? | Step and short effect. Explain the reset and avoid certainties. |
| timeline | What happens next? | Date and event. Distinguish a deadline from a reported plan. |
| business | How does the company earn money? | Stage and action, from customer payment to the company's share. |

Keep numeric strings ungrouped with units attached. Put the complete underlying figures in fact. Use rows without a graphic if comparable units, denominator, period or support are missing. The renderer checks positions, labels and dimensions. The desk reviews meaning and the actual phone-sized artwork.

## V2.3 · Economics

Keep the existing three accounts, API routing and artwork providers unchanged during the transition. Sonnet or Sol plans, Flash drafts and composes, Opus handles the shared creative direction. When reducing accounts, compare actual weekly premium quota by provider and coverage of planning plus creative work before changing the fallback chain. Do not assume one subscription equals a fixed token allowance.

The existing Flash relay now checks both its USD 0.40 limit and a recorded token threshold before the next request. Pre and post use 4M each per run. Explained and stock use 3M. Worker stages have tighter limits in studio/model-routing.json. All count cached reads. The last response can cross the threshold. Parallel in-flight requests and fresh workflow runs are separate. A budget stop should hold the job for review. Never retry a spend stop with a premium model. These thresholds are starting values based on recent runs, not a cap across every provider.

The research pack omits rendering details. On large histories the worker compresses old write payloads and preserves recent tool pairs. Run python3 engine/edition_usage.py --stages for failed stages, counts and compressed characters. Historical partial rows lack input detail and cannot be ranked by full spend. Review the whole-edition report as well, including retries and the number of missing meters.

For related posts, only mark desk-verified stable background with reuseBackground true. The --research YYYY-MM-DD option shows up to five referenced candidates from other dated carousel folders. Recheck the original source before reuse. Refresh market quotes, company status, interest rates and guidance. This command never copies a claim into another post automatically.

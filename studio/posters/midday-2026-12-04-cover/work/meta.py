import json
p = '../poster.json'
s = json.load(open(p))
s.update({
 "title": "Copper can reprice KSH International’s ₹1,850 crore deal.",
 "story": "midday-2026-12-04", "for": "carousel-cover", "carousel": "midday-2026-12-04", "created": "2026-12-04",
 "html": "concepts/a.html",
 "fonts": {"display": "Cabinet Grotesk 900/800/500 (a, b) · Antonio 700 (c)", "body": "Satoshi 500–700 · Inter for ₹"},
 "concepts": [{"id": "a", "recipe": "keep — editor art ×4, layered (base · blades · head)", "ground": "pale cool studio (colorist #E8EFF9)",
   "face": "Cabinet Grotesk", "focal": "the copper-wrapped head", "newMove": "editor-art-split-into-blade-and-head-layers",
   "why": "the head is bound in copper ribbon; the deal's face can't be read until copper and the rupee set it"}],
 "moves": ["keep-mode-editor-art", "claim-in-two-weights-art-type", "arc-blue-underline-on-tension-word", "ribbon-band-under-deep-plate",
           "head-turned-echo-wire-tucks-behind", "same-length-bracket", "riso-two-ink-photo-pass", "claim-printed-on-kraft-tape"],
 "newMove": "editor-art-split-into-blade-and-head-layers",
 "facts": [
  {"text": "Approx. ₹1,850 crore over three years; can change with copper prices and exchange rates", "cite": "order-value",
   "sources": ["https://nsearchives.nseindia.com/corporate/INTERNATIONAL_03122026161228_KSHIntimationofSuppyAgreementwithVTC_03122026signed.pdf#page=2",
               "https://www.livemint.com/market/stock-market-news/mutibagger-stock-ksh-international-shares-zoom-15-near-record-high-after-rs-1-850-cr-order-win-up-256-from-yearlow-11796363918829.html"]},
  {"text": "Signed 3 December 2026; magnet winding wire to Virginia Transformer Corporation's US and Mexico operations; NSE KSHINTL", "cite": "order-scope",
   "sources": ["https://nsearchives.nseindia.com/corporate/INTERNATIONAL_03122026161228_KSHIntimationofSuppyAgreementwithVTC_03122026signed.pdf",
               "https://economictimes.indiatimes.com/ksh-international-ltd/stocks/companyid-1965687.cms"]},
  {"text": "Copper cost passed through lifts bill and cost together; earnings per tonne can stay flat", "cite": "copper-works",
   "sources": ["https://kshinternational.com/investor-relations-documents/Financial-Results/KSHUpdatedInvestorPresentation04112026.pdf#page=11",
               "https://nsearchives.nseindia.com/corporate/INTERNATIONAL_20082026184200_KSHINTL_Intimation_of_AGM_Notice__AR_signed.pdf#page=106"]}],
 "credits": ["Editor artwork: bookmark 20261126-205945-shots (cleaned of the source post's text, handle, asterisks and tape scribbles)",
             "KSH International product photos: https://kshinternational.com/wp-content/uploads/2020/04/KI-Product-055.jpg, https://kshinternational.com/wp-content/uploads/2023/12/KI-Product-Paper-Coated.png"],
 "coverTest": {
  "claim": "Copper can reprice KSH International’s ₹1,850 crore deal.", "tension": "reprice",
  "focal": "the copper-wrapped head", "oneThing": "copper is wrapped around the deal", "gap": "whose deal, and what does copper change?",
  "typePx": 136, "contrast": 13.1, "score": 5, "style": "editor art, keep mode; claim in the art's heavy geometric sans, two weights",
  "mode": "keep", "artMedium": "3D render — head bound in glossy copper ribbon, flat copper blades, white studio",
  "base": "assets/a-base.png + a-blades.png + a-head.png (the editor's picture, ×4, cleaned, layered for the loop)",
  "route": "the given image as the picture (keep), because its copper wrap is the story's material",
  "story": {"news": "KSH International signed a three-year, approx. ₹1,850 crore magnet-wire supply deal with Virginia Transformer, a value that moves with copper and exchange rates",
            "shows": "a head wrapped in copper: the deal's face is set by copper", "mode": "metaphor", "why": "the wire is copper; the deal's value is wrapped in it"},
  "world": {"place": "product studio", "number": "₹1,850 crore in the claim", "props": "copper blades, ribbon", "headline": "Copper can reprice KSH International’s ₹1,850 crore deal."},
  "inspiration": [{"ref": "bm-20261126-205945-shots", "took": "the picture itself (keep)", "ours": "words, type, layered motion, slide 3 echo into real KSH wire"}],
  "lineage": "bookmark 20261126-205945-shots → keep (cleaned ×4) → cover a; b = the same pixels gradient-mapped; c = own wild from KSH photos",
  "artwork": {"offered": 85, "looked": "20261126-205945-shots, 20261130-173110-shots-12, 20261130-173110-shots-02",
              "chose": "bm-20261126-205945-shots-any-2026-12-04", "why": "copper-wrapped head = the deal wrapped in copper",
              "taste": {"from": ["20261126-205945-shots", "20261130-173110-shots-12"], "took": "skin-tight material wrap; printed page as an object (c)"}}},
})
json.dump(s, open(p, 'w'), indent=1, ensure_ascii=False)
print('ok')

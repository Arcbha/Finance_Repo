---
id: A2-20261225-orders-for-pictures-of-people-do-not-say-that-the-scene-is-i
title: Orders for pictures of people do not say that the scene is in India
area: engine/slide_build.py (clean_art)
severity: P2
category: visual-quality
main_commit: 43d4b52c
status: open
created: 2026-12-25T22:03:45+00:00
updated: 2026-12-25T22:03:45+00:00
revision: 1
---
## Problem
The order for a slide's picture describes people without a country. The image model then chooses the setting itself. The reviewer refused one such picture after it was bought.

- **Affected post:** midday-2026-12-20-v3 (14 crore Indian investors), slides 2, 4, 6 and 7. Slide 6 was refused; the other three orders have the same gap.
- **Affected modules:** the picture order in the slides stage and `clean_art` in `engine/slide_build.py`.
## Evidence
Actual saved files. Paid review of 26 December 03:28 IST, slide 6: "Replace the queue picture with one showing recognisably Indian people registering in an Indian setting." The order for that picture says "People standing in a neat line outside a simple canopy at an outdoor registration camp …" and names no country.

In the saved posts dated 16 December and later, 30 orders for slide pictures include people. 21 of them never mention India, an Indian city, Indian dress or the rupee.
## Root cause
The prompt that writes the order asks for subject, composition and light, and not for the place. `clean_art` finishes every order with the same closing words about text and logos, and adds no setting.
## Reproduction
Read `art` of slides 2 to 7 in the saved `carousel.json` files and search for the words above.
## Recommendation
In `clean_art`, when an order has people in it and names no country, add "Set in India, with Indian people and everyday Indian surroundings". Leave it out when the slide's fact is about another country. Do it when the words are written, never at the purchase, so no paid picture is bought twice. Naming the place in the prompt as well costs a few words.
## Expected improvement
Measured: one refused picture out of the posts searched. Estimate: one new picture and one more look saved on such posts, and pictures that fit the story.
## Risks
- Some of the 21 orders may be for foreign stories; I did not sort them.
- A fixed phrase can make pictures look alike or stereotyped, so it should name the setting and not dress or props.
- It is not proven that the image model follows it. That needs a bought picture, which I may not order.
## Offline test results
Search of saved orders only. No patch and no new picture.
## Related
A2-20261225-bought-slide-pictures-can-hold-invented-words-and-prices.

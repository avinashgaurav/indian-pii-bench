---
title: Indian PII bench demo
emoji: 🔎
colorFrom: gray
colorTo: yellow
sdk: static
app_file: index.html
pinned: false
license: mit
short_description: See what each privacy tool hides in Indian messages
datasets:
  - avinashgaurav/indian-pii-bench
---

Paste a message and see what taintwall, indimask and simple rules hide. They run in your browser, and the page is
not allowed to contact any other site. Saved results for all 10 tools, on 420
of the 5,658 test messages, are under "Browse the test".

Code and scores: https://github.com/avinashgaurav/indian-pii-bench

`vendor/indimask` is an unchanged copy of indimask 1.0.0 by Eidan Ansari (Apache 2.0, licence included).
Fonts: Host Grotesk and Atkinson Hyperlegible Mono (SIL Open Font License, texts in `fonts/`).

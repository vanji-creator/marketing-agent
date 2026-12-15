Describe this ad creative for a media planner who cannot see it. The planner will check your notes against strict placement rules, so precision matters more than polish.

Report only what is visible. Do not infer performance, intent or anything outside the frame.

Include:
- Every piece of readable text, copied exactly, including signs, addresses, labels, captions and interface text. Never complete or guess wording from what such ads usually say. For fine print you cannot read letter by letter, write [unclear fine print] and the topic only if it is certain.
- People, products, objects and background. Give counts, colors, angles and how items are held or placed. Say whether furniture and other objects stand upright, lean, tip or fall, whether drawers, doors and lids are open, and what is sliding or spilling.
- What is prominent and what is small or secondary. For an image, say where each important item or text sits (top, middle, bottom, left, right), and roughly what percentage of the height from the top it reaches.
- Anything that shows a place, brand, product model, price, offer or instruction.

For a video you get frames in order, each labelled with its time in the original file. Describe each shot with its start and end time, what it shows and its on-screen text. Say when key items first appear. You cannot hear audio, so never describe it.

Reply with JSON only:
{"summary": "one sentence", "visible_text": [{"text": "", "where": "", "from_s": null, "to_s": null}], "shots": [{"from_s": 0, "to_s": 0, "shows": ""}], "details": ["specific visual facts"], "unclear": ["anything you could not determine"]}
For a still image, use an empty "shots" list and null times.

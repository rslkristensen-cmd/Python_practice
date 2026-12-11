# solution-steps-tabs — the tabs (Option B) reference solution, built bit by bit

Same 10-checkpoint progression as `../solution-steps/` (the grid/Option A build), but
ending at `../solution-tabs/app.py` instead — the tabs layout. Same one-line "what
does this do" comments on every new block, and the same
`# ---------------------------- NEW IN THIS STEP ----------------------------`
fenced markers around each step's delta, everywhere they overlap with the grid set —
see `../solution-steps/README.md` for the rationale.

```
01_data_and_helpers.py     data load, constants, and the 4 helper functions — no Dash app yet
02_layout.py                + Dash app + general layout (shared controls, KPI row) — no sections
03_filter_store.py          + dcc.Store + filter_data callback + KPI row (its own callback)
04_section1_layout.py       + Section 1's static card, wrapped in a dbc.Tabs (1 tab), no callback yet
05_section1_callback.py     + Section 1's callback (graph + caption; KPIs already live since step 3)
06_section2_layout.py       + Section 2's static card (2nd tab), no callback yet
07_section2_callback.py     + Section 2's callbacks (goes live)
08_section3_layout.py       + Section 3's static card (3rd tab) — layout now complete, no callback yet
09_section3_callback.py     + Section 3's callback — functionally complete, still unstyled
10_final_polish.py          + Bootstrap className styling — identical to ../solution-tabs/app.py
11_bonus_caption_tooltip.py + optional Task 5 (bonus): captions behind a hover tooltip — identical to ../solution-tabs-caption-hover/app.py
```

Steps 2–11 are each fully standalone runnable apps: `uv run 0N_....py` from inside this
folder, then open http://127.0.0.1:8050. Step 1 has no `app` object yet — run it
directly to sanity-check the data/helpers instead. Steps 1–3 are byte-identical to
their `../solution-steps/` counterparts — there's no section layout yet, so grid vs.
tabs hasn't come up; the divergence starts at step 4, where Section 1's card is
wrapped in a `dbc.Tabs` instead of a `dbc.Row`/`dbc.Col`. Steps 1–9 have NO
`className` styling anywhere, same as the grid set — only step 10 adds it back.

Step 11 is optional, extra material — the required build is done at step 10, same as
the grid set; it's a one-step bonus tacked on afterward for the assignment's optional
Task 5 (captions behind a hover icon).

## Showing "what did this bit add"

Consecutive steps here diff cleanly against each other, same as `../solution-steps/`:

```
diff -u 01_data_and_helpers.py 02_layout.py
diff -u 02_layout.py 03_filter_store.py
diff -u 03_filter_store.py 04_section1_layout.py
diff -u 04_section1_layout.py 05_section1_callback.py
diff -u 05_section1_callback.py 06_section2_layout.py
diff -u 06_section2_layout.py 07_section2_callback.py
diff -u 07_section2_callback.py 08_section3_layout.py
diff -u 08_section3_layout.py 09_section3_callback.py
diff -u 09_section3_callback.py 10_final_polish.py          # styling only
diff -u 10_final_polish.py ../solution-tabs/app.py           # docstring + walkthrough comments only — same code and behaviour

diff -u 10_final_polish.py 11_bonus_caption_tooltip.py                    # the whole optional Task 5, isolated
diff -u 11_bonus_caption_tooltip.py ../solution-tabs-caption-hover/app.py  # docstring + walkthrough comments only
```

## Showing "what does the tabs layout change vs. the grid"

Every step here diffs cleanly against its counterpart in `../solution-steps/` —
docstring-only for steps 1–3 (no divergence yet), and from step 4 on, the `dbc.Tabs`
swap is the only other thing that differs:

```
diff -u ../solution-steps/02_layout.py 02_layout.py                       # docstring only
diff -u ../solution-steps/03_filter_store.py 03_filter_store.py           # docstring only
diff -u ../solution-steps/04_section1_layout.py 04_section1_layout.py
diff -u ../solution-steps/05_section1_callback.py 05_section1_callback.py
diff -u ../solution-steps/06_section2_layout.py 06_section2_layout.py
diff -u ../solution-steps/07_section2_callback.py 07_section2_callback.py
diff -u ../solution-steps/08_section3_layout.py 08_section3_layout.py
diff -u ../solution-steps/09_section3_callback.py 09_section3_callback.py
diff -u ../solution-steps/10_final_polish.py 10_final_polish.py
diff -u ../solution-steps/11_bonus_caption_tooltip.py 11_bonus_caption_tooltip.py
```

## Why this order

Same reasoning as `../solution-steps/`: data/helpers in isolation, then general
layout, then the shared filter store, then each section as a layout-then-callback
pair, then styling dead last on its own. The tabs swap is orthogonal to that build
order — it only ever touches how a section's card is wrapped into the page (first
appearing in step 4, extended in steps 6 and 8, never revisited after), never how the
callbacks work or how anything is styled, which is exactly what the side-by-side diffs
above are meant to make obvious.

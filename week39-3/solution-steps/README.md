# solution-steps — the reference solution, built bit by bit

Same "CityCykel Aarhus Fleet Monitor" dashboard as `../solution/app.py`, but split into
10 runnable checkpoints instead of one finished file — for showing, live, what each
piece adds and why building layout-first/wired-last, one section at a time, keeps you
out of trouble. Every block that's new in a given step gets a short one-line comment
right above it in the code — what it is, or what it does — so a viewer can follow
along from the script alone, without needing to run `diff` live to see what changed.

The block(s) new in *that specific step* are also fenced with a
`# ---------------------------- NEW IN THIS STEP ----------------------------`
marker directly above and below — scannable at a glance, even faster than reading
every comment. These markers are step-relative, not cumulative: they mark ONLY the
delta from the immediately previous step, so a block's markers disappear again in the
step after it's introduced (it's no longer "new" there) — open any one file and the
fenced region is exactly what that step added, nothing more. Step 1 (nothing to diff
against yet) and step 10 (styling only, scattered across many lines rather than one
block) don't have markers.

```
01_data_and_helpers.py     data load, constants, and the 4 helper functions — no Dash app yet
02_layout.py                + Dash app + general layout (shared controls, KPI row) — no sections
03_filter_store.py          + dcc.Store + filter_data callback + KPI row (its own callback)
04_section1_layout.py       + Section 1's static card (placeholder graph), no callback yet
05_section1_callback.py     + Section 1's callback (graph + caption; KPIs already live since step 3)
06_section2_layout.py       + Section 2's static card, no callback yet
07_section2_callback.py     + Section 2's callbacks (goes live)
08_section3_layout.py       + Section 3's static card — layout now complete, no callback yet
09_section3_callback.py     + Section 3's callback — functionally complete, still unstyled
10_final_polish.py          + Bootstrap className styling — identical to ../solution/app.py
11_bonus_caption_tooltip.py + optional Task 5 (bonus): captions behind a hover tooltip — identical to ../solution-caption-hover/app.py
```

Steps 2–11 are each fully standalone runnable apps: `uv run 0N_....py` from inside this
folder, then open http://127.0.0.1:8050. Step 1 has no `app` object yet — run it
directly to sanity-check the data/helpers instead (`uv run 01_data_and_helpers.py`).

Step 11 is optional, extra material — the required build is done at step 10. It's not
part of the "10 checkpoints" progression the rest of this README describes; it's a
one-step bonus tacked on afterward, showing how you'd add the assignment's optional
Task 5 (captions behind a hover icon) on top of an already-complete solution.

Each section gets its own pair of steps: a "layout" step that adds its static card
(with a placeholder chart) but no callback, followed by a "callback" step that wires
it up — so a viewer sees what a section looks like before it does anything, then what
changes when it goes live. Steps 1–9 have NO `className` styling anywhere (no card
padding, no muted-grey caption text, no row gutters) — that's deliberate, so the guide
stays about behaviour, not cosmetics, until the very last step. If you only want to
show "how does this app work", stop at step 9; step 10 is purely a cosmetic pass on
top of it.

For the tabs (Option B) version of this same progression, see `../solution-steps-tabs/`
— each step there diffs cleanly against its counterpart here (the tabs swap is the only
difference, and it doesn't appear until step 4, since there's no section layout to
wrap in a `dbc.Tabs` before that).

## Showing "what did this bit add"

Consecutive steps are line-for-line identical except for the new bit, so a plain `diff`
shows exactly what changed:

```
diff -u 01_data_and_helpers.py 02_layout.py
diff -u 02_layout.py 03_filter_store.py
diff -u 03_filter_store.py 04_section1_layout.py
diff -u 04_section1_layout.py 05_section1_callback.py
diff -u 05_section1_callback.py 06_section2_layout.py
diff -u 06_section2_layout.py 07_section2_callback.py
diff -u 07_section2_callback.py 08_section3_layout.py
diff -u 08_section3_layout.py 09_section3_callback.py
diff -u 09_section3_callback.py 10_final_polish.py     # styling only
diff -u 10_final_polish.py ../solution/app.py           # docstring + walkthrough comments only — same code and behaviour

diff -u 10_final_polish.py 11_bonus_caption_tooltip.py           # the whole optional Task 5, isolated
diff -u 11_bonus_caption_tooltip.py ../solution-caption-hover/app.py  # docstring + walkthrough comments only
```

## Why this order

Data and helpers first, in isolation, so nothing in a later step is unexplained
plumbing (step 1). General layout second — the shared controls and KPI row exist
before any section does (step 2), and the shared filter store comes right after, on
its own (step 3), since every section will depend on it. From there, each section
gets two steps: its static card first (so a viewer sees the shape before the
behaviour), then its callback (so a viewer sees exactly what wiring it up changes and
nothing else). Section 2's and Section 3's callbacks are structurally the same
pattern as Section 1's (same shape, different columns/chart type), which is the point
worth making live: once one section's filter→render round-trip works, the rest is
repetition, not new design. Styling comes dead last (step 10) and on its own, because
`className` strings are noise relative to everything above — they don't change what
the app does, only how it looks, so mixing them into earlier steps would obscure the
actual logic being taught there.

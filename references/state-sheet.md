# State sheet — schema, watermark, and entry technique

The skill keeps all of its memory in one Google Sheet so runs are stateful and the
feedback loop persists. Nothing is stored anywhere else.

## Schema (tab: `Sheet1`)

| Cell / column | Meaning |
|---|---|
| `C1` | `last_reviewed_at` watermark, ISO-8601 UTC, e.g. `2026-07-30T16:46:48Z` |
| Row 2 | Header: `Review date, Sender, Title/Company, Category, Why it matters, Thread link, Signal, Notes` |
| Rows 3+ | One flagged item per row |
| Column G (`Signal`) | Data-validation dropdown: exactly `High` / `Low`. The user's grade. |
| Column H (`Notes`) | The user's free-text reasoning / standing rules. |

On first run, if the sheet doesn't exist, create it with this layout, set `C1` to
now, and add the `High`/`Low` validation to `G3:G1000`.

## Watermark semantics

- Read `C1` at the start of every run.
- Sweep newest-to-oldest; **stop** in each view once messages predate the watermark.
- Only assess messages strictly newer than the watermark.
- LinkedIn shows **local time**; the watermark is **UTC**. Convert at the boundary
  day so you don't drop or double-count messages sent near the cutoff.
- At the end of a successful run, set `C1` to the current run time. This makes runs
  idempotent: an immediate re-run finds nothing new.

## Never mutate history

Never modify or overwrite existing rows, `Signal` values, or `Notes`. Only append new
rows below the last used row, and only overwrite `C1`.

## Sheet-entry technique (important)

When typing into the sheet through the browser, put each field in its own cell:
**type the value, then send `Tab` as a separate keypress.** Do NOT type one string
containing tab characters — Sheets treats `\t` as literal text and crams the whole row
into a single cell. After writing, verify with a screenshot that the values landed in
separate columns before finishing. Leave `Signal` and `Notes` blank on new rows.

## What a good "Why it matters" cell looks like

One line: what the company does + their ask. Examples:

- `Modular e-refinery for clean H2/green ammonia/e-SAF; $15M seed closing; asks us to join round.`
- `Mycelium construction insulation from palm waste; raising $600K; deck sent.`
- `Energy-management systems, ex-Tesla founder, into Katapult accelerator; wants a call.`

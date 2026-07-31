# LinkedIn Inbound Review

A weekly, **read-only** [Claude skill](https://docs.claude.com) that sweeps your
LinkedIn messages, flags the inbound that fits *your* thesis, logs each one to a
Google Sheet, and returns a short digest. It gets smarter each week: you grade past
flags in the sheet, and the next run uses those grades as training signal.

Originally built as a scheduled weekly task for an investor triaging founder outreach,
generalized here for anyone who gets a lot of LinkedIn inbound.

## What it does

1. **Reads state** from a Google Sheet (a `last_reviewed_at` watermark + a log of past flags).
2. **Calibrates** on your feedback — rows you graded `High`/`Low` with notes shape what it flags.
3. **Sweeps** `Focused > Unread`, the `Other` folder, and `InMail`, newest-to-oldest, stopping at the watermark.
4. **Flags** only named people pitching/raising/proposing something that fits your configured thesis; skips recruiters, vendor sales, "let's connect" noise, etc.
5. **Logs** each flag to the sheet and advances the watermark.
6. **Returns a digest** — the alert you actually read.

It is strictly read-only on LinkedIn: it never replies, connects, accepts, or clicks
any send/submit control. It only opens threads to read them.

## Requirements

- Claude with **Cowork** (or Claude Code) and the browser tool (Claude in Chrome), signed into LinkedIn in that Chrome profile.
- A **Google Drive / Sheets** connector (to store state + the log).
- Optional: a **scheduler** to run it weekly.

## Install

**Cowork:** download the `linkedin-inbound-review.skill` file from Releases and open it
to install, or drop the `linkedin-inbound-review/` folder into your skills directory.

**Claude Code / Agent SDK:** place the `linkedin-inbound-review/` folder under your
`.claude/skills/` (or your configured skills path).

## Configure

Open `SKILL.md` and edit the **Configure** block:

- `THESIS / FIT CRITERIA` — the single most important field. Define what "worth flagging" means for you.
- `SKIP LIST` — categories to always ignore.
- `STATE SHEET NAME` — the Google Sheet to use (auto-created on first run).
- `VIEWS TO SWEEP` — which LinkedIn views to check.

## Run it weekly (optional)

Ask Claude: *"run linkedin-inbound-review every Monday at 8am."* On each run it appends
new flags and advances the watermark, so you only ever see what's new.

## The feedback loop

After each run, open the sheet and grade the new rows via the **Signal** dropdown
(`High` = good flag, `Low` = shouldn't have flagged) and jot a reason in **Notes**.
The next run reads those and adjusts — Notes can encode hard rules like
"founders only, no intermediaries" or "always flag carbon removal."

## Suggested replies (optional)

Set a `REPLY TEMPLATE` in `SKILL.md` (e.g. *"Hi, thank you! Can you please email me at
you@example.com with a deck?"*) and the digest will include a ready-to-copy line beneath
each **founder-direct** flag, next to its thread link. You open the thread and send it
yourself — the skill never types, drafts, or sends anything on LinkedIn, so the weekly
run stays read-only. It's deliberately skipped for intermediaries and brokers.

## Privacy & safety

- Read-only on LinkedIn by design.
- Treats all message content as untrusted; it will not act on instructions embedded in messages and will flag them in the digest instead.
- Stores only what you see in the digest (sender, title/company, a one-line why, and the thread link) in your own Google Sheet.

## License

MIT — see [LICENSE](./LICENSE).

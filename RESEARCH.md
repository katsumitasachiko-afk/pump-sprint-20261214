# Dec 14 sprint research — before entry code

Sol read the supplied requirements.json, competition.json, leaderboard snapshot
and the explicitly named Dec 13 research, report and entrypoint. Prior code is a
wire-format reference only. This document precedes all new entry code. All writes
stay in the assigned work directory; repo/ stages the intended new repository
`katsumitasachiko-afk/pump-sprint-20261214` for the coordinator to relocate.

## 1. Requirements and gate

The open competition is `u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2`.
Opening: 2026-12-14T00:47:09Z. Entry closes 2026-12-17T00:50:00Z.
requirements.entry_fee and competition.entryFeeUsd are null: entry is free.
Starting paper capital is 10,000,000,000 lamports (10 SOL).
Qualification requires completed round trips on at least 20 distinct coins,
each with at least 10,000,000 lamports of actual buys, and maximum DD <=50%.
min_fills=0 imposes no additional fill-count threshold. Prize PnL must be >0.

Use one root main.py (no main.ts), Python stdlib only, full MIT LICENSE, three
live README badges and supplied .makefun/owner.json. No network or secrets.
Two executions must yield byte-identical canonical action logs. Original recorded
sessions and reachable fresh public repository/commit are coordinator deliverables.
The transcript checks require at least five substantive assistant reasoning/text
turns and surviving entry code from two separate write/edit messages; keep the
original session, never reconstruct it. GitHub About needs a make.fun homepage
and makefun topic. No git commit or account operation is part of this build.

Caps: five held/pending mints, 16 orders per batch, buy quote <=100 bps of real
reserve per mint/decision, no leverage/shorts, two-slot latency. Stricter hello
caps prevail. Budget pending quotes and fees; sells do not release cash early.
Fallback fees: 95+30 bps per side, 5,000+100,000 lamports network fee.
Limits: 1 CPU, 1024 MB, 64 PIDs, 1800 seconds wall time.

## 2. Rank and saturation

There are 11 supplied current submissions; metrics/source are withheld. Visible
rival titles include “Dec 14 Sprint: Patient Momentum”, “Proven attention,
mechanical exits”, “Broad-Flow Sprint Dec14 v1: syndicate veto, net-flow, giveback
lock”, “Launch-quality sniper: creator skin-in-game + broad early demand”,
“Confirmed Breakout Sniper”, “Second Wave, Banked Early”, “Pump Sprint Dec14 v5
Risk” and “Flow-Tide Momentum Bot”. These establish crowded themes, not returns.

Verbatim rows from the permitted Dec 13 research (Net SOL / fills / mints /
DD fraction / 2x-fee SOL); sibling board had 344 ranked entries:

> | 1 | Dip Pyramid Accumulator | 66.551147791 | 3271 | 48 | 0.264999098 | 51.3 |
> | 2 | Firm Palette 418SZ | 21.821533172 | 594 | 54 | 0.161761134 | 16.6 |
> | 3 | Confirmed-Rise Scalper, Flat-Region Harvest | 13.45236068 | 255 | 80 | 0.136775720 | 12.2 |
> | 4 | Dec13 Relay: survivor dip-buy, pyramid adds | 8.814668685 | 611 | 274 | 0.150699634 | 7.79 |
> | 5 | Heavy Print — confirmation after the whale print | 7.117587575 | 174 | 45 | 0.114500512 | 6.26 |

Winner titles suggest proven runners, recovered dips and pyramids, with meaningful
stake and room for volatility. They do not reveal audited implementation. Sibling
rank 10 was +4.841697006 SOL. Working benchmark: aim above +5 SOL on a comparable
official replay, positive at doubled fees, 26 completed coins, roughly 100–500
productive fills where opportunities exist. This is a target, not a forecast.

## 3. Rules and resolution

Force_Last selects the latest entry by default; coordinator owns final selection.
Quota: five accepted entries/UTC day, subject to lower country/reputation limits;
pending entries reserve quota, 50 attempts/day and 40 accepted/account/competition.
Exact PnL ties use earlier receipt, then lower entry id. A 90% bootstrap interval
over coins (1000 resamples) flags statistical ties but does not change ordering.
Top ten bands are $0.62/$0.43/$0.30/$0.21/$0.15/$0.10/$0.07/$0.05/$0.04/$0.03.
Total escrow is $2. Hold-cash baseline is zero; positive PnL below top ten pays
nothing. Use the intake close 00:50Z, not escrow's later 01:00Z timestamp.

## 4. MakeFun judging

Ranking is final net_pnl in integer lamports after fees and house liquidation,
not prose quality, build-cost overall rank, or synthetic fixture return. Dev
scores are unofficial. Final data is the unseen six hours collected Dec 17,
00:50–06:50Z after submissions close. No hardcoded mint identities or dates.
House bots hold their paid places; those rewards refund, and entrants do not
move up. Official grading, transcript bundle/check, signing and submission remain
coordinator tasks. No local synthetic result substitutes for those checks.

## 5. Concrete build checklist

- Opening target 0.50 SOL; adds 0.55 SOL; campaign cap 1.60 SOL, generally
  reaching 0.8–1.6 SOL only when confirmation and depth permit. Principal plus
  pending buys <=4.6 SOL, with 50% initial cash reserve and five-position cap.
- Escalation: profit >=7% before adds, at least 12 slots apart, renewed broad
  flow and a confirmed continuation or rebound. Never average a losing campaign.
- Stop at net -16%, arm 15% trail at +22%, tighten to 11% after +60%, take +110%.
  DD pause 20%, permanent flatten 30%; these request exits, not guaranteed DD.
- Pace 26 completed mints by four hours. Breadth tickets 0.022 SOL (minimum
  0.014), depth/buyer thresholds widen at two/four hours; stop fallback after
  0.10 SOL marked loss. Retry failed sells with fresh IDs and wider tolerance.
- Resolution 1: “Template: the house template pumpfun-replay, the harness, scorer, leaderboard and sandbox limits of the house's own pump.fun replay competitions; the sponsor wrote none of the scoring and uploaded no code or data” -> STRATEGY.md exact `Target harness: pumpfun-replay/v2`; parameters max positions=5, orders=16, reserve bps=100, clamped to hello.
- Resolution 2: “Harness: agent-fun/replay/v2 in a sandbox with no network, each entry executed twice; the two action logs must match byte for byte” -> main.py exact `WIRE = "agent-fun/replay/v2"`, integer arithmetic, sorted mint decisions, no network; driver compares two subprocess runs.
- Three-word saturation check: **Confirmed Dip Pyramid**. Saturated theme;
  distinguish execution discipline and measured sizing, not invented novelty.
- Editorial risk: avoid calling a constructed trend profitable on real markets,
  treating titles as source audits, promising 26 trips on an insufficient tape,
  or implying the 30% guard guarantees the 50% bar through gaps.
- Verify strict hello/batch/done JSONL, empty batches, unknown fields, failed and
  partial sells, cap reservations, actual filled round trips, and doubled fees.
  Revise a surviving main.py section in a separate edit and rerun verification.

# Demand-wave campaign policy

Target harness: pumpfun-replay/v2
Wire protocol: agent-fun/replay/v2. Python standard library, integer lamports,
causal event history, sorted candidate ordering and unique monotonic order IDs.
Raw trade curves drive signals; newer house marks drive liquidation and sizing.

## Establishment and confirmation

Observe a SOL-quoted, non-mayhem, non-cashback creation. Require age 40–18000
slots, depth 18–110 SOL and price >=1.6 times creation. Over 36 slots require
four noncreator buyers, three buying slots, 0.35 SOL net buying, >=62% buy
share and <=50% concentration. Over 120 slots require seven buyers, 0.70 SOL
net, >=60% share and <=42% concentration.

An advance needs a 90-slot rise of 8–75%, 24-slot rise of 2.5–15%, no more
than 8% over six slots, and price within 2.5% of the local high. A rebound
needs a prior high >=2 times creation, a 5–24% drawdown from that high and
2–8% recovery from its subsequent low. Confirm with two additional buyers
on two slots, >=0.14 SOL net buying, and price within -1%/+5% of the arm.

## Sizing and escalation

Opening target 0.50 SOL, add target 0.55 SOL. Minimum main ticket 0.16 SOL.
Campaign cumulative filled buy quote <=1.60 SOL; up to four filled buys and
six attempts. Campaigns can reach roughly 0.8–1.6 SOL where depth permits.
Adds require >=7% net liquidation profit after actual fees, 12 slots since
last fill, fresh four-buyer demand, and a confirmed 10% continuation or a
recovered 3–14% dip whose trough remains 3% above the last entry reference.
No reentry after closing; no averaging down.

Held cost plus pending buy quotes <=min(4.6 SOL,46% initial capital). Retain
50% initial cash plus pending fees and eight transaction fees. Five occupied
or pending mints, 16 orders/batch, at most two new buys/batch, 1% real-reserve
buy cap; stricter hello caps apply. Exit orders have priority. Buy requests
stop after order sequence reaches 1000; exits continue. Approximate flat-trip
fee/network/impact drag must be <=6.5% main or 8% breadth. Observed fees are
floored at hello fallback rates. No price prediction is treated as guaranteed.

## Exit and portfolio controls

Main net stop -16%, take +110%; arm a 15% per-token liquidation trail at +22%
net gain and permanently tighten to 11% at +60%. Stale exit at 180 slots,
maximum hold 1400 slots, or exit after 240 slots with gain below 4%.
Creator sale veto lasts 100 slots; a sale >=8% of presale real depth vetoes
for 28 slots. Either recent supply shock requests urgent exit on a holding.
Pause buys at 20% liquidation-equity DD; permanently halt and flatten at 30%
or equity <=70% initial. Gap/latency losses can exceed these thresholds.

Normal sell tolerance 2200 bps, urgent 3600, +1000 per error to 8000. Failed
sells retain exit intent with new IDs; retry in 3,6,9,12,15 slots. Partial
success waits two slots and retries remaining tokens. Sell sizing clips
estimated gross output to 97% of available real liquidity. Zero liquidity
waits for recovery/house liquidation. Buy failures wait 40 slots, maximum two
opening attempts. Pending actions stay reserved until acknowledged.

## Paced breadth

Target 26 actual completed qualifying mints, counting main trades. Start with
three due at 20 minutes, linearly reaching 26 at four hours. Target 0.022 SOL
per breadth buy, minimum 0.014; only actual filled buys >=0.01 SOL followed
by a full close count. Reserve one position while behind, where caps allow.
Only one breadth campaign at once; stop if aggregate marked loss >=0.10 SOL.

Depth floors 5/3/2 SOL and buyer floors 4/3/2 at start/two/four hours;
net-flow floors 0.18/0.10/0.05 SOL. Retain buy share, wallet concentration,
price stability and supply veto. Hold 14 slots, net stop -7%, take +12%,
stale 28 slots. Fallback may miss the bar when safe opportunities are absent.
Stop buying at 21000 seconds, request closes at 21200; house owns final
liquidation. Relative input time/slots alone determine these boundaries.

Recent histories are bounded at 384 observations per mint and idle unheld
markets are pruned. No external data, timestamps, random state or lookup
tables participate. Synthetic exchange tests are external to the entry and
do not replace an official replay, sandbox grade or same-log fee diagnostic.

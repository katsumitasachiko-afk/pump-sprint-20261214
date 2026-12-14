# pump-sprint-20261214

[![make.fun competition](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2/katsumitasachiko-afk/pump-sprint-20261214/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2/katsumitasachiko-afk/pump-sprint-20261214/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2)

A deterministic paper trader for the six-hour Pump.fun replay. It waits for
dispersed buying on an established curve, confirms a controlled advance or a
recovered dip, then pyramids profitable campaigns toward a 1.6 SOL ceiling.
Total committed principal stays below 4.6 SOL. A paced breadth lane targets
26 completed mint round trips. Fee checks, creator-sale vetoes, hard stops,
trailing exits and portfolio drawdown controls constrain allocation.

Run with Python 3.13, no packages or network:

```sh
python3 -u main.py < replay.jsonl > actions.jsonl
```

Input is `hello`, then `batch` messages, then `done`, each as one JSON line.
Each batch receives one `reply` carrying its original sequence and orders;
hello and done have no response. All monetary decisions use integers.

See STRATEGY.md for exact controls and RESEARCH.md for pre-build evidence.
Synthetic checks establish mechanics and determinism; they do not establish
profitability on the house dataset or the unseen final window. Breadth costs
money, and execution gaps can exceed requested stops. MIT licensed.

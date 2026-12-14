#!/usr/bin/env python3
"""Causal demand waves with profitable campaign escalation."""
import json
import sys
from collections import deque
from dataclasses import dataclass, field

WIRE = "agent-fun/replay/v2"
SOL = 10**9
BPS = 10000
SCALE = 10**24
QUOTE = "11111111111111111111111111111111"


def reserves(row):
    return tuple(int(row.get(k, 0)) for k in
                 ("virtual_quote_reserves", "virtual_token_reserves",
                  "real_quote_reserves", "real_token_reserves"))


def price(curve):
    return curve[0] * SCALE // curve[1] if min(curve[:2]) > 0 else 0


def fee(n, rate):
    return (n * rate + BPS - 1) // BPS


def proceeds(tokens, curve, rates, network):
    q, t, real, _ = curve
    if min(tokens, q, t, real) <= 0:
        return 0
    gross = min(real, tokens * q // (t + tokens))
    return max(0, gross - sum(fee(gross, r) for r in rates) - network)


@dataclass
class Market:
    birth: int
    creator: str
    curve: tuple
    origin: int
    ticks: deque = field(default_factory=lambda: deque(maxlen=384))
    updated: int = 0
    rates: tuple = (0, 0)
    creator_sale: int = -10**12
    whale_sale: int = -10**12
    complete: bool = False

    def demand(self, since):
        buy = sell = 0
        wallets, slots = {}, set()
        for at, _, direction, user, amount in reversed(self.ticks):
            if at <= since:
                break
            if direction:
                buy += amount
                wallets[user] = wallets.get(user, 0) + amount
                if user and user != self.creator:
                    slots.add(at)
            else:
                sell += amount
        crowd = sum(bool(w) and w != self.creator for w in wallets)
        return buy, sell, crowd, len(slots), max(wallets.values(), default=0)

    def historical(self, at):
        return next((r[1] for r in reversed(self.ticks) if r[0] <= at), 0)

    def swing(self, since):
        rows = [r for r in self.ticks if r[0] >= since and r[1] > 0]
        if not rows:
            return 0, 0, 0, 0
        top = max(range(len(rows)), key=lambda i: rows[i][1])
        low = min(rows[top:], key=lambda r: r[1])
        return rows[top][0], rows[top][1], low[0], low[1]


@dataclass
class Campaign:
    lane: str
    paid: int = 0
    debit: int = 0
    credit: int = 0
    buys: int = 0
    attempts: int = 0
    opened: int = -1
    added: int = -1
    anchor: int = 0
    peak: int = 0
    trailing: int = 0
    waiting: str = ""
    exit_reason: str = ""
    retry: int = 0
    errors: int = 0
    closed: bool = False


class Engine:
    def __init__(self, greeting):
        if greeting["protocol"] != WIRE:
            raise ValueError("Unsupported wire protocol")
        caps, costs = greeting["caps"], greeting["fees"]
        self.start = int(greeting["capital"]["lamports"])
        self.cash = self.high = self.start
        self.network = sum(int(costs[k]) for k in ("base_fee_lamports", "priority_fee_lamports"))
        self.rates = tuple(int(costs[k]) for k in ("protocol_bps_fallback", "creator_bps_fallback"))
        self.seats = min(5, int(caps["max_open_positions"]))
        self.orders_cap = min(16, int(caps["max_orders_per_batch"]))
        self.depth = min(100, int(caps["max_order_bps_of_real_reserve"]))
        self.markets, self.marks, self.book, self.pending = {}, {}, {}, {}
        self.positions, self.arms, self.completed = {}, {}, set()
        self.sequence = self.slot = self.elapsed = 0
        self.epoch = self.clock = None
        self.clock_offset = 0
        self.halted = False

    def curve(self, mint):
        m = self.markets[mint]
        mark = self.marks.get(mint)
        return mark[1] if mark and mark[0] >= m.updated else m.curve

    def costs(self, mint):
        return tuple(max(a, b) for a, b in zip(self.rates, self.markets[mint].rates))

    def occupied(self):
        return set(self.positions) | {v[0] for v in self.pending.values() if v[1] == "buy"}

    def absorb(self, msg):
        self.slot = int(msg["slot"])
        if self.epoch is None:
            self.epoch = self.slot
        self.elapsed = max(self.elapsed, (self.slot - self.epoch) * 2 // 5)
        times = [int(e["block_time"]) for e in msg.get("events", []) if e.get("block_time") is not None]
        if times:
            if self.clock is None:
                self.clock, self.clock_offset = min(times), self.elapsed
            self.elapsed = max(self.elapsed, self.clock_offset + max(times) - self.clock)
        active = set()
        for e in msg.get("events", []):
            mint, kind = e.get("mint"), e.get("event")
            if kind == "CreateEvent" and mint not in self.markets:
                if e.get("quote_mint") != QUOTE or e.get("is_mayhem_mode") or e.get("is_cashback_enabled"):
                    continue
                c = reserves(e)
                m = Market(int(e["slot"]), e.get("creator", ""), c, price(c), updated=int(e["slot"]))
                m.ticks.append((m.birth, m.origin, False, "", 0))
                self.markets[mint] = m
            m = self.markets.get(mint)
            if m is None:
                continue
            if kind == "CompleteEvent":
                m.complete = True
            if kind != "TradeEvent":
                continue
            m.curve, m.updated = reserves(e), int(e["slot"])
            direction, who, amount = bool(e.get("is_buy")), e.get("user", ""), int(e.get("quote_amount", 0))
            m.rates = (int(e.get("fee_basis_points", 0)), int(e.get("creator_fee_basis_points", 0)))
            m.ticks.append((m.updated, price(m.curve), direction, who, amount))
            if not direction:
                if who and who == m.creator:
                    m.creator_sale = m.updated
                if amount * 100 >= (m.curve[2] + amount) * 8:
                    m.whale_sale = m.updated
            active.add(mint)
        for mark in msg.get("marks", []):
            self.marks[mark["mint"]] = (int(mark["slot"]), reserves(mark))
        self.cash = int(msg["account"]["cash_lamports"])
        self.positions = {p["mint"]: (int(p["token_amount"]), int(p["cost_lamports"]))
                          for p in msg["account"].get("positions", []) if int(p["token_amount"]) > 0}
        for f in msg.get("fills", []):
            request = self.pending.pop(f["client_id"], None)
            c = self.book.get(f["mint"])
            if c is None:
                continue
            if c.waiting == f["client_id"]:
                c.waiting = ""
            ok = f["status"] == "filled"
            amount = int(f["quote_lamports"]) if ok else 0
            toll = int(f.get("tx_fee_lamports", 0))
            if f["side"] == "buy":
                c.debit += amount + toll
                if ok:
                    c.paid += amount
                    c.buys += 1
                    c.opened = int(f["slot"]) if c.opened < 0 else c.opened
                    c.added = int(f["slot"])
                    c.anchor = request[3] if request else price(self.curve(f["mint"]))
                else:
                    c.retry = self.slot + 40
            else:
                c.credit += amount - toll
                c.errors = 0 if ok else c.errors + 1
                c.retry = self.slot + (2 if ok else min(15, 3 * c.errors))
        for mint, c in self.book.items():
            if c.paid and mint not in self.positions and not c.waiting:
                c.closed = True
                if c.paid >= 10_000_000:
                    self.completed.add(mint)
        if self.slot % 256 < 2:
            protected = self.occupied()
            for mint in sorted(tuple(self.markets)):
                m = self.markets[mint]
                if mint not in protected and (m.complete or self.slot - m.updated > 2400):
                    del self.markets[mint]
                    self.marks.pop(mint, None)
                    self.arms.pop(mint, None)
        return active

    @staticmethod
    def flow_pass(flow, buyers, net, share=62, concentration=50):
        b, s, crowd, slots, largest = flow
        return (crowd >= buyers and slots >= min(3, buyers) and b - s >= net
                and b * 100 >= (b + s) * share and largest * 100 <= b * concentration)

    def safe_market(self, m, depth, age=40):
        return (not m.complete and age <= self.slot - m.birth <= 18000
                and depth <= m.curve[2] <= 110 * SOL and min(m.curve) > 0
                and m.updated == self.slot and m.ticks[-1][2]
                and self.slot - m.creator_sale > 100 and self.slot - m.whale_sale > 28)

    def setup(self, m):
        p = price(m.curve)
        if not self.safe_market(m, 18 * SOL) or m.origin <= 0 or p * 10 < m.origin * 16:
            return ""
        if not self.flow_pass(m.demand(self.slot - 36), 4, 350_000_000):
            return ""
        if not self.flow_pass(m.demand(self.slot - 120), 7, 700_000_000, 60, 42):
            return ""
        hi_at, hi, lo_at, lo = m.swing(self.slot - 480)
        if (hi >= m.origin * 2 and 8 <= self.slot - hi_at <= 220
                and self.slot - lo_at <= 36 and hi * 7600 <= p * BPS <= hi * 9500
                and lo * 10200 <= p * BPS <= lo * 10800):
            return "rebound"
        old, mid, quick = (m.historical(self.slot - n) for n in (90, 24, 6))
        if (min(old, mid, quick) > 0 and old * 10800 <= p * BPS <= old * 17500
                and mid * 10250 <= p * BPS <= mid * 11500
                and p * BPS <= quick * 10800 and p * BPS >= hi * 9750):
            return "advance"
        return ""

    def confirmed(self, mint, label):
        p = price(self.markets[mint].curve)
        old = self.arms.get(mint)
        if old is None or old[0] != label or self.slot - old[1] > 26:
            self.arms[mint] = (label, self.slot, p)
            return False
        if not old[2] * 9900 <= p * BPS <= old[2] * 10500:
            self.arms.pop(mint, None)
            return False
        return self.slot - old[1] >= 2 and self.flow_pass(
            self.markets[mint].demand(old[1]), 2, 140_000_000, 60, 65)

    def breadth_due(self):
        return 0 if self.elapsed < 1200 else min(26, 3 + (self.elapsed - 1200) * 23 // 13200)

    def prospective(self):
        return len(self.completed | {m for m in self.occupied() if
                   self.book[m].paid >= 10_000_000 or self.book[m].waiting})

    def breadth_signal(self, m):
        stage = int(self.elapsed >= 7200) + int(self.elapsed >= 14400)
        if not self.safe_market(m, (5, 3, 2)[stage] * SOL, (40, 24, 12)[stage]):
            return False
        old, p = m.historical(self.slot - 24), price(m.curve)
        return (old > 0 and old * (10000, 9850, 9700)[stage] <= p * BPS <= old * 11200
                and self.flow_pass(m.demand(self.slot - 48), (4, 3, 2)[stage],
                                   (180_000_000, 100_000_000, 50_000_000)[stage], 58, 70))

    def budget(self, mint, lane, adding):
        c = self.book.get(mint)
        pending = sum(v[2] for v in self.pending.values() if v[1] == "buy")
        committed = pending + sum(p[1] for p in self.positions.values())
        curve = self.curve(mint)
        target = 22_000_000 if lane == "breadth" else (550_000_000 if adding else 500_000_000)
        n = min(target, curve[2] * self.depth // BPS,
                1_600_000_000 - (c.paid if adding else 0),
                min(4_600_000_000, self.start * 46 // 100) - committed,
                self.cash - self.start // 2 - pending - (len(self.pending) + 8) * self.network)
        minimum = 14_000_000 if lane == "breadth" else 160_000_000
        if n < minimum:
            return 0
        # Approximate flat round-trip drag before allocating a ticket.
        drag = 2 * sum(self.costs(mint)) + 2 * self.network * BPS // n + n * BPS // max(1, curve[0])
        return n if drag <= (800 if lane == "breadth" else 650) else 0

    def emit(self, mint, side, amount):
        self.sequence += 1
        identity = "wave" + str(self.sequence)
        c = self.book[mint]
        tolerance = 500 if side == "buy" else min(
            8000, (3600 if c.exit_reason == "urgent" else 2200) + c.errors * 1000)
        order = dict(client_id=identity, mint=mint, side=side, max_slippage_bps=tolerance)
        order["quote_lamports" if side == "buy" else "token_amount"] = str(amount)
        c.waiting = identity
        c.attempts += side == "buy"
        self.pending[identity] = (mint, side, amount, price(self.markets[mint].curve))
        self.arms.pop(mint, None)
        return order

    def exit_size(self, mint):
        """Leave room under real liquidity; successful partial exits keep intent."""
        tokens = self.positions[mint][0]
        q, t, liquid, _ = self.curve(mint)
        usable = liquid * 97 // 100
        if min(q, t, usable) <= 0:
            return 0
        if q * tokens // (t + tokens) <= usable:
            return tokens
        return min(tokens, max(0, usable * t // max(1, q - usable)))

    def decide(self, msg):
        active = self.absorb(msg)
        values = {m: proceeds(p[0], self.curve(m), self.costs(m), self.network)
                  for m, p in self.positions.items() if m in self.markets}
        equity = self.cash + sum(values.values())
        self.high = max(self.high, equity)
        dd = (self.high - equity) * BPS // max(1, self.high)
        self.halted |= dd >= 3000 or equity * 100 <= self.start * 70
        orders = []
        for mint in sorted(self.positions):
            c, m = self.book.get(mint), self.markets.get(mint)
            if c is None or m is None:
                continue
            gain = (c.credit + values[mint] - c.debit) * BPS // max(1, c.debit)
            unit = values[mint] * SCALE // self.positions[mint][0]
            c.peak = max(c.peak, unit)
            if gain >= 2200:
                c.trailing = max(c.trailing, 8500)
            if gain >= 6000:
                c.trailing = 8900
            breadth = c.lane == "breadth"
            stop = gain <= (-700 if breadth else -1600)
            supply = m.creator_sale >= c.opened or self.slot - m.whale_sale <= 8
            trail = c.trailing and unit * BPS <= c.peak * c.trailing
            stale = self.slot - m.updated >= (28 if breadth else 180)
            timeout = self.slot - c.opened >= (14 if breadth else 1400)
            stalled = not breadth and self.slot - c.opened >= 240 and gain < 400
            if self.halted or stop or supply:
                c.exit_reason = "urgent"
            elif trail or stale or timeout or stalled or gain >= (1200 if breadth else 11000) or self.elapsed >= 21200:
                c.exit_reason = c.exit_reason or "close"
            if c.exit_reason and not c.waiting and not m.complete and self.slot >= c.retry and len(orders) < self.orders_cap:
                size = self.exit_size(mint)
                if size:
                    orders.append(self.emit(mint, "sell", size))
        if self.halted or dd >= 2000 or self.elapsed >= 21000:
            return orders
        behind = self.prospective() < self.breadth_due()
        candidates = []
        for mint in sorted(active):
            if mint not in self.markets:
                continue
            m, c = self.markets[mint], self.book.get(mint)
            if c and (c.closed or c.waiting or c.exit_reason or self.slot < c.retry):
                continue
            if mint in self.positions:
                gain = (c.credit + values[mint] - c.debit) * BPS // max(1, c.debit)
                p = price(m.curve)
                _, hi, lo_at, lo = m.swing(self.slot - 100)
                rebound = hi * 8600 <= p * BPS <= hi * 9700 and lo * 10150 <= p * BPS <= lo * 10600 and self.slot - lo_at <= 24
                advance = p * BPS >= c.anchor * 11000 and p * BPS >= hi * 9800
                if (c.lane != "breadth" and c.buys < 4 and c.attempts < 6 and gain >= 700
                        and self.slot - c.added >= 12 and self.safe_market(m, 20 * SOL)
                        and self.flow_pass(m.demand(self.slot - 32), 4, 350_000_000, 65, 48)
                        and (advance or rebound and lo * BPS >= c.anchor * 10300)
                        and self.confirmed(mint, "scale" + str(c.buys))):
                    candidates.append((1, -gain, mint, c.lane, True))
                continue
            if c and c.attempts >= 2:
                continue
            signal = self.setup(m)
            if signal and self.confirmed(mint, signal):
                candidates.append((0, -m.demand(self.slot - 120)[2], mint, signal, False))
            elif not signal:
                self.arms.pop(mint, None)
                if behind and mint not in self.completed and self.breadth_signal(m):
                    candidates.append((2, -m.demand(self.slot - 48)[2], mint, "breadth", False))
        buys = 0
        for _, _, mint, lane, adding in sorted(candidates):
            if len(orders) >= self.orders_cap or buys >= 2 or self.sequence >= 1000:
                break
            occupied = self.occupied()
            if not adding and len(occupied) >= self.seats:
                continue
            if not adding and lane != "breadth" and behind and self.seats > 1 and len(occupied) >= self.seats - 1:
                continue
            if lane == "breadth":
                loss = sum(c.credit - c.debit + values.get(m, 0) for m, c in self.book.items() if c.lane == "breadth")
                if self.prospective() >= self.breadth_due() or loss <= -100_000_000:
                    continue
                if any(self.book[m].lane == "breadth" for m in occupied):
                    continue
            size = self.budget(mint, lane, adding)
            if size:
                if mint not in self.book:
                    self.book[mint] = Campaign(lane)
                elif not self.book[mint].paid:
                    self.book[mint].lane = lane
                orders.append(self.emit(mint, "buy", size))
                buys += 1
        return orders


def main():
    engine = None
    for line in sys.stdin.buffer:
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello" and engine is None:
            engine = Engine(msg)
        elif kind == "batch" and engine is not None:
            reply = dict(type="reply", seq=msg["seq"], orders=engine.decide(msg))
            print(json.dumps(reply, separators=(",", ":")), flush=True)
        elif kind == "done" and engine is not None:
            return
        else:
            raise ValueError("Invalid replay message sequence")
    raise EOFError("Replay ended without done")


if __name__ == "__main__":
    main()

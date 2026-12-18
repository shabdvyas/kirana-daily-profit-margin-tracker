"""Kirana Daily Profit Margin Tracker - stdlib only."""
from dataclasses import dataclass, field
from collections import defaultdict

@dataclass
class Sale:
    category: str
    revenue: float
    cost: float
    wastage_cost: float = 0.0

    @property
    def gross_profit(self):
        return self.revenue - self.cost - self.wastage_cost

    @property
    def margin_pct(self):
        return self.gross_profit / self.revenue * 100 if self.revenue else 0.0

@dataclass
class DayBook:
    sales: list = field(default_factory=list)
    fixed_costs: dict = field(default_factory=dict)  # rent, staff, electricity per day

    def add(self, sale):
        self.sales.append(sale)

    def totals(self):
        revenue = sum(s.revenue for s in self.sales)
        profit = sum(s.gross_profit for s in self.sales)
        fixed = sum(self.fixed_costs.values())
        return revenue, profit, fixed, profit - fixed

    def by_category(self):
        agg = defaultdict(lambda: [0.0, 0.0, 0.0])
        for s in self.sales:
            a = agg[s.category]
            a[0] += s.revenue; a[1] += s.gross_profit; a[2] += s.wastage_cost
        return {k: {"revenue": v[0], "profit": v[1], "wastage": v[2],
                    "margin": round(v[1] / v[0] * 100, 1) if v[0] else 0}
                for k, v in agg.items()}

    def break_even_revenue(self):
        revenue, profit, fixed, _ = self.totals()
        margin = profit / revenue if revenue else 0
        return round(fixed / margin, 2) if margin > 0 else float("inf")

    def monthly_projection(self, days=26):
        _, _, _, net = self.totals()
        return round(net * days, 2)

def demo():
    book = DayBook(fixed_costs={"rent": 800, "staff": 1200, "electricity": 250, "transport": 150})
    for s in [Sale("atta/rice/dal", 8500, 7480, 40), Sale("milk & dairy", 4200, 3780, 180),
              Sale("snacks & biscuits", 3600, 2880, 30), Sale("personal care", 2400, 1680, 0),
              Sale("vegetables", 3100, 2480, 420), Sale("beverages", 1900, 1425, 60),
              Sale("household", 2100, 1575, 0)]:
        book.add(s)
    revenue, gross, fixed, net = book.totals()
    print(f"Revenue Rs{revenue:,.0f} | Gross profit Rs{gross:,.0f} ({gross/revenue*100:.1f}%)")
    print(f"Fixed costs Rs{fixed:,.0f}/day | NET Rs{net:,.0f}/day")
    print("\nCategory margins:")
    cats = book.by_category()
    for name, d in sorted(cats.items(), key=lambda kv: -kv[1]["margin"]):
        print(f"  {name:20s} rev Rs{d['revenue']:>7,.0f} margin {d['margin']:5.1f}% wastage Rs{d['wastage']:,.0f}")
    worst = min(cats, key=lambda k: cats[k]["margin"])
    print(f"\nWeakest category: {worst} ({cats[worst]['margin']}%) - check pricing/wastage")
    print(f"Break-even sales needed: Rs{book.break_even_revenue():,.0f}/day")
    print(f"Projected monthly net (26 days): Rs{book.monthly_projection():,.0f}")
    total_wastage = sum(s.wastage_cost for s in book.sales)
    print(f"Wastage today Rs{total_wastage:,.0f} = {total_wastage/revenue*100:.1f}% of revenue")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()

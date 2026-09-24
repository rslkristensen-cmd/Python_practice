# w39-2 Demo — Classes & Type Hints
#
# Instructor/reference demo — run it top-to-bottom (`uv run concepts_demo.py`), or step
# through it in the Console section by section. Covers classes, dunders, class vs.
# instance attributes, default args, and a peek at dataclasses. No TODOs, built-ins only.

# --- 1. Objects you already use --------------------------------------------------
# Every method call below is "an object bundling data with behaviour" — the pattern
# we're about to write ourselves.
text = "east"
print(text.upper())          # str is an object; .upper() is its method

numbers = [3, 1, 2]
numbers.sort()                # list is an object; .sort() mutates it in place
print(numbers)

# --- 2. A first class ---------------------------------------------------------
# __init__ is the constructor: it runs once, when the object is created, and sets
# up attributes via `self`. Methods are just functions that live on the class and
# take `self` as their first parameter — Python passes the object in automatically.
class RegionReport:
    def __init__(self, region, revenue):
        self.region = region
        self.revenue = revenue

    def total(self):
        return sum(self.revenue)

    def average(self):
        return self.total() / len(self.revenue)

east = RegionReport("East", [51.0, 48.5, 60.2, 47.1])
west = RegionReport("West", [22.0, 19.4, 25.1])

print(east.region, east.total(), round(east.average(), 1))
print(west.region, west.total(), round(west.average(), 1))

# Independence: two objects from the same class, each with its own data.
east.revenue.append(100.0)
print(east.revenue, "vs", west.revenue)      # only east changed

# --- 3. Class attributes vs. instance attributes -----------------------------
# An attribute defined on the class body (not inside __init__) is shared by every
# instance — until an instance sets its OWN attribute of the same name, which then
# shadows the class-level one just for that object.
class Counter:
    count = 0                    # class attribute — one copy, shared

    def __init__(self, name):
        self.name = name          # instance attribute — one per object

    def bump(self):
        Counter.count += 1        # mutate the shared, class-level copy

c1 = Counter("a")
c2 = Counter("b")
c1.bump()
c1.bump()
c2.bump()
print(Counter.count, c1.count, c2.count)      # 3 everywhere — same shared counter

# The trap: assigning `self.count = ...` would instead create a fresh INSTANCE
# attribute on that one object, silently detaching it from the shared class one.
c1.count = 999
print(Counter.count, c1.count, c2.count)      # class copy untouched; only c1 diverged

# --- 4. Default parameter values -----------------------------------------------
# __init__ parameters can have defaults, exactly like any function.
class Target:
    def __init__(self, region, goal=50.0):
        self.region = region
        self.goal = goal

print(Target("East").goal)          # 50.0 — used the default
print(Target("West", 30.0).goal)    # 30.0 — overridden

# --- 5. Dunder methods: making objects print/compare nicely -------------------
# By default, printing an object just shows its memory address — not useful.
# __repr__ (and __str__) let a class control its own printed form. __eq__ lets you
# define what "==" means for two instances of this class.
class Point:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

p1 = Point(1.0, 2.0)
p2 = Point(1.0, 2.0)
print(p1)                     # uses __repr__ -> "Point(1.0, 2.0)"
print(p1 == p2)                # True via __eq__ — without it, this would be False
                                # (default == compares identity, i.e. "same object?")

# --- 6. Type hints: the basic vocabulary ---------------------------------------
name: str = "Python"
count: int = 42
price: float = 19.95
active: bool = True
revenue: list[float] = [51.0, 48.5, 60.2]
targets: dict[str, int] = {"East": 16, "West": 7}
point: tuple[float, float] = (55.4, 10.4)
grid: list[dict[str, float]] = [{"x": 1.0, "y": 2.0}, {"x": 3.0, "y": 4.0}]   # nested

for value in (name, count, price, active, revenue, targets, point, grid):
    print(type(value).__name__, "->", value)

# --- 7. Hints don't enforce — they inform --------------------------------------
def average(values: list[float]) -> float:
    return sum(values) / len(values)

print(average([1, 2, 3]))          # ints passed where floats were promised — runs fine
print(average(["a", "b"]) if False else "skipped — this WOULD raise a real TypeError")

# --- 8. Optional values: X | None -----------------------------------------------
def find_manager(region: str) -> str | None:
    managers = {"East": "Mette", "West": "Jonas"}
    return managers.get(region)

def target_for(region: str) -> int | None:
    targets = {"East": 16, "West": 7, "North": 12}
    return targets.get(region)

for r in ("East", "Nowhere"):
    manager = find_manager(r)
    # the type hint documents that `manager` might be None — so we handle it:
    print(r, "->", manager if manager is not None else "no manager on file")

# --- 9. A fully typed class ----------------------------------------------------
class TypedRegionReport:
    def __init__(self, region: str, revenue: list[float]) -> None:
        self.region = region
        self.revenue = revenue

    def total(self) -> float:
        return sum(self.revenue)

    def average(self) -> float:
        return self.total() / len(self.revenue)

    def classify(self) -> str:
        return "high" if self.average() >= 50 else "low"

    def __repr__(self) -> str:
        return f"TypedRegionReport({self.region!r}, total={self.total():.1f})"

reports = [
    TypedRegionReport("East", [51.0, 48.5, 60.2]),
    TypedRegionReport("West", [22.0, 19.4, 25.1]),
    TypedRegionReport("North", [44.0, 39.5, 47.2]),
]
for r in reports:
    print(r, "->", r.classify())

# Sorting objects: `key=` picks what to compare on — here, total revenue.
by_total = sorted(reports, key=lambda r: r.total(), reverse=True)
print([r.region for r in by_total])

# --- 10. A peek ahead: dataclasses -------------------------------------------
# Writing __init__ (and __repr__, and __eq__) by hand for a "just holds typed
# data" class is repetitive. @dataclass generates all of that from the type-hinted
# attributes alone. Not required for this course, but you'll see it in the wild —
# e.g. pydantic models (deployment) look and feel like a stricter dataclass.
from dataclasses import dataclass

@dataclass
class RegionTarget:
    region: str
    goal: float = 50.0          # defaults work here too

t1 = RegionTarget("East", 60.0)
t2 = RegionTarget("East", 60.0)
print(t1)               # __repr__ generated for free: RegionTarget(region='East', goal=60.0)
print(t1 == t2)          # __eq__ generated for free: compares field-by-field, True here

# --- 11. Refactor, end to end: loose script -> typed class ----------------------
# BEFORE: parallel lists + free functions — the shape lab.py asks you to replace.
regions_before = ["East", "West", "North"]
revenues_before = [[51.0, 48.5, 60.2], [22.0, 19.4, 25.1], [44.0, 39.5, 47.2]]

def total_fn(rev):
    return sum(rev)

def classify_fn(rev):
    avg = sum(rev) / len(rev)
    return "high" if avg >= 50 else "low"

for name_, rev_ in zip(regions_before, revenues_before):
    print(name_, total_fn(rev_), classify_fn(rev_))

# AFTER: same output, data + behaviour travelling together, types self-documenting.
reports_after = [TypedRegionReport(n, rev) for n, rev in zip(regions_before, revenues_before)]
for r in reports_after:
    print(r.region, r.total(), r.classify())

# --- 12. The class in its own module -------------------------------------------
# region_report.py in this folder holds the same TypedRegionReport shape under the
# name `RegionReport` — proof that a class imports exactly like a function (w37-1).
from region_report import RegionReport

east_imported = RegionReport("East", [51.0, 48.5, 60.2, 47.1])
print(east_imported.region, east_imported.total(), east_imported.classify())

print("concepts_demo.py ran to the end OK")

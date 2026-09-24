# w39-2 Lab — WORKED SOLUTION (instructor)
#
# Fully worked version of `lab.py`. Runs top-to-bottom with `python solution.py`
# (or `uv run python solution.py`) — built-ins only. Brief "why" notes inline.
# Keep this out of the student handout.

# ## 1. Author a class  (objective 1)

class RegionReport:
    def __init__(self, region, revenue):
        self.region = region
        self.revenue = revenue

    def total(self):
        return sum(self.revenue)

    def average(self):
        return self.total() / len(self.revenue)

    # TODO (classify) solved — added here so the class is complete:
    def classify(self):
        return "high" if self.average() >= 50 else "low"


east = RegionReport("East", [51.0, 48.5, 60.2, 47.1])
print(east.region, east.total(), round(east.average(), 1))

# TODO: a second, independent object
west = RegionReport("West", [22.0, 19.4, 25.1])
print(west.region, round(west.average(), 1))   # 22.2 — its own data, not east's

# TODO: classify (method added above)
print(east.classify())    # 'high' (avg ~51.7)
print(west.classify())    # 'low'  (avg ~22.2)

# ## 2. Type hints  (objective 2)

def average(revenue: list[float]) -> float:
    return sum(revenue) / len(revenue)

print(average([51.0, 48.5, 60.2]))

# TODO: annotate summarise
def summarise(region: str, revenue: list[float]) -> str:
    return f"{region}: {sum(revenue):.0f} total"

print(summarise("East", [51.0, 48.5]))    # 'East: 100 total'

def find_manager(region: str) -> str | None:
    managers = {"East": "Mette", "West": "Jonas"}
    return managers.get(region)

print(find_manager("East"))
print(find_manager("Nowhere"))

# TODO: target_for returning int | None
def target_for(region: str) -> int | None:
    targets = {"East": 16, "West": 7, "North": 12}
    return targets.get(region)

print(target_for("North"))    # 12
print(target_for("South"))    # None

# ## 3. Type a class  (objective 2)

# TODO: RegionReport with type hints throughout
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


r = TypedRegionReport("East", [51.0, 48.5, 60.2])
print(r.total(), round(r.average(), 1), r.classify())

# ## 4. Refactor a loose script into a class  (objective 3)

# BEFORE
regions  = ["East", "West", "North"]
revenues = [[51.0, 48.5, 60.2], [22.0, 19.4, 25.1], [44.0, 39.5, 47.2]]

def total(rev): return sum(rev)
def classify(rev):
    avg = sum(rev) / len(rev)
    return "high" if avg >= 50 else "low"

for name, rev in zip(regions, revenues):
    print(name, total(rev), classify(rev))

# AFTER — refactored to the typed class; data + behaviour travel together.
reports = [TypedRegionReport(name, rev) for name, rev in zip(regions, revenues)]
for r in reports:
    print(r.region, r.total(), r.classify())

# ## 5. Move the class into its own module  (objective 3)
#
# Same move as w37-1 (a function into `greeting.py`), now applied to the class: it now
# lives in `region_report.py`, in this same folder.

from region_report import RegionReport

east2 = RegionReport("East", [51.0, 48.5, 60.2, 47.1])
print(east2.region, east2.total(), east2.classify())    # identical behaviour, imported

# ## 6. Save your work
# ```bash
# git add -A
# git commit -m "Complete w39-2 lab: classes and type hints"
# ```

print("solution.py ran to the end OK")

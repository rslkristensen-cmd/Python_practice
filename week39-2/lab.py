# w39-2 Lab — Classes & Type Hints
#
# A plain script — work through it top-to-bottom in Positron. Fill in every `# TODO`.
# Built-in Python only — no libraries. Finish with a `git commit` (last section).

# ## 1. Author a class  (objective 1)

# A first class: bundles a region's name + revenue with methods that act on them.
class RegionReport:
    def __init__(self, region, revenue):
        self.region = region
        self.revenue = revenue

    def total(self):
        return sum(self.revenue)

    def average(self):
        return self.total() / len(self.revenue)
# the part beneith is added as a to do
    def classify(self):
        return "high" if self.average() >= 50 else "low"


east = RegionReport("East", [51.0, 48.5, 60.2, 47.1])
print(east.region, east.total(), round(east.average(), 1))

# TODO: create a SECOND RegionReport for "West" with revenue [22.0, 19.4, 25.1].
# Print its region and its (rounded) average. Confirm it's independent of `east`.

west = RegionReport("West", [22.0, 19.4, 25.1])
print(west.region, west.total(), round(east.average(), 1))

# TODO: add a method `classify(self)` to RegionReport that returns "high" if the
# average revenue is >= 50, else "low". (Edit the class above, then re-create
# `east` and print east.classify().)
# Hint: use self.average() inside the method.

print(east.classify())
print(west.classify())

# prints "high" = east and "low" = west

# ## 2. Type hints  (objective 2)

# A hint says what goes in and what comes out. It documents; it does NOT enforce.
def average(revenue: list[float]) -> float:
    return sum(revenue) / len(revenue)

print(average([51.0, 48.5, 60.2]))

# TODO: annotate this function with type hints.
#   - `region` is a str, `revenue` is a list[float]
#   - it returns a str
# def summarise(region, revenue):
#     return f"{region}: {sum(revenue):.0f} total"
# Then call summarise("East", [51.0, 48.5]) and print it.

def summarise(region, revenue):
    return f"{region}: {sum(revenue):.0f} total" 
# the :.0f makes it so it rounds to nearest, if it was ":.1f" one decimal would be

print(summarise("East", [51.0, 48.5])) 
# this takes the toal of the [] so 99,5 but :.0f makes it rounded


# Optional values: "an X, or None". .get() returns None when the key is missing.
def find_manager(region: str) -> str | None:
    managers = {"East": "Mette", "West": "Jonas"}
    return managers.get(region)

print(find_manager("East"))
print(find_manager("Nowhere"))

# TODO: write `target_for(region: str) -> int | None` that looks up a region in
# {"East": 16, "West": 7, "North": 12} and returns its target, or None if absent.
# Print target_for("North") and target_for("South").

def taget_for(region: str) -> int | None:
    regions = {"East": 16, "West": 7, "North": 12}
    return regions.get(region)

print(taget_for("North"))
print(taget_for("South"))

# ## 3. Type a class  (objective 2)

# TODO: rewrite RegionReport with type hints on __init__ and the methods:
#   - __init__(self, region: str, revenue: list[float]) -> None
#   - total(self) -> float
#   - average(self) -> float
#   - classify(self) -> str
# Then create one and print total/average/classify.

class TypedRegionReport:
    def __init__(self, region: str, revenue: list[float]) -> None:
        self.region = region
        self.revenue = revenue

    def total(self) -> float:
        return sum(self.revenue)

    def average(self) -> float:
        return self.total() / len(self.revenue)
# the part beneith is added as a to do
    def classify(self) -> str:
        return "high" if self.average() >= 50 else "low"

east = TypedRegionReport("East", [20, 100, 60.2, 49])
print(east.region, east.total(), round(east.average(), 1))
print(east.classify())

# ## 4. Refactor a loose script into a class  (objective 3)

# BEFORE — parallel lists + free functions, no types. Run it to see the output.
regions  = ["East", "West", "North"]
revenues = [[51.0, 48.5, 60.2], [22.0, 19.4, 25.1], [44.0, 39.5, 47.2]]

def total(rev): return sum(rev)
def classify(rev):
    avg = sum(rev) / len(rev)
    return "high" if avg >= 50 else "low"

for name, rev in zip(regions, revenues):
    print(name, total(rev), classify(rev))

# TODO: refactor the BEFORE section using your typed RegionReport class.
#   - build a list `reports` of RegionReport objects (one per region)
#     (hint: a list comprehension with zip(regions, revenues))
#   - loop over `reports` and print r.region, r.total(), r.classify()
# Same output as BEFORE, but data + behaviour now travel together.

reports = [TypedRegionReport(name, rev) for name, rev in zip(regions, revenues)]
for r in reports:
    print(r.region, r.total(), r.classify())

# ## 5. Move the class into its own module  (objective 3)
#
# Remember w37-1: you moved a FUNCTION into its own file (`greeting.py`) and imported it
# with `from greeting import greet`. A class is just another name a module can hold — the
# same move works unchanged.
#
# TODO:
#   1. Create a new file `region_report.py` in this same folder.
#   2. Move your typed `RegionReport` class (from section 3) into it — nothing else, just
#      the class definition (with its type hints).
#   3. Back here, delete/comment out the in-file class definition and instead add:
#          from region_report import RegionReport
#   4. Re-run the script to confirm the import works.

from region_report import TypedRegionReport

east2 = TypedRegionReport("East", [20, 100, 60.2, 49])
print(east2.region, east2.total(), round(east2.average(), 1))
print(east2.classify())

# TODO: import RegionReport from region_report.py (see steps above), then re-create an
# object and print region/total/classify to confirm the import worked.


# ## 6. Save your work  (the git habit)
# ```bash
# git add -A
# git commit -m "Complete w39-2 lab: classes and type hints"
# ```

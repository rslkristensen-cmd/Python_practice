# --- region_report.py ---
# A class is just as importable as a function (w37-1): one file, one clear job.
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
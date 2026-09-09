# w37-1 Lab — WORKED SOLUTION (instructor)
#
# Fully worked version of `lab.py`. A plain script — runs top-to-bottom with
# `uv run solution.py` — built-ins only, plus `greeting.py` (same folder).
# Brief "why" notes inline. Keep this out of the student handout.

# --- 1. Functions  (objective 1) ---------------------------------------------

def classify(value):
    """Return 'high' / 'medium' / 'low' for a numeric value."""
    if value >= 50:
        return "high"
    elif value >= 30:
        return "medium"
    return "low"

print(classify(51), classify(38), classify(12))

def net_revenue(gross, cost):
    return gross - cost

print(net_revenue(100, 62))          # 38

def to_dkk(amount, rate=7.44):
    return amount * rate

print(to_dkk(10))                    # 74.4  (default rate)
print(to_dkk(10, rate=7.50))         # 75.0  (keyword override)

raw = "  East Region  "
print(raw.strip())
print(raw.strip().upper())

messy = "  north  "
print(messy.strip().upper())         # 'NORTH' — strip whitespace, then uppercase

region = "North"
revenue = 42.34
print(f"{region}: {revenue:.1f} mDKK")   # 'North: 42.3 mDKK'

# --- 2. Scope  (objective 2) --------------------------------------------------

def net_margin(gross, cost):
    margin = gross - cost      # local to this function
    return margin

print(net_margin(100, 62))

# `print(margin)` here would raise NameError — left commented, demonstrated
# live in the lecture slides instead.

def to_dkk_good(amount, rate):
    return amount * rate

rate = 7.44
print(to_dkk_good(10, rate))         # 74.4 — explicit where the value comes from

# --- 3. Modules — functions in their own file  (objective 4) -----------------
# `greeting.py` (same folder) defines one function, `greet(name)`.

from greeting import greet

print(greet("Martin"))               # 'Hello, Martin!'

# --- 4. Debugging: read the traceback, then fix it  (objective 5) ------------
# The FIXED versions below run cleanly. Each comment names the original error.

# was KeyError: 'Est'  -> correct key is "East"
revenue_by_region = {"North": 42, "South": 30, "East": 51}
print(revenue_by_region["East"])     # 51

# was IndexError: index 3 out of range (0,1,2) -> use -1 for the last item
data = [10, 20, 30]
print(data[-1])                      # 30

# was TypeError: can't concatenate str + int -> use an f-string
count = 5
print(f"items: {count}")             # 'items: 5'

# was NameError: 'totl' not defined -> fix the typo
total = sum([42, 30, 51])
print(total)                         # 123

# PREDICT then RUN — slice [1:3] takes indexes 1 and 2 (3 excluded)
sales = [42, 30, 51, 22, 38]
print(sales[1:3])                    # [30, 51]

# --- 5. Put it together  (objectives 1 & 4) -----------------------------------

values = [12, 35, 51, 60, 28]
labels = []
for v in values:
    labels.append(classify(v))
print(labels)                        # ['low', 'medium', 'high', 'high', 'low']

# --- 6. Save your work  (the git habit) ---------------------------------------
# git add -A
# git commit -m "Complete w37-1 lab: functions"

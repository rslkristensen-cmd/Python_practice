# w37-1 Lab — Functions
#
# A plain script — run it top-to-bottom (`uv run lab.py`), or step through it in
# the Console section by section. Fill in every `# TODO`. Built-in Python only —
# no libraries. Finish with a `git commit` (last section).
#
# Some sections in section 4 are MEANT to raise errors — that's the point. Read
# the traceback, then fix them.

# --- 1. Functions  (objective 1) ---------------------------------------------

def classify(value):
    """Return 'high' / 'medium' / 'low' for a numeric value."""
    if value >= 50:
        return "high"
    elif value >= 30:
        return "medium"
    return "low"

print(classify(51), classify(38), classify(12))

# TODO: write a function `net_revenue(gross, cost)` that returns gross - cost.
# Then call it with 100 and 62 and print the result (expect 38).

def net_revenue(gross,cost):
    return gross-cost
print(net_revenue(100,62))

# TODO: write `to_dkk(amount, rate=7.44)` with a DEFAULT rate.
# Call it once using the default, and once passing rate=7.50 as a keyword.
# Print both results.
def to_dkk(amount, rate=8):
    return amount * rate

print(to_dkk(10))
print(to_dkk(10, rate=7.5))

raw = "  East Region  "
print(raw.strip())                 # -> 'East Region'
print(raw.strip().upper())         # chain: strip then upper

# TODO: given the string below, chain methods to turn it into "NORTH".
# (hint: .strip() then .upper())
messy = "  north  "
print(messy.strip().upper())         # chain: strip then upper

# TODO: using an f-string, print "North: 42.3 mDKK" from these two variables,
# with the number rounded to ONE decimal place. (hint: f"...{value:.1f}...")
region = "North"
revenue = 42.34

print(f"{region}: {revenue:.1f} mDKK") # prints with one decimal


# --- 2. Scope  (objective 2) --------------------------------------------------

# Run this, then look at the NEXT section before running it.
def net_margin(gross, cost):
    margin = gross - cost      # local to this function
    return margin

print(net_margin(100, 62))

# BROKEN — meant to fail. RUN it, read the error, and in a comment
# below explain in one sentence WHY `margin` is not defined out here.
print(margin)

# from above we see that margin is given as a function of gross - cost, but it is named net_margin

# TODO: this function reads a global `rate` instead of taking it as a parameter
# — that's the fragile pattern from the slides. Rewrite it below as
# `to_dkk_good(amount, rate)` that takes rate as a parameter instead, then
# call it with amount=10 and rate=7.44 and print the result.
rate = 7.44

def to_dkk_bad(amount):
    return amount * rate

def to_dkk_good(amount, rate):
    return amount*rate

result = to_dkk_good(amount=10, rate=7.44)
print(result)


# --- 3. Modules — functions in their own file  (objective 4) -----------------
# `greeting.py` (same folder) defines one function, `greet(name)`.

# TODO: import `greet` from `greeting.py` and call it with your own name.
# (hint: from greeting import greet)

from greeting import greet
print(greet("Rune"))


# --- 4. Debugging: read the traceback, then fix it  (objective 5) ------------
# Each block below is broken. RUN it first, read the error's last line
# (type + message), then FIX the code so it works.

# BROKEN — run it, read the error, then fix the typo.
revenue = {"North": 42, "South": 30, "East": 51}
print(revenue["East"])          # TODO: fix me

# BROKEN — an off-by-one. There are 3 items (indexes 0,1,2).
data = [10, 20, 30]
print(data[2])                 # TODO: make it print the LAST item (30)

# BROKEN — you can't add a str and an int directly.
count = 5
print(f"items: {count}")       # TODO: fix so it prints "items: 5"

# BROKEN — a name is misspelt / undefined.
total = sum([42, 30, 51])
print(total)                    # TODO: fix me

# PREDICT then RUN: what does this print? Write your guess in a comment first.
sales = [42, 30, 51, 22, 38]
print(sales[1:3])              # your prediction: prints 30,51 and 22

# --- 5. Put it together  (objectives 1 & 4) -----------------------------------

# TODO: using your `classify` function from section 1, build a list of labels
# for these values by looping and calling `classify` on each one, appending
# the result to a new list.
# Expected: ['low', 'medium', 'high', 'high', 'low']
values = [12, 35, 51, 60, 28]

labels = []
for v in values:
    labels.append(classify(v))
print(labels)                

# --- 6. Save your work  (the git habit) ---------------------------------------
# In a terminal, from your course project folder:
#
# git add -A
# git commit -m "Complete w37-1 lab: functions"

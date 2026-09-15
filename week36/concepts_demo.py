# w37-1 Demo — Functions, Scope, Modules & Debugging
#
# Errors below are caught with try/except so the whole file still runs
# top-to-bottom — the tracebacks are printed so you can read them, but they
# don't stop the script.
# --- 1. Functions: def, return, and print vs. return -------------------------
def classify(value):
    """Return 'high' / 'medium' / 'low' for a numeric value."""
    if value >= 50:
        return "high"
    elif value >= 30:
        return "medium"
    return "low"

print(classify(51), classify(38), classify(12))


def conversion(value, rate=7.47):
    return value*rate
print(conversion(100)) # takes the current rate
---------------- ***SAME RESULTS DIFFERENT CODE*** ----------------
print(conversion(value=100, rate=7.5)) # takes the new rate - this is best practise
print(conversion(100, 7)) # takes the new rate also it could be done this way



def net_revenue(gross, cost):
    return gross - cost

print(net_revenue(100, 62))          # 38

# A function with no `return` hands back None — a common early mix-up between
# "print shows it" and "return hands it back to be used".
def shows_but_does_not_return(x):
    print(f"(inside) x = {x}")

result = shows_but_does_not_return(42)
print("result:", result)             # None — nothing was returned

# --- 2. Parameters: positional, default, keyword -----------------------------
def to_dkk(amount, rate=7.44):        # `rate` has a default
    return amount * rate

print(to_dkk(10))                     # positional only -> uses default rate
print(to_dkk(10, 7.50))               # positional override
print(to_dkk(10, rate=7.50))          # keyword override -- self-documenting at the call site
print(to_dkk(amount=10, rate=7.50))   # both by keyword -- order no longer matters

# --- 3. Docstrings ------------------------------------------------------------
print(classify.__doc__)
help(classify)             # what Positron's help pane / `?classify` would show

# --- 4. Methods: functions that belong to an object, and chaining ------------
region = "  East Region  "
print(region.strip())
print(region.strip().upper())          # chain: strip, then upper, on the result

sales = [42, 30, 51]
sales.append(38)                       # mutates the list in place
print(sales)

# --- 5. f-strings for readable output -----------------------------------------
region, revenue = "North", 42.34
print(f"{region}: {revenue} mDKK")
print(f"{region}: {revenue:.1f} mDKK")          # :.1f -> one decimal place
print(f"total (x2): {revenue * 2:.0f}")         # any expression works inside { }

# --- 6. Scope: a function's variables are local -------------------------------
def net_margin(gross, cost):
    margin = gross - cost      # created and destroyed inside this call
    return margin

print(net_margin(100, 62))     # 38

try:
    print(margin)
except NameError as e:
    print("NameError:", e)

# Reading a global works but is fragile: the function's answer can change
# depending on *when* you call it, even though nothing crashed.
rate = 7.44

def to_dkk_bad(amount):
    return amount * rate        # reads the global -- no hint at the call site

print(to_dkk_bad(10))           # 74.4
rate = 8.00                      # something elsewhere in the script changes it...
print(to_dkk_bad(10))           # ...and the answer silently changes too -- same call, new result

# Fix: pass what the function needs as a parameter. No hidden dependency.
def to_dkk_good(amount, rate):
    return amount * rate

print(to_dkk_good(10, 7.44))    # always 74.4, no matter what `rate` is doing elsewhere

# A function CAN assign to a global, but only if it says so with the `global`
# keyword -- otherwise an assignment inside a function always creates a new
# LOCAL, even if a same-named global exists (a classic gotcha).
counter = 0

def increment_local():
    counter = counter + 1 if False else 999   # would-be local; never runs the ambiguous branch
    return counter

def increment_global():
    global counter
    counter += 1
    return counter

print(increment_global(), increment_global(), counter)   # 1 2 2 -- the global really changed

# A nested function can read (but not assign to) its enclosing function's
# variables too -- this is why Dash callbacks defined inside a
# layout-building function can still "see" that function's variables.
def make_converter(rate):
    def convert(amount):
        return amount * rate    # reads `rate` from the ENCLOSING function, not global scope
    return convert

to_eur = make_converter(0.134)
print(to_eur(100))              # 13.4 -- `rate` travelled with the inner function

# --- 7. Modules: a function in its own file -----------------------------------
# `greeting.py`, same folder, defines one function: greet(name).
import greeting
print(greeting.greet("Aarhus"))         # module_name.func_name(...)

from greeting import greet
print(greet("Aarhus"))                   # name imported directly -- no prefix needed

# --- 8. Reading tracebacks: the common first errors ---------------------------
# Each block below triggers ONE error on purpose. We catch it so the script
# keeps running, and print exactly what you'd read at the bottom of a real
# traceback: the error TYPE and the MESSAGE.

def show_error(label, fn):
    try:
        fn()
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {e}")

revenue_by_region = {"North": 42, "South": 30, "East": 51}
show_error("KeyError demo", lambda: revenue_by_region["Est"])          # misspelt key

data = [10, 20, 30]
show_error("IndexError demo", lambda: data[3])                          # off-by-one -- last valid index is 2 (or use -1)

count = 5
show_error("TypeError demo", lambda: "items: " + count)                 # str + int

show_error("NameError demo", lambda: totl)                              # undefined / misspelt name

# The fixes, run cleanly:
print(revenue_by_region["East"])         # 51
print(data[-1])                          # 30 -- last item, 0-based indexing
print(f"items: {count}")                 # 'items: 5' -- f-string instead of str + int
total = sum([42, 30, 51])
print(total)                             # 123 -- correctly spelt name

# `=` assigns, `==` compares -- using one where you meant the other is a classic
# logic bug that often does NOT raise an error, so it's easy to miss.
x = 5
print(x == 5)            # comparison -> True
x = 6                     # assignment -> x is now 6
print(x)

# --- 9. Putting it together: functions + loops ---------------------------------
# (Comprehensions are not taught in this session -- plain loop only, see w36-2.)
values = [12, 35, 51, 60, 28]
labels = []
for v in values:
    labels.append(classify(v))

print(labels)

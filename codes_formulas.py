# w36-2 Demo — Python Concepts & Types
#
# Instructor/reference demo, not a lab. A plain script — run it top-to-bottom
# (`uv run concepts_demo.py`), or step through it in the Console section by section,
# to show *why* things behave the way they do, alongside the slides. No TODOs, no libraries.

# --- 1. Dynamic typing -------------------------------------------------------
# A name just points at a value. type() tells you what's currently behind a name —
# and that can change over the life of a program (even if it usually shouldn't).
x = 42
print(x, type(x))

x = "forty-two"          # same name, different type — legal, just re-pointed
print(x, type(x))

# type() vs isinstance() — isinstance() is usually what you want in real code,
# because it also matches subclasses (bool is technically a subclass of int).
print(type(True) is bool)
print(isinstance(True, int))     # True — bool IS-A int under the hood

# --- 2. The scalar types -----------------------------------------------------
count   = 42            # int
price   = 19.95         # float
name    = "North"       # str
is_open = True          # bool

for v in (count, price, name, is_open):
    print(f"{v!r:>10}  ->  {type(v).__name__}")

# / always returns a float, even for whole-number results.
# // floor-divides, % gives the remainder, ** is power.
print(10 / 2, 10 // 3, 10 % 3, 2 ** 8)

# --- 3. Truthiness -----------------------------------------------------------
# Every value has a "truthy" or "falsy" reading, not just bool. This is what an
# `if` actually tests when the condition isn't already a plain comparison.
for value in [0, 1, -1, "", "text", [], [0], {}, None]:
    print(f"{value!r:>8}  ->  {'truthy' if value else 'falsy'}")

# In practice: this is why "if my_list:" is idiomatic for "if the list has items",
# instead of the more verbose "if len(my_list) > 0:".
orders = []
if orders:
    print("has orders")
else:
    print("no orders yet")

# --- 3b. Naming & reserved keywords ------------------------------------------
# Convention: snake_case. Rules: letters/digits/underscores only, can't start with
# a digit, and case matters — Revenue and revenue are different names.
revenue = 51.4
Revenue = 999
print(revenue, Revenue)

import keyword
print(keyword.kwlist[:10], "...")    # these names are off-limits, e.g. `if`, `for`, `class`

# --- 4. Mutable vs. immutable -------------------------------------------------
# str/tuple/numbers never change in place — an operation that looks like a mutation
# is really building a new object. list/dict do change in place.
text = "hello"
shouted = text.upper()
print(text, "vs", shouted)          # original untouched

numbers = [1, 2, 3]
numbers.append(4)
print(numbers)                       # original touched

# The classic trap: assignment doesn't copy a mutable object, it just adds a
# second name pointing at the same one.
sales = [42, 30, 51]
backup = sales
backup.append(0)
print(sales)                         # changed too — same object, two names

sales_copy = sales.copy()            # an explicit, independent copy
sales_copy.append(999)
print(sales, sales_copy)             # now they diverge

# A name is a reference to an address in memory, not the value itself. id()
# reveals that address — same address for aliases, a new one after .copy().
print(id(sales) == id(backup))       # True — same object
print(id(sales) == id(sales_copy))   # False — a distinct object

# --- 5. Functions vs. methods ------------------------------------------------
name = "Python"
print(len(name))            # function: len(object)
print(name.upper())         # method: object.method()
print(name.replace("P", "J"))
print("  hello world  ".strip().title())   # methods chain

# dir() lists what an object can do — handy when you forget a method name.
public_methods = [m for m in dir(name) if not m.startswith("_")]
print(public_methods[:10], "...")

# --- 6. Containers side by side ----------------------------------------------
a_list  = [42, 30, 51]        # ordered, mutable, index by position
a_tuple = (55.4, 10.4)        # ordered, immutable, index by position
a_dict  = {"North": 42, "South": 30}   # unordered-by-label, mutable, index by key

print(a_list[0], a_tuple[0], a_dict["North"])

a_list[0] = 0                 # fine
a_dict["North"] = 0           # fine
try:
    a_tuple[0] = 0             # raises — tuples reject item assignment entirely
except TypeError as e:
    print("TypeError:", e)

# --- 7. List comprehensions (read-only knowledge for this course) -----------
# You won't be asked to write these, but you'll see them — e.g. Dash dropdown options.
regions = ["north", "south", "east"]

# the loop form:
upper = []
for r in regions:
    upper.append(r.upper())

# the comprehension form — same result:
upper_comp = [r.upper() for r in regions]

print(upper, upper_comp, upper == upper_comp)

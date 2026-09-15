# greeting.py — a tiny module
#
# Any file with a function in it can be imported by another file in the same
# folder, using its filename (without `.py`) as the module name.

def greet(name):
    """Return a friendly greeting for `name`."""
    return f"Hello, {name}!"

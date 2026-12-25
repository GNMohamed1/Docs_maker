"""
Session 1 Practice Sheet — Python Fundamentals.

How to edit this file:
  - Every `sheet.<method>(...)` call appends one or more cells in order.
  - Inside `prompt`, `body`, `hint`, and `solution` (for theory cards), you can
    use **bold**, `inline code`, and normal line breaks.
  - Raw strings (r\"\"\"...\"\"\") are used whenever a string mentions escape
    characters like \\n, \\t, or \\\\ so Python doesn't interpret them early.
  - Exercises with `input()` omit `tests` so "Run All" won't hang waiting for
    keyboard input.

Compile with:
    uv run python -m builder.build session_01
"""

from __future__ import annotations

from builder import SessionBuilder


def build() -> SessionBuilder:
    # =========================================================================
    # SESSION METADATA (populates the top hero banner & notebook metadata)
    # =========================================================================
    sheet = SessionBuilder(
        session_number=1,
        title="Python Foundations",
        subtitle="Syntax • Data Types • Variables • Strings • Input & Output",
        # Optional: once `dist/session_01_starter.ipynb` is on a public GitHub repo,
        # paste its Colab URL here to enable the "Open in Colab" badge:
        # colab_url="https://colab.research.google.com/github/USER/REPO/blob/main/dist/session_01_starter.ipynb",
        colab_url=None,
    )

    # =========================================================================
    # WELCOME & GROUND RULES
    # =========================================================================
    sheet.callout(
        title="Welcome & Ground Rules",
        body=(
            "• **Type the code yourself** — avoid copy-pasting so you build muscle memory.\n"
            "• **Errors are normal** — read the error message first, then ask about it.\n"
            "• **No silly questions** — ask us anything, anytime.\n"
            "• **How to use this sheet:** Answer the **Theory** cards first (double-click the "
            "answer box below each card), then complete the **Code** cells and run the test "
            "cells underneath them to check your work."
        ),
        kind="info",
    )

    # Quick environment check (runs cleanly in both local Jupyter and Google Colab)
    sheet.code(
        starter=(
            "# Run this cell (Shift + Enter) to verify your Python version\n"
            "import sys\n"
            'print("Python version:", sys.version.split()[0])'
        ),
    )

    # =========================================================================
    # PART 1: SYNTAX & COMMENTS
    # =========================================================================
    sheet.section(
        number=1,
        title="Syntax & Comments",
        subtitle="Writing readable notes and knowing when to use scripts vs. the interpreter.",
    )

    sheet.theory(
        number="1.1",
        title="Single-Line vs. Multi-Line Notes",
        prompt=(
            "Explain in one or two sentences the difference between `#` and triple-quoted "
            'strings (`"""..."""`) when adding notes to your code.\n'
            "Does Python execute either of them as commands?"
        ),
        solution=(
            "`#` starts a **single-line comment** (Python ignores everything after it on that line). "
            'Triple-quoted strings (`"""..."""`) span **multiple lines** and are used for longer notes '
            "or docstrings. Neither runs as a command (note: Python truly ignores `#`, while an unassigned "
            "triple-quoted string is read as a string literal and discarded)."
        ),
    )

    sheet.theory(
        number="1.2",
        title="Interpreter vs. Script",
        prompt=(
            "When would you type code directly into the **Python interpreter** (interactive mode) "
            "instead of saving it in a `.py` **script** file?"
        ),
        solution=(
            "Use the **interpreter** for quick one-line experiments, calculations, or testing a function. "
            "Use a **`.py` script** when you want to save, reuse, edit, or share a full program."
        ),
    )

    sheet.exercise(
        number="1.3",
        title="Hello & Comments",
        difficulty="Warm-up",
        prompt=(
            "Write a short script that:\n"
            "1. Starts with a **single-line comment** describing what the cell does.\n"
            "2. Prints your **name**.\n"
            "3. Prints your **major** with an **inline comment** on the same line."
        ),
        starter=(
            "# TODO: Add a single-line comment describing this script\n"
            "\n"
            "# TODO: Print your name\n"
            "\n"
            "# TODO: Print your major with an inline comment\n"
        ),
        solution=(
            "# Display my name and engineering major\n"
            'print("Mohamed Ahmed")\n'
            'print("Biomedical Engineering")  # Prints my current major'
        ),
        hint='Remember: an inline comment goes after your code on the same line, e.g. `print("Hi")  # greeting`.',
    )

    # =========================================================================
    # PART 2: DATA TYPES, CONVERSION & OPERATORS
    # =========================================================================
    sheet.section(
        number=2,
        title="Data Types, Conversion & Operators",
        subtitle="Working with int, float, str, bool, type casting, and arithmetic operators.",
    )

    sheet.theory(
        number="2.1",
        title="Predict the Output",
        prompt=(
            "Without running Python, write down what each `print()` statement below will output.\n"
            "Pay close attention to quotes, `/` vs. `//`, and `bool()`."
        ),
        code=(
            'print(type("25"))\n'
            "print(5 / 2)\n"
            "print(5 // 3)\n"
            "print(5 % 2)\n"
            'print(bool(0), bool("False"))'
        ),
        solution=(
            "• `type(\"25\")` → `<class 'str'>` (quotes make it a string, not an integer)\n"
            "• `5 / 2` → `2.5` (regular division always returns a `float`)\n"
            "• `5 // 3` → `1` (floor division rounds **down** to the nearest integer)\n"
            "• `5 % 2` → `1` (remainder of 5 divided by 2)\n"
            '• `bool(0), bool("False")` → `False True` (`0` is falsy, while any **non-empty** string is truthy!)'
        ),
    )

    sheet.theory(
        number="2.2",
        title="Spot the Bug",
        prompt='Why does `int("3.14")` raise a `ValueError`, while `int(3.14)` works and returns `3`?',
        solution=(
            '`int()` can only parse a **whole-number** string (like `"3"`). Because `"3.14"` '
            "contains a decimal point, Python rejects it. To convert it, cast to `float` first: "
            '`int(float("3.14"))` → `3`.'
        ),
    )

    sheet.exercise(
        number="2.3",
        title="Convert & Compute",
        difficulty="Warm-up",
        prompt=(
            "You are given `raw_price` and `quantity` as **strings**.\n"
            "1. Convert `raw_price` to a `float` and `quantity` to an `int`.\n"
            "2. Store their product in `total`.\n"
            "3. Store the **remainder** of `17` divided by `5` in `remainder`."
        ),
        starter=(
            'raw_price = "49.99"\n'
            'quantity = "3"\n'
            "\n"
            "# TODO: Convert raw_price and quantity, then compute total\n"
            "total = ...\n"
            "\n"
            "# TODO: Compute the remainder of 17 divided by 5\n"
            "remainder = ...\n"
        ),
        solution=(
            'raw_price = "49.99"\n'
            'quantity = "3"\n'
            "\n"
            "total = float(raw_price) * int(quantity)\n"
            "remainder = 17 % 5\n"
        ),
        tests=(
            "# Run this cell to test your solution\n"
            "assert isinstance(total, float), 'total should be a float'\n"
            "assert round(total, 2) == 149.97, f'Expected 149.97, got {total}'\n"
            "assert remainder == 2, f'Expected 2, got {remainder}'\n"
            'print("All tests passed! ✅")'
        ),
        hint="Use `float(raw_price)`, `int(quantity)`, and the modulus operator `%`.",
    )

    sheet.exercise(
        number="2.4",
        title="Area of a Circle",
        difficulty="Practice",
        prompt=(
            "Given `radius = 7` and `pi = 3.14`, calculate the area of the circle using the "
            "exponentiation operator (`**`) and store the result in `area`.\n"
            "Formula: **area = pi × radius²**"
        ),
        starter=(
            "radius = 7\n"
            "pi = 3.14\n"
            "\n"
            "# TODO: Calculate the area using **\n"
            "area = ...\n"
            'print("Area:", area)\n'
        ),
        solution=(
            "radius = 7\n"
            "pi = 3.14\n"
            "\n"
            "area = pi * (radius ** 2)\n"
            'print("Area:", area)\n'
        ),
        tests=(
            "# Run this cell to test your solution\n"
            "assert round(area, 2) == 153.86, f'Expected 153.86, got {area}'\n"
            'print("All tests passed! ✅")'
        ),
        hint="In Python, squaring a number is written as `radius ** 2` (not `radius ^ 2`).",
    )

    # =========================================================================
    # PART 3: VARIABLES & NAMING RULES
    # =========================================================================
    sheet.section(
        number=3,
        title="Variables & Naming Rules",
        subtitle="How Python binds names to values and how to write clean snake_case identifiers.",
    )

    sheet.theory(
        number="3.1",
        title="Name Tag vs. Box",
        prompt=(
            "In Python, a variable is a **name tag** pointing to a value.\n"
            "After running the three lines below, what is the value of `b`? Why?"
        ),
        code=(
            "a = 10\n"
            "b = a\n"
            "a = 20"
        ),
        solution=(
            "`b` is still **`10`**. When `b = a` ran, `b` was tagged onto the value `10`. "
            "Reassigning `a = 20` moves `a`'s tag to `20` without changing what `b` points to."
        ),
    )

    sheet.theory(
        number="3.2",
        title="Legal & Clean Variable Names",
        prompt=(
            "Classify each identifier below as **Illegal**, **Legal (bad style)**, or **Good (`snake_case`)**:\n"
            "`2nd_place`, `my-var`, `class`, `def`, `total_1`, `FullName`, `a_e`, `user_email`, `default_setting`"
        ),
        solution=(
            "• **Illegal:** `2nd_place` (starts with a digit), `my-var` (hyphens aren't allowed), "
            "`class` and `def` (Python keywords).\n"
            "• **Legal (bad style):** `FullName` (PascalCase instead of `snake_case`), "
            "`a_e` (not descriptive).\n"
            "• **Good (`snake_case`):** `total_1`, `user_email`, `default_setting`.\n"
            "*(Bonus note: `default` is a keyword in C/C++/Java, **not** in Python—so `default_setting` is completely valid.)*"
        ),
    )

    sheet.exercise(
        number="3.3",
        title="Discounted Checkout Total",
        difficulty="Practice",
        prompt=(
            "Create three variables using `snake_case`:\n"
            "• `unit_price = 120.0`\n"
            "• `quantity = 4`\n"
            "• `discount = 0.10` (10% off)\n"
            "Compute `final_total` after applying the discount and print it."
        ),
        starter=(
            "# TODO: Define unit_price, quantity, and discount\n"
            "unit_price = ...\n"
            "quantity = ...\n"
            "discount = ...\n"
            "\n"
            "# TODO: Compute final_total after the 10% discount\n"
            "final_total = ...\n"
            'print("Final total:", final_total)\n'
        ),
        solution=(
            "unit_price = 120.0\n"
            "quantity = 4\n"
            "discount = 0.10\n"
            "\n"
            "subtotal = unit_price * quantity\n"
            "final_total = subtotal - (subtotal * discount)  # or subtotal * (1 - discount)\n"
            'print("Final total:", final_total)\n'
        ),
        tests=(
            "# Run this cell to test your solution\n"
            "assert round(final_total, 2) == 432.0, f'Expected 432.0, got {final_total}'\n"
            'print("All tests passed! ✅")'
        ),
        hint="First find `subtotal = unit_price * quantity`, then subtract `subtotal * discount`.",
    )

    # =========================================================================
    # PART 4: STRINGS & STRING METHODS
    # =========================================================================
    sheet.section(
        number=4,
        title="Strings & String Methods",
        subtitle="Indexing, slicing, immutability, and everyday text transformations.",
    )

    sheet.theory(
        number="4.1",
        title="Predict the Output",
        prompt="What will each line below print?",
        code=(
            'word = "Python"\n'
            "print(word[0:3])\n"
            "print(word[-1])\n"
            'print("IEEE Workshop".split())'
        ),
        solution=(
            "• `word[0:3]` → `Pyt` (starts at index 0, stops **before** index 3)\n"
            "• `word[-1]` → `n` (last character)\n"
            '• `"IEEE Workshop".split()` → `[\'IEEE\', \'Workshop\']` (splits on whitespace into a list)'
        ),
    )

    sheet.theory(
        number="4.2",
        title="String Immutability",
        prompt=(
            'What happens if you run `s = "ieee"` followed by `s[0] = "I"`?\n'
            'How do you correctly produce `"Ieee"` instead?'
        ),
        solution=(
            "It raises a **`TypeError`** (`'str' object does not support item assignment`) because "
            "strings are **immutable**—they cannot be changed in place.\n"
            'Fix it by creating a new string: `s = s.capitalize()` or `s = "I" + s[1:]`.'
        ),
    )

    sheet.exercise(
        number="4.3",
        title="Clean & Format a Name",
        difficulty="Practice",
        prompt=(
            'Given `raw_name = "  ahmed ali  "`:\n'
            '1. Remove the extra spaces and convert it to title case (`"Ahmed Ali"`). Store it in `clean_name`.\n'
            "2. Store the character length of `clean_name` in `name_length`.\n"
            '3. Build the initials formatted as `"A.A."` and store them in `initials`.'
        ),
        starter=(
            'raw_name = "  ahmed ali  "\n'
            "\n"
            "# TODO: Strip whitespace and convert to title case\n"
            "clean_name = ...\n"
            "\n"
            "# TODO: Get the length of clean_name\n"
            "name_length = ...\n"
            "\n"
            '# TODO: Extract initials in the format "A.A."\n'
            "initials = ...\n"
            "\n"
            "print(clean_name, name_length, initials)\n"
        ),
        solution=(
            'raw_name = "  ahmed ali  "\n'
            "\n"
            "clean_name = raw_name.strip().title()\n"
            "name_length = len(clean_name)\n"
            "\n"
            "parts = clean_name.split()\n"
            'initials = f"{parts[0][0]}.{parts[1][0]}."\n'
            "\n"
            "print(clean_name, name_length, initials)\n"
        ),
        tests=(
            "# Run this cell to test your solution\n"
            'assert clean_name == "Ahmed Ali", f"Expected \'Ahmed Ali\', got {clean_name!r}"\n'
            "assert name_length == 9, f'Expected 9, got {name_length}'\n"
            'assert initials == "A.A.", f"Expected \'A.A.\', got {initials!r}"\n'
            'print("All tests passed! ✅")'
        ),
        hint="Chain `.strip().title()`. For initials, call `clean_name.split()` and grab index `[0]` of each word.",
    )

    sheet.exercise(
        number="4.4",
        title="Email Splitter",
        difficulty="Challenge",
        prompt=(
            'Given `email = "student.name@ieee.org"`, extract the part before `@` into `username` '
            "and the part after `@` into `domain` using `.split()` or `.find()` + slicing."
        ),
        starter=(
            'email = "student.name@ieee.org"\n'
            "\n"
            "# TODO: Extract username and domain\n"
            "username = ...\n"
            "domain = ...\n"
            "\n"
            'print("Username:", username, "| Domain:", domain)\n'
        ),
        solution=(
            'email = "student.name@ieee.org"\n'
            "\n"
            'username, domain = email.split("@")\n'
            "\n"
            'print("Username:", username, "| Domain:", domain)\n'
        ),
        tests=(
            "# Run this cell to test your solution\n"
            'assert username == "student.name", f"Expected \'student.name\', got {username!r}"\n'
            'assert domain == "ieee.org", f"Expected \'ieee.org\', got {domain!r}"\n'
            'print("All tests passed! ✅")'
        ),
        hint='Try `email.split("@")`, which returns a two-item list: `["student.name", "ieee.org"]`.',
    )

    # =========================================================================
    # PART 5: INPUT, OUTPUT & FORMATTING
    # =========================================================================
    sheet.section(
        number=5,
        title="Input, Output & Formatting",
        subtitle="Reading user input, escape characters, and f-strings.",
    )

    sheet.theory(
        number="5.1",
        title="Spot the Bug",
        prompt="A student writes the code below and types `19`. What error happens, and how do you fix it?",
        code=(
            'age = input("Enter your age: ")\n'
            "print(age + 5)"
        ),
        solution=(
            '`input()` **always returns a `str`**, so `age` is `"19"`. Adding an `int` to a `str` '
            "raises a **`TypeError`**.\n"
            'Fix: `age = int(input("Enter your age: "))`.'
        ),
    )

    sheet.theory(
        number="5.2",
        title="Escape Characters Match",
        prompt=r"""Match each escape sequence to what it prints:
• `\n`
• `\t`
• `\\`
• `\"`""",
        solution=r"""• `\n` → Inserts a **new line**
• `\t` → Inserts a **tab** (horizontal spacing)
• `\\` → Inserts a literal **backslash** (`\`)
• `\"` → Inserts a literal **double quote** (`"`) inside a double-quoted string""",
    )

    # --- In-Session Mini-Project (15 min) ------------------------------------
    sheet.callout(
        title="Mini-Project (15 min): Interactive Profile Card",
        body=(
            "Build a small script that asks the user for their **name**, **university**, and "
            "**favorite programming goal**, then prints a neat bordered profile card.\n"
            "• **Interactive:** Use `input()` for all three fields.\n"
            "• **String methods:** Apply at least **three** string methods (e.g., `.strip()`, `.title()`, `.upper()`).\n"
            r"• **Formatting:** Use **f-strings** plus `\n` and `\t` to frame the card."
        ),
        kind="project",
    )

    sheet.exercise(
        number="5.3",
        title="Build Your Profile Card",
        difficulty="Challenge",
        prompt="Write your Interactive Profile Card below. Run it and type your own details to test!",
        starter=r'''# TODO: Ask the user for name, university, and goal
name = ...
university = ...
goal = ...

# TODO: Clean/format them using at least 3 string methods


# TODO: Print a bordered card using f-strings, \n, and \t
''',
        solution=r'''name = input("Full name: ").strip().title()
university = input("University: ").strip().upper()
goal = input("Programming goal: ").strip().capitalize()

border = "=" * 44
card = (
    f"\n{border}\n"
    f"\tIEEE PYTHON WORKSHOP ID\n"
    f"{border}\n"
    f"Name:\t\t{name}\n"
    f"University:\t{university}\n"
    f"Goal:\t\t{goal}\n"
    f"{border}\n"
)
print(card)
''',
        hint=r'You can repeat a character to make a border: `border = "=" * 44`.',
    )

    # =========================================================================
    # TAKE-HOME ASSIGNMENT
    # =========================================================================
    sheet.section(
        number=6,
        title="Take-Home Assignment",
        subtitle="Practice combining variables, strings, type conversion, and f-strings on your own.",
    )

    sheet.exercise(
        number="6.1",
        title="Full-Name Analyzer",
        difficulty="Practice",
        prompt=(
            "Ask the user for their **full name** (e.g., `  sara mahmoud  `), then print:\n"
            "1. Their **initials** (e.g., `S.M.`).\n"
            "2. Their name in **UPPERCASE**.\n"
            "3. The **number of characters** (excluding spaces)."
        ),
        starter=(
            '# TODO: Ask for the user\'s full name\n'
            "\n"
            "# TODO: Compute initials, uppercase name, and character count (no spaces)\n"
            "\n"
            "# TODO: Print the results using f-strings\n"
        ),
        solution=(
            'full_name = input("Enter your full name: ").strip()\n'
            "parts = full_name.split()\n"
            'initials = ".".join(p[0].upper() for p in parts) + "."\n'
            "upper_name = full_name.upper()\n"
            'char_count = len(full_name.replace(" ", ""))\n'
            "\n"
            'print(f"Initials: {initials}")\n'
            'print(f"Uppercase: {upper_name}")\n'
            'print(f"Characters (no spaces): {char_count}")\n'
        ),
        hint='To count characters without spaces, use `len(full_name.replace(" ", ""))`.',
    )

    sheet.exercise(
        number="6.2",
        title="Tip Calculator",
        difficulty="Practice",
        prompt=(
            "Ask the user for a **bill amount** and a **tip percentage** (e.g., `15` for 15%).\n"
            "Calculate and print the **tip amount** and **total bill**, both formatted to "
            "**2 decimal places** using f-strings (e.g., `150.50`)."
        ),
        starter=(
            "# TODO: Ask for bill and tip percentage (convert both to float!)\n"
            "\n"
            "# TODO: Compute tip_amount and total\n"
            "\n"
            "# TODO: Print both formatted to 2 decimal places\n"
        ),
        solution=(
            'bill = float(input("Bill amount: "))\n'
            'tip_pct = float(input("Tip percentage (e.g. 15): "))\n'
            "\n"
            "tip_amount = bill * (tip_pct / 100)\n"
            "total = bill + tip_amount\n"
            "\n"
            'print(f"Tip:   {tip_amount:.2f}")\n'
            'print(f"Total: {total:.2f}")\n'
        ),
        hint="Format a float to 2 decimal places inside an f-string with `f\"{total:.2f}\"`.",
    )

    sheet.exercise(
        number="6.3",
        title="Bonus: Bill Splitter",
        difficulty="Challenge",
        prompt=(
            "Extend the Tip Calculator: also ask for the **number of people** splitting the bill, "
            "and print **each person's share** formatted to 2 decimal places."
        ),
        starter=(
            "# TODO: Ask for bill, tip percentage, and number of people\n"
            "\n"
            "# TODO: Compute total and per_person share\n"
            "\n"
            "# TODO: Print per_person formatted to 2 decimal places\n"
        ),
        solution=(
            'bill = float(input("Bill amount: "))\n'
            'tip_pct = float(input("Tip percentage (e.g. 15): "))\n'
            'people = int(input("How many people? "))\n'
            "\n"
            "total = bill * (1 + tip_pct / 100)\n"
            "per_person = total / people\n"
            "\n"
            'print(f"Total: {total:.2f} | Each person pays: {per_person:.2f}")\n'
        ),
        hint="Divide `total` by `int(people)`.",
    )

    # =========================================================================
    # FOOTER
    # =========================================================================
    sheet.footer(
        "IEEE El-Shorouk Academy Student Branch • Python Workshop • "
        "Presented by Eng. Mohamed Ahmed, Eng. Mazen Reda, Eng. Ahmed Aldrehmy & Eng. Shahd Omar"
    )

    return sheet

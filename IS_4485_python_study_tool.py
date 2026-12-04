#!/usr/bin/env python3
"""
IS 4485 - Python Study Tool  (Midterm + Final)
==============================================
A single self-contained file. No installs needed (Python 3.8+).

    python IS_4485_python_study_tool.py          opens the window (GUI)
    python IS_4485_python_study_tool.py --cli    terminal version instead

What it does
  * You pick MIDTERM or FINAL when it starts. The two are kept completely apart: each
    has its own practice exams, bonus questions, Super Test, Dev Mode browser and list
    of missed questions. Nothing from one ever shows up in the other.
        Midterm:  Practice Exam 1 (27 q), Practice Exam 2 (35 q), 25 bonus questions
        Final:    Final Practice 1 (26 q), Final Practice 2 (35 q), 25 bonus questions
  * REVIEW MISSED: every question you miss or skip is remembered between sessions, so
    you can come back to it later. It leaves the list once you answer it correctly.
  * DEV MODE on any question (press F2 in the GUI): steps through the code line by
    line, showing how each expression was worked out, how every if/while condition
    evaluated, what changed in the variables, function calls/returns, and the output.
    For the Final's topics it also shows objects by their attributes, points out when
    an attribute is really a class variable, and explains the calls Python makes on
    its own (__init__, __str__, __eq__, properties, super()).
  * TRY IT YOURSELF (inside Dev Mode): a Python console that uses the exact variables
    of the step you are looking at. Type  type(x)  or  x + 1  or  total = 99  and see
    what Python does, with the expression broken down piece by piece. You can test
    with the values from BEFORE or AFTER the current line, and your experiments never
    change the real program.
  * EDIT & RE-RUN (inside Dev Mode): change the question's code ("what if I swap this
    operator?"), then step through your own version in a second window to compare.
  * Colored code (like the practice exam) and a light / dark mode button
  * Playground: paste your own Python and step through it

Safety notes
  * Everything runs locally. The tool makes no network connections. The only file it
    writes is its own progress file (IS_4485_study_progress.json, next to this
    program): the names of the questions you missed. Delete it any time to start fresh.
  * Code it runs (the built-in questions, anything you type into the Try-it console,
    or code you paste into the Playground) is limited: a few-second / 2000-step cap,
    imports restricted to a short list of harmless modules (random, math, string,
    datetime, collections, re, json, hashlib...), and open() only works on a pretend,
    in-memory folder - no real file is ever read or written. This is a safety net,
    not a security sandbox, so only run code you trust.
"""


import ast
import builtins
import codeop
import contextlib
import copy
import io
import json
import keyword
import os
import random
import reprlib
import sys
import textwrap
import time
import tokenize
import types

try:  # keep Windows terminals from crashing on symbols / emoji
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ===========================================================================
# Question bank
# ===========================================================================
def code(s):
    return textwrap.dedent(s).strip("\n")


def Q(source, num, prompt, choices, answer, why, src=None, inputs=None, demo=False):
    """
    source  : midterm: "Exam 1", "Exam 2", "Bonus"   final: "Final 1", "Final 2", "Final Bonus"
    src     : the code for the question (None = concept question)
    inputs  : values the "user types" for input() calls
    demo    : True if the code is a demo I added (not on the quiz) - it is
              hidden while you answer and shown afterwards / in dev mode
    answer  : correct choice text (or list of texts if several are accepted)
    """
    return {"source": source, "num": num, "prompt": prompt, "choices": choices,
            "answer": answer if isinstance(answer, list) else [answer],
            "why": why, "code": src, "inputs": inputs or [], "demo": demo}


# ---------------------------------------------------------------------------
# PRACTICE EXAM 1
# ---------------------------------------------------------------------------
QUIZ1 = [
    Q("Exam 1", 1, "What will the following code print?",
      ["Name: {name}", "Error", '"Name: Bob"', "Name: name", "Name: Bob", "print(name)"],
      "Name: Bob",
      "The f in front of the string turns {name} into the variable's value. "
      "Quotes are never printed - they only mark where the string starts/ends.",
      code(r'''
        name = "Bob"
        print(f"Name: {name}")
      ''')),

    Q("Exam 1", 2, "Which line correctly uses a single-line comment?",
      ["// # comment", "-- This is a comment", "/* This is a comment */",
       '""" This is a comment """', "# This is a comment", "// Comment"],
      "# This is a comment",
      "Python comments start with #. // and /* */ are JavaScript/C, -- is SQL. "
      "Triple quotes create a string (a docstring), not a real comment.",
      code(r'''
        # This is a comment - Python skips this whole line
        x = 5  # a comment can also go at the end of a line
        print(x)
      '''), demo=True),

    Q("Exam 1", 3, "What is the output of this code?",
      ["Value = 100", "Value = value", '"Value = 100"', "100", "value", "Value = {value}"],
      "Value = 100",
      "The f-string swaps {value} for 100. Everything else in the string prints as-is.",
      code(r'''
        value = 100
        print(f"Value = {value}")
      ''')),

    Q("Exam 1", 4, "What does the following code do?",
      ["Raises an error", "Creates a comment block", "Does nothing", "Calls a function",
       "Executes the print command", "Prints Hello"],
      "Does nothing",
      "The line starts with #, so the whole thing is a comment. Python never runs it "
      "(in dev mode you'll see there are zero steps).",
      code(r'''
        # print("Hello")
      ''')),

    Q("Exam 1", 5, "Which line uses an f-string to combine a string and number?",
      ['print("Score: 90")', "print(f'Score:' {90})", "print(Score: 90)",
       'print("Score: " + 90)', 'print(f"Score: {90}")', "print('Score: {90}')"],
      'print(f"Score: {90}")',
      "You need BOTH the f prefix and the {} INSIDE the quotes. "
      '"Score: " + 90 crashes: you can\'t + a str and an int (the demo shows the error).',
      code(r'''
        print(f"Score: {90}")
        print("Score: " + 90)
      '''), demo=True),

    Q("Exam 1", 6, "What is the output of this code?",
      ["Cost: $\n25", "Error", "Cost: /n$25", "Cost: $25", "Cost:\n$25", "Cost:\\n$25"],
      "Cost:\n$25",
      r"\n inside a string is the NEWLINE character, so 'Cost:' and '$25' land on "
      "separate lines. (/n is just two normal characters.)",
      code(r'''
        print("Cost:\n$25")
      ''')),

    Q("Exam 1", 7, "What will this code output if the user enters 7.5?",
      ["0", "number", "Error", "7.5", "float", "7"],
      "7.5",
      "input() ALWAYS returns a string. Here it's never converted, so printing it "
      "just shows 7.5. (Dev mode shows number = '7.5' with type str.)",
      code(r'''
        number = input("Enter a number: ")
        print(number)
      '''), inputs=["7.5"]),

    Q("Exam 1", 8, "What is the output of this code?",
      ["11", "8", "10", "13", "16", "Error"],
      "11",
      "Order of operations (PEMDAS): 3 * 2 = 6 happens first, then 5 + 6 = 11.",
      code(r'''
        print(f"{5 + 3 * 2}")
      ''')),

    Q("Exam 1", 9, "Which code correctly displays this output: Amount: $75.00 ?",
      ['print(f"Amount: ${75.0:.2f}")', 'print("Amount: $" + str(75.00))',
       'print("Amount: ${:.2f}".format(75.0))', "All of the above",
       'print(f"Amount: $%.2f" % 75.0)', "None of the above"],
      "All of the above",
      "Canvas grades 'All of the above' correct: :.2f in an f-string, .format() and "
      "% formatting all give $75.00. HEADS UP: run the demo - str(75.00) actually "
      "gives '75.0' because str() drops trailing zeros. So the quiz key is a little "
      "off on that one option; know both facts for the exam.",
      code(r'''
        print(f"Amount: ${75.0:.2f}")
        print("Amount: $" + str(75.00))
        print("Amount: ${:.2f}".format(75.0))
        print(f"Amount: $%.2f" % 75.0)
      '''), demo=True),

    Q("Exam 1", 10, "What does the following code output?",
      ["False", "TypeError", '"3.14"', "KeywordError", "True", "3.14"],
      "False",
      "3.14 is a float, not an int, so isinstance(3.14, int) is False and the "
      "function returns False.",
      code(r'''
        def intChecker(num):
            if isinstance(num, int):
                return True
            else:
                return False

        print(intChecker(3.14))
      ''')),

    Q("Exam 1", 11, "What will the following code print if the user inputs the number 0?",
      ["Zero", "Prints value", "Error due to int conversion", "None", "Non-zero",
       "Always prints Non-zero"],
      "Zero",
      "int('0') converts fine. 0 is 'falsy' (treated as False), so `if value:` "
      "fails and the else runs. Falsy values: 0, 0.0, '', [], {}, None, False.",
      code(r'''
        value = int(input("Enter a number: "))
        if value:
            print("Non-zero")
        else:
            print("Zero")
      '''), inputs=["0"]),

    Q("Exam 1", 12, "Which statement is true about the code below?",
      ["`None` is treated as True", "Skips comparison", "Raises an exception",
       "`None` cannot be compared", 'Prints "Status available"', 'Always prints "No status"'],
      'Always prints "No status"',
      "status is set to None right before the check, so `status is None` is always True.",
      code(r'''
        status = None
        if status is None:
            print("No status")
        else:
            print("Status available")
      ''')),

    Q("Exam 1", 13, "What is the result of this code if the input is `false`?",
      ["Always prints Enabled", "Input ignored", "Case-sensitive error", "Error",
       "Enabled", "Disabled"],
      "Disabled",
      "'false'.lower() is 'false', which is not equal to 'true', so the else branch runs.",
      code(r'''
        flag = input("Enter a flag: ")
        if flag.lower() == "true":
            print("Enabled")
        else:
            print("Disabled")
      '''), inputs=["false"]),

    Q("Exam 1", 14, "What is the effect of the `pass` statement here?",
      ['Prints "Positive number" for all inputs', "Only prints on 0",
       "Does nothing for negative numbers", 'Always prints "Positive number"',
       "Skips the else block", "Always prints an error"],
      "Does nothing for negative numbers",
      "pass is a do-nothing placeholder. Negative -> nothing prints. 0 or positive "
      "-> 'Positive number'. In dev mode, try typing -5, then 0, then 8.",
      code(r'''
        x = int(input("Enter number: "))
        if x < 0:
            pass
        else:
            print("Positive number")
      '''), inputs=["-5"]),

    Q("Exam 1", 15, "What will this code do if the user inputs `-1.5`?",
      ["Non-negative", "0", "None is printed", "Negative", "Error due to float", "Syntax Error"],
      "Negative",
      "float('-1.5') is valid. -1.5 >= 0 is False, so the else prints 'Negative'.",
      code(r'''
        num = float(input("Enter a float: "))
        if num >= 0:
            print("Non-negative")
        else:
            print("Negative")
      '''), inputs=["-1.5"]),

    Q("Exam 1", 16, "What is printed by this code?",
      ["green", "Error", "yellow", "Missing color", "blue", "red"],
      "Missing color",
      "'yellow' is not in the list, so `not in` is True and the print runs.",
      code(r'''
        colors = ["red", "blue", "green"]
        if "yellow" not in colors:
            print("Missing color")
      ''')),

    Q("Exam 1", 17, "What does the following code output?",
      ["a", "a b c", "c", "b", "Nothing", "a b"],
      "a",
      "Prints 'a'. On 'b', break exits the loop BEFORE the print, so 'b' and 'c' never print.",
      code(r'''
        letters = ["a", "b", "c"]
        for l in letters:
            if l == "b":
                break
            print(l)
      ''')),

    Q("Exam 1", 18, "What is the output of this code?",
      ["Valid", "20", "Error", "Sam", "age", "name"],
      "Valid",
      "`in` on a dictionary checks the KEYS. 'name' is a key, and 20 > 18, so both sides are True.",
      code(r'''
        person = {"name": "Sam", "age": 20}
        if "name" in person and person["age"] > 18:
            print("Valid")
      ''')),

    Q("Exam 1", 19, "What will this code output?",
      ["2", "0", "2 4", "1 2 3 4", "1 3", "Error"],
      "2 4",
      "n % 2 is the remainder after dividing by 2. It's 0 for even numbers, so 2 and 4 print.",
      code(r'''
        nums = [1, 2, 3, 4]
        for n in nums:
            if n % 2 == 0:
                print(n)
      ''')),

    Q("Exam 1", 20, "What is the result of this code?",
      ["France", "None", "city", "Paris", "country", "Error"],
      "France",
      "'country' isn't a key yet, so it gets added with the value 'France', then printed.",
      code(r'''
        info = {"city": "Paris"}
        if "country" not in info:
            info["country"] = "France"
        print(info["country"])
      ''')),

    Q("Exam 1", 21, "What is the output? (** is the exponent operator: 2 ** 3 == 8)",
      ["['a1', 'b4', 'c9']", "[1, 4, 9]", "[('a', 1), ('b', 4), ('c', 9)]",
       "[('a', 1), ('b', 2), ('c', 3)]", "[('a', 2), ('b', 4), ('c', 6)]",
       "[('a', 'a'), ('b', 'b'), ('c', 'c')]"],
      "[('a', 1), ('b', 4), ('c', 9)]",
      "Looping over a dict gives you its KEYS. Each loop appends the tuple "
      "(key, value squared).",
      code(r'''
        data = {'a': 1, 'b': 2, 'c': 3}
        result = []
        for key in data:
            result.append((key, data[key] ** 2))
        print(result)
      ''')),

    Q("Exam 1", 22, "What will be the output of this code snippet?",
      ["Student: Bob | Score: 95.68", "Student: Bob | Score: 00095.68",
       "Student: Bob | Score: 095.86", "Student: Bob | Score: 095.68",
       "Student: Bob | Score: 95.678", "Student: Bob | Score: 095.6"],
      "Student: Bob | Score: 095.68",
      "%10s right-aligns 'Bob' in a 10-character space (Canvas hides those spaces). "
      "%06.2f means 2 decimal places (95.68) in a total width of 6, padded with "
      "zeros -> 095.68.",
      code(r'''
        name = "Bob"
        score = 95.678
        print("Student: %10s | Score: %06.2f" % (name, score))
      ''')),

    Q("Exam 1", 23, "What happens when you run this code?",
      ["Hex: 255, Integer: ff, Float: 3.14", "Hex: FF, Integer: 255, Float: 3.140000",
       "Hex: 255, Integer: 255, Float: 3.14", "Hex: ff, Integer: 255, Float: 3.140000",
       "Error due to mixing types", "Hex: 0xff, Integer: 255, Float: 3.140000"],
      "Hex: ff, Integer: 255, Float: 3.140000",
      "%x = lowercase hex with no 0x prefix (255 -> ff). %d = integer. "
      "%f = float with 6 decimal places by default.",
      code(r'''
        print("Hex: %x, Integer: %d, Float: %f" % (255, 255, 3.14))
      ''')),

    Q("Exam 1", 24, "What will the following code output?",
      ["Error", "12", "60", "30", "40", "24"],
      "40",
      "a=4, b keeps its default of 2, and c is overridden to 5. 4 * 2 * 5 = 40.",
      code(r'''
        def multiply(a, b=2, c=3):
            return a * b * c

        print(multiply(4, c=5))
      ''')),

    Q("Exam 1", 25, "What does this code print?",
      ["15", "Error", "(5, 10)", "(10,)", "10", "5"],
      "10",
      "*args packs every argument into a tuple: (5, 10, 15). Index 1 is the SECOND item -> 10.",
      code(r'''
        def f(*args):
            return args[1]

        print(f(5, 10, 15))
      ''')),

    Q("Exam 1", 26, "What is the effect of this import statement?\n    from random import randint as ri",
      ["Causes a syntax error", "Imports a module called randint",
       "Imports the randint function and renames it ri", "Imports randint and ri functions",
       "Creates an alias random as ri", "Imports the entire random module as ri"],
      "Imports the randint function and renames it ri",
      "`from MODULE import NAME as ALIAS` brings in ONE function under a new name. "
      "Notice in dev mode: ri exists, but `random` does not.",
      code(r'''
        from random import randint as ri
        roll = ri(1, 6)
        print(roll)
      '''), demo=True),

    Q("Exam 1", 27, "Which import will raise an error if the module nonexistent does not exist?",
      ["All of the above.", "from nonexistent import def(x)", "from nonexistent import *",
       "import nonexistent as None", "import nonexistent", "import nonexistent as ne"],
      "All of the above.",
      "They all fail. The normal-looking ones raise ModuleNotFoundError. "
      "'def(x)' and 'as None' are SyntaxErrors, because def and None are reserved words.",
      code(r'''
        tests = ["from nonexistent import def(x)",
                 "from nonexistent import *",
                 "import nonexistent as None",
                 "import nonexistent",
                 "import nonexistent as ne"]
        for stmt in tests:
            try:
                exec(stmt)
            except Exception as e:
                print(type(e).__name__, "<-", stmt)
      '''), demo=True),
]

# ---------------------------------------------------------------------------
# PRACTICE EXAM 2
# ---------------------------------------------------------------------------
QUIZ2 = [
    Q("Exam 2", 1, "What is printed when we execute the following code?",
      ["5 3 x+y=8", "5 5 x+y=10", "Error", "2 5 x+y=7", "3 3 x+y=6", "2 3 x+y=5"],
      "5 5 x+y=10",
      "x, y = 2, 3 sets x=2 and y=3. In x = y = x + y the right side is computed ONCE "
      "(2+3 = 5), then that 5 goes into BOTH x and y. f\"{x+y=}\" is the "
      "'debug' f-string: it prints the expression text, an =, then the value -> x+y=10.",
      code(r'''
        x, y = 2, 3
        x = y = x + y
        print(x, y, f"{x+y=}")
      ''')),

    Q("Exam 2", 2, "Choose the only line that does not raise a syntax/name error.",
      ['print("x =", x)', 'x = 1; print(f"{x}")', 'print(f"{val=}")', 'print("done");',
       "# just a comment", "3x = 4"],
      ['x = 1; print(f"{x}")', 'print("done");', "# just a comment"],
      "The intended answer is x = 1; print(f\"{x}\"), because x gets defined before "
      "it's used. print(\"x =\", x) and f\"{val=}\" are NameErrors (the variable doesn't "
      "exist), and 3x = 4 is a SyntaxError (names can't start with a digit). The demo "
      "shows that 'print(\"done\");' and the comment ALSO don't raise errors (a "
      "trailing ; is legal). So this tool accepts all three, but expect the first on the exam.",
      code(r'''
        lines = ['print("x =", x)', 'x = 1; print(f"{x}")', 'print(f"{val=}")',
                 'print("done");', '# just a comment', '3x = 4']
        for line in lines:
            try:
                exec(line, {})
                print("   OK ->", line)
            except Exception as e:
                print("  ", type(e).__name__, "->", line)
      '''), demo=True),

    Q("Exam 2", 3, "User types 8. Output?",
      ["64", "16", "None", "88", '"16"', "Error"],
      "88",
      "input() returns the STRING '8'. A string * 2 repeats it, so the result is '88'. "
      "To get 16 you'd need int(val) * 2.",
      code(r'''
        val = input()
        print(val*2)
      '''), inputs=["8"]),

    Q("Exam 2", 4, "Output?",
      ['Hello\nWorld"!', "Hello World!", 'Hello\\nWorld"!', "None", "Error", 'Hello "World!'],
      'Hello\nWorld"!',
      r'\n is a newline, so World moves to the next line. \" is an escaped quote: a real " '
      "character inside the string that doesn't end it.",
      code(r'''
        print("Hello\nWorld\"!")
      ''')),

    Q("Exam 2", 5, "User types 12.0. What prints?",
      ["13.0", "Error", "12.1", "121", "13", "12"],
      "13",
      "'12.0' -> float -> 12.0 -> int(12.0) -> 12 -> +1 -> 13 (an int, so no .0). "
      "Note: int('12.0') straight from the string WOULD be a ValueError. Going through "
      "float first avoids that.",
      code(r'''
        n = input()
        n = float(n)
        print(int(n)+1)
      '''), inputs=["12.0"]),

    Q("Exam 2", 6, "Exact layout printed by:",
      ['Line1\\n\n\nLine2"OK"', 'Line1\n\\nLine2"OK"', 'Line1\\nLine2"OK"', "Error",
       'Line1\\n\nLine2"OK"', "Line1\\nLine2OK"],
      'Line1\\n\nLine2"OK"',
      r'"\\" is an escaped BACKSLASH, so "Line1\\n" prints the characters Line1\n '
      r"(a backslash and an n, NOT a newline). print() then adds its own newline, so "
      r'Line2"OK" goes on the next line. \" prints a quote.',
      code(r'''
        print("Line1\\n")
        print("Line2\"OK\"")
      ''')),

    Q("Exam 2", 7, "Output?",
      ["None", "True", "One", "Error", "Both/None", "False"],
      "One",
      "x=0 is falsy and y=5 is truthy. (x or y) -> 5 (truthy). (x and y) -> 0, so "
      "not 0 -> True. Truthy and True -> the if runs -> 'One'. The elif is never checked.",
      code(r'''
        x, y = 0, 5
        if (x or y) and not (x and y):
            print("One")
        elif x == 0:
            print("Both/None")
      ''')),

    Q("Exam 2", 8, "Which branch is executed?",
      ["Nothing", "90", "Hit", "Miss", "0", "Error"],
      "Hit",
      "n < 10 is False, but (n >= 10 and n % 5 == 0) is True and True -> True. "
      "False or True -> True -> 'Hit'.",
      code(r'''
        n = 90
        if n < 10 or (n >= 10 and n % 5 == 0):
            print("Hit")
        else:
            print("Miss")
      ''')),

    Q("Exam 2", 9, "Which expression is True?",
      ['"Bob" == "bob" or 0', "0 and 1", "(3 < 5) and (8 >= 8)", "5 > 7 or 2 > 3 and 0",
       "4 < 4 and 1", "not (6 <= 6)"],
      "(3 < 5) and (8 >= 8)",
      "3 < 5 is True and 8 >= 8 is True (>= includes equal). The others: 'Bob' != 'bob' "
      "(case matters) so it gives 0. '0 and 1' gives 0. 'and' runs before 'or', so "
      "False or (False and 0) -> False. 4 < 4 is False. 6 <= 6 is True, so not -> False.",
      code(r'''
        print("Bob" == "bob" or 0)
        print(0 and 1)
        print((3 < 5) and (8 >= 8))
        print(5 > 7 or 2 > 3 and 0)
        print(4 < 4 and 1)
        print(not (6 <= 6))
      '''), demo=True),

    Q("Exam 2", 10, "Output?",
      ["B", "Nothing", "Error", "A", "C", "A B"],
      "A",
      "12 > 0, so you go inside. 12 >= 12 is True -> 'A'. Once one branch of an "
      "if/elif runs, the rest are skipped, so 'B' never prints even though 12 > 10. "
      "The else belongs to the OUTER if.",
      code(r'''
        x = 12
        if x > 0:
            if x >= 12:
                print('A')
            elif x > 10:
                print('B')
        else:
            print('C')
      ''')),

    Q("Exam 2", 11, "Output?",
      ["Nothing", "T", "0", "False", "True", "Error"],
      "Nothing",
      "flag is True, so `pass` runs, and it does nothing. The else (with the 'T') "
      "never runs.",
      code(r'''
        flag = True
        if flag:
            pass
        else:
            if not flag:
                print('T')
      ''')),

    Q("Exam 2", 12, "Output?",
      ["Error", "Has", "Empty", "Nothing", "False", "None"],
      "Empty",
      "x != None -> False. not x -> not None -> True (None is falsy). False or True -> True -> 'Empty'.",
      code(r'''
        x = None
        if x != None or not x:
            print("Empty")
        else:
            print("Has")
      ''')),

    Q("Exam 2", 13, "Output?",
      ["[1, 2, 3]", "[1, 9, 3]", "[[1,9,3]]", "Error", "None", "[9, 2, 3]"],
      "[1, 9, 3]",
      "b = [a, a] holds two REFERENCES to the SAME list a, not copies. b[0][1] = 9 "
      "changes a, so b[1] (also a) shows [1, 9, 3]. In dev mode, watch `a` change "
      "even though the line only mentions b!",
      code(r'''
        a = [1, 2, 3]
        b = [a, a]
        b[0][1] = 9
        print(b[1])
      ''')),

    Q("Exam 2", 14, "Output?",
      ["[10, 20, 30]", "[10, 30, 30, 30]", "[10, -10, 30, -10]", "[10, 10, 30, 10]",
       "Error", "[10, 20, 30, 10]"],
      "[10, 10, 30, 10]",
      "nums[1] = 30 - 20 = 10, giving [10, 10, 30]. Then append(nums[1]) adds 10 -> [10, 10, 30, 10].",
      code(r'''
        nums = [10, 20, 30]
        nums[1] = nums[2] - nums[1]
        nums.append(nums[1])
        print(nums)
      ''')),

    Q("Exam 2", 15, "Output?",
      ["3 4", "Error", "13", "34", "3  4", "1 3"],
      ["3 4", "3  4"],
      "del data[1] removes the value 1 -> [0, 2, 3]. data[-1] is the last item, 3. "
      "insert(1, 3) puts 3 at index 1 -> [0, 3, 2, 3]. data[1] = 3, len = 4. "
      "(Canvas lists '3 4' twice.)",
      code(r'''
        data = [0, 1, 2, 3]
        del data[1]
        data.insert(1, data[-1])
        print(data[1], len(data))
      ''')),

    Q("Exam 2", 16, "Which of the following about Python dictionaries is true?",
      ["Keys must always be integers", "Keys can be lists", "Keys must be unique",
       "Duplicate keys are allowed", "Values must be unique"],
      "Keys must be unique",
      "Each key appears once. Assigning to an existing key REPLACES its value. "
      "Keys can be str/int/tuple (unchangeable types), but not lists. Values can repeat.",
      code(r'''
        d = {"a": 1, "a": 2}
        print(d)
        d[(1, 2)] = "tuple key works"
        print(d)
        try:
            d[[1, 2]] = "list key?"
        except TypeError as e:
            print("TypeError:", e)
      '''), demo=True),

    Q("Exam 2", 17, "Output?",
      ["False 2", "True 2", "False 5", "False 3", "True 5", "True 3"],
      "False 5",
      "m starts as {'x':1}. Add y=2, delete x -> {'y': 2}. Then y = 2 + 3 = 5. "
      "'x' in m -> False.",
      code(r'''
        m = {"x":1}
        m["y"] = 2
        del m["x"]
        m["y"] = m["y"] + 3
        print("x" in m, m["y"])
      ''')),

    Q("Exam 2", 18, "Output?",
      ["{'a':3, 'b':3}", "{'a':1, 'b':3}", "Error", "{'a':1, 'b':1}", "{'a':3}", "{'a':2, 'b':3}"],
      "{'a':3, 'b':3}",
      "b = a + 2 = 3. Then a = b = 3. Both are 3.",
      code(r'''
        d = {"a":1}
        d["b"] = d["a"] + 2
        d["a"] = d["b"]
        print(d)
      ''')),

    Q("Exam 2", 19, "Which statement is true about range(5)?",
      ["Produces 6 values", "Produces [1,2,3,4,5]", "Always returns a list",
       "Produces [0,1,2,3,4]", "Cannot be iterated", "Includes both start and end"],
      "Produces [0,1,2,3,4]",
      "range starts at 0 by default and STOPS BEFORE the end number. It's a range "
      "object (not a list), but you can loop over it or convert it with list().",
      code(r'''
        r = range(5)
        print(r, list(r), len(r))
        print(list(range(2, 10, 3)))
      '''), demo=True),

    Q("Exam 2", 20, "Which statement about break is correct?",
      ["Ends all loops at once", "Execution jumps to the last line of the program.",
       "The outer loop restarts from 0.", "Both loops continue normally.",
       "Ends only the innermost loop", "The break is ignored in nested loops."],
      "Ends only the innermost loop",
      "break exits ONLY the loop it's directly inside. The outer loop keeps going "
      "with its next value.",
      code(r'''
        for i in range(3):
            for j in range(3):
                if j == 1:
                    break
                print("i =", i, "j =", j)
      '''), demo=True),

    Q("Exam 2", 21, "Output?",
      ["1\n3", "Nothing", "Error", "1 3", "1 2 3", "2"],
      "1\n3",
      "range(1,4) is 1, 2, 3. For 2 (even), continue skips the append. So out = [1, 3], "
      "and each print puts its number on its own line.",
      code(r'''
        out = []
        for i in range(1,4):
            if i % 2 == 0:
                continue
            out.append(i)
        for v in out:
            print(v)
      ''')),

    Q("Exam 2", 22, "If a function has no return statement:",
      ["It returns an empty string.", "It raises an error.", "It stops program execution.",
       "It returns None.", "It loops infinitely.", "It returns 0."],
      "It returns None.",
      "Every function returns SOMETHING. With no return statement it returns None.",
      code(r'''
        def say_hi():
            print("hi")

        result = say_hi()
        print(result)
      '''), demo=True),

    Q("Exam 2", 23, "Which is correct about function definitions?",
      ["Functions must have parameters.", "Functions must be defined before use.",
       "Functions cannot call other functions.", "Function names must include parentheses.",
       "Function names must be uppercase.", "Functions cannot return values."],
      "Functions must be defined before use.",
      "Python runs top to bottom. A def line must run before you can call the "
      "function. The demo calls it too early and gets a NameError.",
      code(r'''
        try:
            greet()
        except NameError as e:
            print("NameError:", e)

        def greet():
            print("hello!")

        greet()
      '''), demo=True),

    Q("Exam 2", 24, "Output?",
      ["Hi!\nHi", "Error", "Hi!\nHi!", "!Hi\nHi", "None", "Hi\nHi!"],
      "Hi!\nHi",
      "Inside shout(), text starts out pointing at the same 'Hi'. text = text + '!' "
      "makes a NEW string and only changes the LOCAL name text. msg outside is "
      "untouched (strings can't be changed in place). So it prints Hi! then Hi.",
      code(r'''
        msg = "Hi"
        def shout(text):
            text = text + "!"
            print(text)
        shout(msg)
        print(msg)
      ''')),

    Q("Exam 2", 25, "Output?",
      ["Error", "False", "Hello\nTrue", "True", "Nothing", "Hello\nFalse"],
      "Hello\nTrue",
      "Calling hello() prints Hello. It has no return statement, so it returns None, "
      "and x = None. x == None -> True.",
      code(r'''
        def hello():
            print("Hello")
        x = hello()
        print(x == None)
      ''')),

    Q("Exam 2", 26, "%pip install emoji (in Colab) does what?",
      ["Installs the emoji package.", "Removes the emoji package.", "Runs a Python print command.",
       "Updates Python interpreter.", "Converts code to emojis.", "Is invalid Python syntax."],
      "Installs the emoji package.",
      "In Colab/Jupyter, a line starting with % is a 'magic' command. %pip install X "
      "installs package X so you can import it. In a terminal you'd run: pip install emoji",
      code(r'''
        # %pip install emoji   <- only works in Colab/Jupyter
        try:
            import emoji
            print("emoji IS installed on this computer")
        except ImportError:
            print("emoji is NOT installed here - %pip install emoji would fix that")
      '''), demo=True),

    Q("Exam 2", 27, "Output?",
      ["Random 4-6", "None", "5", "0", "1", "Error"],
      "5",
      "randint(a, b) includes BOTH ends. randint(5, 5) can only ever give 5. "
      "`import random as R` loads the whole module under the short name R.",
      code(r'''
        import random as R
        lo = hi = 5
        print(R.randint(lo, hi))
      ''')),

    Q("Exam 2", 28, "Output?",
      [":fire:", "Error", "\U0001F525", "Nothing", "fire", '":fire:"'],
      "\U0001F525",
      "emojize() turns emoji codes like :fire: into the real emoji character.",
      code(r'''
        from emoji import emojize
        print(emojize(":fire:"))
      ''')),

    Q("Exam 2", 29, "Which is true about string slicing s[1:4]?",
      ["Always returns an empty string.", "Always returns 4 characters.",
       "Includes characters at positions 1,2,3.", "Excludes index 1.",
       "Includes positions 1 through 4.", "Raises error if string is shorter."],
      "Includes characters at positions 1,2,3.",
      "In a slice, the START is included and the STOP is excluded. Slices never "
      "raise an error. If the string is short, you just get less back.",
      code(r'''
        s = "abcdef"
        print(s[1:4])
        print("hi"[1:4])
      '''), demo=True),

    Q("Exam 2", 30, 'To change "test" into "best", which approach works?',
      ["Replace using .upper().", "Change variable type.",
       'Modify string directly with word[0]="b".', "Convert to list, change, join back.",
       "Use dictionary mapping.", "Impossible."],
      "Convert to list, change, join back.",
      "Strings are IMMUTABLE (word[0] = 'b' raises TypeError). A list CAN be "
      "changed, so: list(word) -> change -> ''.join(...).",
      code(r'''
        word = "test"
        try:
            word[0] = "b"
        except TypeError as e:
            print("TypeError:", e)
        letters = list(word)
        letters[0] = "b"
        word = "".join(letters)
        print(word)
      '''), demo=True),

    Q("Exam 2", 31, "Output?",
      ["None", "h3ll0", "h3llo", "Error", "hello", "3hll0"],
      "h3ll0",
      "list('hello') -> ['h','e','l','l','o']. Index 1 becomes '3' and index 4 "
      "becomes '0'. Then join -> 'h3ll0'.",
      code(r'''
        word = "hello"
        L = list(word)
        L[1] = "3"
        L[4] = "0"
        print("".join(L))
      ''')),

    Q("Exam 2", 32, "Output?",
      ["cxyz", "Error", "bcxyz", "ABCX", "bcdx", "bcxy"],
      "bcxy",
      ".lower() gives 'abcxyz'. [1:5] takes indexes 1, 2, 3, 4 -> 'bcxy'.",
      code(r'''
        txt = "abcXYZ"
        print(txt.lower()[1:5])
      ''')),

    Q("Exam 2", 33, "Which is true about lists vs strings?",
      ["Strings are mutable, lists are immutable.", "Both disallow slicing.",
       "Both must contain numbers.", "Both are mutable.",
       "Lists are mutable, strings are immutable.", "Neither can be indexed."],
      "Lists are mutable, strings are immutable.",
      "Mutable = can be changed in place. You can do lst[0] = 'x', but s[0] = 'x' is a "
      "TypeError. Both can be indexed and sliced.",
      code(r'''
        lst = ["c", "a", "t"]
        lst[0] = "b"
        print(lst)
        s = "cat"
        print(s[0], s[1:])
        s[0] = "b"
      '''), demo=True),

    Q("Exam 2", 34, "Which formatting token is for floating-point?",
      ["%c", "%d", "%s", "%f", "%x", "None"],
      "%f",
      "%f = float, %d = integer, %s = string, %x = hex, %c = character.",
      code(r'''
        print("%f | %.2f | %d | %s | %x | %c" % (2.5, 2.5, 2.5, 2.5, 255, 65))
      '''), demo=True),

    Q("Exam 2", 35, "from random import randint as dice   means:",
      ["All random functions are renamed dice.", "Error.", "dice is a list of random numbers.",
       "dice becomes a dictionary of functions.", "The whole random module is loaded as dice.",
       "Only the function randint is imported, using alias dice."],
      "Only the function randint is imported, using alias dice.",
      "from ... import ... brings in just that one function. `as dice` gives it a new "
      "name. The name `random` itself is NOT available (the demo shows the NameError).",
      code(r'''
        from random import randint as dice
        print(dice(1, 6))
        print(random)
      '''), demo=True),
]

# ---------------------------------------------------------------------------
# BONUS QUESTIONS (written to stretch the same topics a bit further)
# ---------------------------------------------------------------------------
BONUS = [
    Q("Bonus", 1, "Output? (the | marks show exactly where spaces go)",
      ["   tea|3.50   |", "tea   |   3.50|", "tea|3.50|", "   tea|3.5    |", "tea   |3.50   |", "Error"],
      "   tea|3.50   |",
      "Format spec = [align][width][.precision][type]. :>6 right-aligns in 6 characters. "
      ":<7.2f means left-aligned, 7 wide, 2 decimals.",
      code(r'''
        item = "tea"
        price = 3.5
        print(f"{item:>6}|{price:<7.2f}|")
      ''')),

    Q("Bonus", 2, "Output?",
      ["3 2 -4", "3 2 -3", "3.4 2 -3.4", "3 2 3", "4 2 -4", "3 3 -4"],
      "3 2 -4",
      "// is FLOOR division: it rounds DOWN toward negative infinity. 17/5 = 3.4 -> 3, "
      "and -17/5 = -3.4 -> -4 (not -3!). % gives the remainder: 17 % 5 = 2. "
      "Note: -a // 5 means (-a) // 5.",
      code(r'''
        a = 17
        print(a // 5, a % 5, -a // 5)
      ''')),

    Q("Bonus", 3, "Output?",
      ["6", "7", "6.5", "3 3", "ValueError (crash)", "3.53.5"],
      "ValueError (crash)",
      "int(float('3.5')) is fine -> 3. But int('3.5') crashes: int() can't read a "
      "string that has a decimal point. Dev mode shows exactly which part fails.",
      code(r'''
        s = "3.5"
        print(int(float(s)) + int(s))
      ''')),

    Q("Bonus", 4, "Output?",
      ["hi 0 0", "True False False", "hi hi 0", "0 0 hi", "True 0 False", "hi False 0"],
      "hi 0 0",
      "and / or return one of the actual VALUES, not just True/False. "
      "`a or b` gives the first truthy value (or the last one). "
      "`a and b` gives the first falsy value (or the last one). "
      "0 or 'hi' -> 'hi'. 0 and 'hi' -> 0. 'hi' and 0 -> 0.",
      code(r'''
        a = 0
        b = "hi"
        print(a or b, a and b, b and a)
      ''')),

    Q("Bonus", 5, "Output?",
      ["True False True", "True True True", "True False False", "False False True",
       "Error", "True True False"],
      "True False True",
      "Comparisons can chain: 1 < x < 10 means (1 < x) and (x < 10) -> True. "
      "10 > x > 6 -> 5 > 6 is False. x == 5 == 5.0 -> True (int 5 equals float 5.0).",
      code(r'''
        x = 5
        print(1 < x < 10, 10 > x > 6, x == 5 == 5.0)
      ''')),

    Q("Bonus", 6, "Output?",
      ["['hell0', ' w0rld']", "['hell0', 'w0rld']", "['Hell0', ' W0rld']", "hell0, w0rld",
       "['  hell0', ' w0rld  ']", "Error"],
      "['hell0', ' w0rld']",
      "Methods chain left to right: strip() removes the outer spaces, lower() lowercases, "
      "replace('o','0') swaps EVERY o, and split(',') cuts at the comma. The space after "
      "the comma stays with ' w0rld'.",
      code(r'''
        s = "  Hello, World  "
        print(s.strip().lower().replace("o", "0").split(","))
      ''')),

    Q("Bonus", 7, "Output?",
      ["hon pto no", "hon pyh no", "hon pto on", "on pto no", "hon ptn no", "Error"],
      "hon pto no",
      "word[-3:] = the last 3 characters -> 'hon'. word[::2] = every 2nd character "
      "from the start -> p,t,o. word[::-1] reverses it -> 'nohtyp', then [:2] -> 'no'.",
      code(r'''
        word = "python"
        print(word[-3:], word[::2], word[::-1][:2])
      ''')),

    Q("Bonus", 8, "Output?",
      ["[1, 2, 3, 4] 4 4", "[1, 2, 3] 4 4", "[1, 2, 3, 4, 5] 5 5", "[1, 2, 3, 4] 4 5",
       "[1, 2, 3, 4, 5] 4 4", "[1, 2, 3] 3 3"],
      "[1, 2, 3, 4] 4 4",
      "b = a makes b ANOTHER NAME for the same list. c = a[:] makes a COPY. So "
      "b.append(4) changes a too, and c.append(5) only changes the copy. "
      "c was [1,2,3] -> [1,2,3,5], so its length is 4.",
      code(r'''
        a = [1, 2, 3]
        b = a
        c = a[:]
        b.append(4)
        c.append(5)
        print(a, len(b), len(c))
      ''')),

    Q("Bonus", 9, "Output?",
      ["None [1, 2, 3] ['a', 'b', 'c']", "[1, 2, 3] [1, 2, 3] abc",
       "[1, 2, 3] [3, 1, 2] ['a', 'b', 'c']", "None [3, 1, 2] abc",
       "None [1, 2, 3] abc", "Error"],
      "None [1, 2, 3] ['a', 'b', 'c']",
      "list.sort() sorts IN PLACE and returns None (a classic trap). sorted() returns "
      "a NEW list, and sorted() on a string gives a list of its characters.",
      code(r'''
        nums = [3, 1, 2]
        result = nums.sort()
        print(result, nums, sorted("cab"))
      ''')),

    Q("Bonus", 10, "Output?",
      ["no evens", "even found", "Nothing", "even found\nno evens", "Error", "3 5 7"],
      "no evens",
      "A for loop can have an else. The else runs only if the loop finished WITHOUT "
      "hitting break. No number is even, so break never runs, and the else prints.",
      code(r'''
        for n in [3, 5, 7]:
            if n % 2 == 0:
                print("even found")
                break
        else:
            print("no evens")
      ''')),

    Q("Bonus", 11, "Output?",
      ["5 12", "5 15", "4 12", "5 10", "3 3", "Infinite loop"],
      "5 12",
      "i is increased BEFORE the continue, so the loop always moves forward. When "
      "i == 3, continue skips the add. total = 1 + 2 + 4 + 5 = 12, and the loop "
      "stops when i is 5.",
      code(r'''
        i = 0
        total = 0
        while i < 5:
            i += 1
            if i == 3:
                continue
            total += i
        print(i, total)
      ''')),

    Q("Bonus", 12, "Output?",
      ["1 0 2 0 2 1", "0 0 1 0 1 1 2 0 2 1 2 2", "1 0 2 0", "Nothing", "0 1 0 2 1 2", "1 0 2 1"],
      "1 0 2 0 2 1",
      "break only stops the INNER loop. i=0: j=0 equals i, so break right away "
      "(nothing printed). i=1: prints 1 0, then breaks at j=1. i=2: prints 2 0 and 2 1, "
      "then breaks at j=2. end=' ' keeps everything on one line.",
      code(r'''
        for i in range(3):
            for j in range(3):
                if j == i:
                    break
                print(i, j, end=" ")
        print()
      ''')),

    Q("Bonus", 13, "Output?",
      ["0 10 None", "10 10 None", "0 10 Error", "0 None None", "None 10 None", "KeyError"],
      "0 10 None",
      "dict.get(key, default) never crashes. If the key exists you get its value "
      "(even 0), otherwise the default. With no default given, a missing key gives None.",
      code(r'''
        stock = {"apple": 3, "pear": 0}
        print(stock.get("pear", 10), stock.get("kiwi", 10), stock.get("kiwi"))
      ''')),

    Q("Bonus", 14, "Output?",
      ["{'a': 3, 'b': 1, 'c': 1}", "{'a': 1, 'b': 1, 'c': 1}", "{'a': 3}", "['a', 'b', 'c']",
       "KeyError", "{'a': 2, 'b': 0, 'c': 0}"],
      "{'a': 3, 'b': 1, 'c': 1}",
      "The classic counting pattern. counts.get(w, 0) gives the current count, or 0 "
      "if w isn't a key yet, then you add 1. Step through it in dev mode to watch the dict grow.",
      code(r'''
        words = ["a", "b", "a", "c", "a"]
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        print(counts)
      ''')),

    Q("Bonus", 15, "Output?",
      ["10 20", "20 20", "10 10", "20 10", "Error", "None 20"],
      "10 20",
      "Assigning x inside a function creates a NEW LOCAL x. The global x stays 10. "
      "Dev mode shows both: the local x inside change() and the global x.",
      code(r'''
        x = 10
        def change():
            x = 20
            return x
        y = change()
        print(x, y)
      ''')),

    Q("Bonus", 16, "Output? (tricky!)",
      ["[1, 2]", "[2]", "[1]", "Error", "None", "[[1], 2]"],
      "[1, 2]",
      "A default value is created ONCE, when def runs, not on every call. So both "
      "calls share the SAME list. That's why a list makes a dangerous default. "
      "The safe way is: def add(item, bucket=None): if bucket is None: bucket = []",
      code(r'''
        def add(item, bucket=[]):
            bucket.append(item)
            return bucket
        add(1)
        print(add(2))
      ''')),

    Q("Bonus", 17, "Output?",
      ["8\nNone", "8\n8", "8", "None", "Error", "4\nNone"],
      "8\nNone",
      "print() SHOWS a value. return SENDS one back. double() prints 8 but returns "
      "nothing, so result is None.",
      code(r'''
        def double(n):
            print(n * 2)
        result = double(4)
        print(result)
      ''')),

    Q("Bonus", 18, "Output?",
      ["2 ['x', 'y']", "4 ['x', 'y']", "2 [3, 4]", "4 {'x': 3, 'y': 4}",
       "2 {'x': 3, 'y': 4}", "Error"],
      "2 ['x', 'y']",
      "*args collects POSITIONAL arguments into a tuple (1, 2). **kwargs collects "
      "NAMED arguments into a dict {'x': 3, 'y': 4}. list() of a dict gives its keys.",
      code(r'''
        def info(*args, **kwargs):
            print(len(args), list(kwargs))
        info(1, 2, x=3, y=4)
      ''')),

    Q("Bonus", 19, "Output?",
      ["Hi, Ann?", "Hi, Ann!", "Ann, Hi?", "?, Ann!", "Hi, Ann", "Error"],
      "Hi, Ann?",
      "Keyword arguments let you skip ahead. greeting keeps its default 'Hi', and "
      "punct is set to '?'.",
      code(r'''
        def greet(name, greeting="Hi", punct="!"):
            return f"{greeting}, {name}{punct}"
        print(greet("Ann", punct="?"))
      ''')),

    Q("Bonus", 20, "Output?",
      ["bat", "cat", "TypeError (crash)", "b", "bcat", "Nothing"],
      "TypeError (crash)",
      "Strings are immutable, so you can't assign to s[0]. The program crashes "
      "before print runs. The fix: s = 'b' + s[1:]",
      code(r'''
        s = "cat"
        s[0] = "b"
        print(s)
      ''')),

    Q("Bonus", 21, "Output? (| marks show where spaces go)",
      ["  3.1|42  |[1, 2]", "3.1|42|[1, 2]", "3.14159|  42|[1, 2]", "  3.1|  42|[1, 2]",
       "3.1  |42  |[1, 2]", "Error"],
      "  3.1|42  |[1, 2]",
      "%5.1f = 1 decimal place, 5 wide, right-aligned -> '  3.1'. %-4d: the - means "
      "LEFT-align, 4 wide -> '42  '. %s works on anything (it uses str()).",
      code(r'''
        print("%5.1f|%-4d|%s" % (3.14159, 42, [1, 2]))
      ''')),

    Q("Bonus", 22, "Output?",
      ["1 Al 30\n2 Bo 25", "0 Al 30\n1 Bo 25", "1 Al 30\n2 Bo 25\n3 Cy None", "Error",
       "1 ('Al', 30)\n2 ('Bo', 25)", "1 Al 30\n2 Bo 25\n3 Cy"],
      "1 Al 30\n2 Bo 25",
      "zip() pairs items up and STOPS at the shortest list, so Cy is dropped. "
      "enumerate(..., start=1) adds a counter starting at 1. (n, a) unpacks each pair.",
      code(r'''
        names = ["Al", "Bo", "Cy"]
        ages = [30, 25]
        for i, (n, a) in enumerate(zip(names, ages), start=1):
            print(i, n, a)
      ''')),

    Q("Bonus", 23, "Output?",
      ["[1, 4, 16, 25]", "[9, 36]", "[1, 2, 4, 5]", "[1, 4, 9, 16, 25, 36]", "[1, 16, 25]", "Error"],
      "[1, 4, 16, 25]",
      "A list comprehension is a loop in one line: [EXPRESSION for ITEM in LIST if "
      "CONDITION]. It keeps n only when n % 3 != 0 (that drops 3 and 6), then squares it.",
      code(r'''
        nums = [1, 2, 3, 4, 5, 6]
        print([n * n for n in nums if n % 3 != 0])
      ''')),

    Q("Bonus", 24, "The user just presses Enter (types nothing). What is the LAST line printed?",
      ["Empty: str", "Yes: ", "Empty: NoneType", "Error", "Yes: None", "Empty: bool"],
      "Empty: str",
      "Pressing Enter gives an EMPTY STRING '', not None. '' is falsy, so the else runs, "
      "and its type is still str.",
      code(r'''
        answer = input("Continue? ")
        if answer:
            print("Yes:", answer)
        else:
            print("Empty:", type(answer).__name__)
      '''), inputs=[""]),

    Q("Bonus", 25, "Output?",
      ["[1, 10, 7]", "[10, 7, 1]", "[1, 10, 7, 4]", "[4, 10, 7]", "Error", "[1, 10, 4, 7]"],
      "[1, 10, 7]",
      "range(10, 0, -3) counts DOWN by 3: 10, 7, 4, 1. remove(4) deletes the VALUE 4. "
      "pop() removes and returns the LAST item (1). insert(0, 1) puts it at the front.",
      code(r'''
        r = list(range(10, 0, -3))
        r.remove(4)
        r.insert(0, r.pop())
        print(r)
      ''')),
]

# ===========================================================================
# FINAL EXAM question bank  -  kept completely apart from the midterm sets above
# ===========================================================================
# ---------------------------------------------------------------------------
# FINAL EXAM PRACTICE 1
# ---------------------------------------------------------------------------
FINAL1 = [
    Q("Final 1", 1, "What does the following code output?",
      ["Circle", "0", "c.radius", "radius", "Error: radius not found", "7"],
      "7",
      "Circle(7) creates an object, and Python automatically calls __init__ with self = that new "
      "object and radius = 7. The line self.radius = radius stores 7 ON the object, so c.radius "
      "reads it back.",
      code(r'''
        class Circle:
            def __init__(self, radius):
                self.radius = radius

        c = Circle(7)
        print(c.radius)
      ''')),

    Q("Final 1", 2, "Which of the following best describes the use of self in a class?",
      ["Refers to the superclass", "Refers to the current instance of the class",
       "Refers to the class name", "Refers to the constructor", "Used to define static methods",
       "A built-in Python function"],
      "Refers to the current instance of the class",
      "self is simply the object the method is working on. When you write a.speak(), Python quietly "
      "passes a in as self - so the same method code works for every object. It is not the class, "
      "and not a keyword either (just the usual name for a method's first parameter).",
      code(r'''
        class Dog:
            def __init__(self, name):
                self.name = name                  # self = the object being built

            def speak(self):
                return self.name + " says woof"   # self = whichever dog it was called on

        a = Dog("Rex")
        b = Dog("Fido")
        print(a.speak())
        print(b.speak())
      '''), demo=True),

    Q("Final 1", 3, "What will the following code output?",
      ["p1", "self.name", "John", "Jane", "name", "Error"],
      "Jane",
      "Every call to Person(...) builds a separate object with its own name attribute. p1 and p2 "
      "share nothing, so p2.name is 'Jane'.",
      code(r'''
        class Person:
            def __init__(self, name):
                self.name = name

        p1 = Person("John")
        p2 = Person("Jane")
        print(p2.name)
      ''')),

    Q("Final 1", 4, "What is the result of the following code?",
      ["Error", "Base", "super", "say", "Derived", "Base and Derived"],
      "Base and Derived",
      "d is a Derived, so d.say() runs Derived.say. Inside it, super().say() runs the PARENT's "
      "version (which returns 'Base'), and then ' and Derived' is glued on.",
      code(r'''
        class Base:
            def say(self):
                return "Base"

        class Derived(Base):
            def say(self):
                return super().say() + " and Derived"

        d = Derived()
        print(d.say())
      ''')),

    Q("Final 1", 5, "Which statement is true about method overriding?",
      ["Overridden methods cannot call the original method", "Only static methods can be overridden",
       "You must use @override decorator", "You can only override private methods",
       "Method overriding is not allowed in Python",
       "Overriding methods must use the same name as in the parent"],
      "Overriding methods must use the same name as in the parent",
      "To override, the child class defines a method with the SAME NAME as the parent's - that is "
      "all it takes. No decorator is needed, any normal method can be overridden, and the child can "
      "still reach the original with super().method().",
      code(r'''
        class Animal:
            def speak(self):
                return "..."

        class Cat(Animal):
            def speak(self):        # SAME name as the parent's method -> overrides it
                return "Meow"

            def talk(self):         # a different name -> just one more method
                return "Hi"

        print(Cat().speak())
        print(Animal().speak())
      '''), demo=True),

    Q("Final 1", 6, "What will this code output?",
      ["Car", "move", "Vehicle", "Error", "Nothing", "Moving"],
      "Moving",
      "Car has no move() of its own (its body is just pass), so Python looks in the parent class "
      "Vehicle and runs that one. Inheritance: the child gets the parent's methods for free.",
      code(r'''
        class Vehicle:
            def move(self):
                print("Moving")

        class Car(Vehicle):
            pass

        c = Car()
        c.move()
      ''')),

    Q("Final 1", 7, "Why would you use a setter in a Python class?",
      ["To retrieve an attribute", "To update or validate an attribute", "To initialize a class",
       "To create a method", "To define a loop", "To calculate a value"],
      "To update or validate an attribute",
      "A setter runs when you ASSIGN to the attribute (obj.x = value). That makes it the place to "
      "update the value - and to check it first (validate). Retrieving is the getter's job, and "
      "initializing is __init__'s.",
      code(r'''
        class Account:
            def __init__(self):
                self._balance = 0

            @property
            def balance(self):
                return self._balance

            @balance.setter
            def balance(self, value):
                if value >= 0:                # the setter can VALIDATE...
                    self._balance = value     # ...and then UPDATE

        acct = Account()
        acct.balance = 50
        acct.balance = -999       # rejected by the setter
        print(acct.balance)
      '''), demo=True),

    Q("Final 1", 8, "What will this code print?",
      ["30", "Error", "_age", "age", "None", "25"],
      "30",
      "p.age = 30 does not overwrite anything directly: it calls the @age.setter method with "
      "value = 30. Since 30 > 0, _age becomes 30. print(p.age) then calls the @property method "
      "(the getter), which returns _age.",
      code(r'''
        class Person:
            def __init__(self):
                self._age = 25

            @property
            def age(self):
                return self._age

            @age.setter
            def age(self, value):
                if value > 0:
                    self._age = value

        p = Person()
        p.age = 30
        print(p.age)
      ''')),

    Q("Final 1", 9, "Which statement about @property and @property.setter is true?",
      ["They are used for static attributes",
       "They allow controlled access and modification of private attributes",
       "They remove the need for __init__", "They can only be used in abstract classes",
       "They disable method overloading", "They automatically encrypt class variables"],
      "They allow controlled access and modification of private attributes",
      "@property lets a method be READ like a plain attribute (the getter), and the matching setter "
      "decides what happens when someone ASSIGNS to it. So the class controls how its 'private' "
      "_attribute is read and changed. HEADS UP: the setter decorator uses the property's own name, "
      "e.g. @gpa.setter - you never literally type @property.setter.",
      code(r'''
        class Student:
            def __init__(self):
                self._gpa = 3.0

            @property
            def gpa(self):              # runs when the code READS s.gpa
                print("(getter ran)")
                return self._gpa

            @gpa.setter
            def gpa(self, value):       # runs when the code ASSIGNS s.gpa = ...
                print("(setter ran)")
                if 0 <= value <= 4:
                    self._gpa = value

        s = Student()
        s.gpa = 3.8
        s.gpa = 12        # the setter refuses: not between 0 and 4
        print(s.gpa)
      '''), demo=True),

    Q("Final 1", 10, "How can you access a name-mangled attribute like __data from outside the class?",
      ['obj["__data"]', "obj._data", 'getattr(obj, "__data")', "obj._ClassName__data", "obj.__data",
       "obj.data"],
      "obj._ClassName__data",
      "Inside a class, a name with two leading underscores (__data) is automatically renamed to "
      "_ClassName__data. That is name mangling. From outside, obj.__data raises AttributeError, but "
      "the mangled name still works - 'pseudo-private', not truly hidden. getattr(obj, \"__data\") "
      "fails too, because text inside a string is never mangled.",
      code(r'''
        class Box:
            def __init__(self):
                self.__data = 42

        b = Box()
        print(b._Box__data)       # the mangled name works
        print(vars(b))            # the name the attribute is REALLY stored under
        print(b.__data)           # AttributeError: no mangling outside the class
      '''), demo=True),

    Q("Final 1", 11, "Which statement about class variables is true?",
      ["They are shared among all instances of the class", "They are always private",
       "They are declared only inside methods", "They are re-initialized with each object",
       "They can only be accessed using self", "They require the global keyword"],
      "They are shared among all instances of the class",
      "A class variable is written in the class body, outside any method. There is ONE copy, stored "
      "on the class, and every object sees it. It is not private, it is not re-created for each "
      "object, and it can be read through the class name (Dog.species) as well as through an object.",
      code(r'''
        class Dog:
            species = "Canine"           # class variable: ONE copy, shared

            def __init__(self, name):
                self.name = name         # instance variable: one per object

        a = Dog("Rex")
        b = Dog("Fido")
        print(a.species, b.species, Dog.species)
        Dog.species = "Wolf"
        print(a.species, b.species)
      '''), demo=True),

    Q("Final 1", 12, "What will this code output?",
      ["MyClass", "5", "show", "0", "cls", "Error"],
      "5",
      "@classmethod makes Python pass the CLASS itself as the first argument (named cls). So "
      "cls.value is MyClass.value, which is 5. No object is ever created here.",
      code(r'''
        class MyClass:
            value = 5

            @classmethod
            def show(cls):
                return cls.value

        print(MyClass.show())
      ''')),

    Q("Final 1", 13, "Which of the following best explains why you might use a custom exception?",
      ["To bypass try-except blocks", "To prevent inheritance", "To replace built-in exceptions",
       "To speed up runtime", "To create more meaningful and specific error messages",
       "To avoid using raise"],
      "To create more meaningful and specific error messages",
      "A custom exception gives an error a name that says exactly what went wrong in YOUR program "
      "(InsufficientFunds instead of a vague ValueError), and lets callers catch that one situation "
      "specifically. It still works with try/except and raise - it doesn't replace them.",
      code(r'''
        class InsufficientFunds(Exception):
            pass

        def withdraw(balance, amount):
            if amount > balance:
                raise InsufficientFunds(f"Need {amount - balance} more dollars")
            return balance - amount

        try:
            withdraw(100, 250)
        except InsufficientFunds as e:
            print("Custom error caught:", e)
      '''), demo=True),

    Q("Final 1", 14, "What exception is raised when you try to open a file that doesn't exist?",
      ["TypeError", "KeyError", "IOError", "ValueError", "ImportError", "FileNotFoundError"],
      "FileNotFoundError",
      "open() on a missing file raises FileNotFoundError. HEADS UP on 'IOError': in Python 3 that is "
      "just an old alias of OSError, and FileNotFoundError is a kind of OSError - so 'except IOError' "
      "would also catch it. But the exception actually raised, and the expected answer, is "
      "FileNotFoundError. (In this tool open() uses a pretend, empty folder: no real file is touched.)",
      code(r'''
        try:
            f = open("no_such_file.txt")
        except FileNotFoundError as e:
            print("FileNotFoundError caught:")
            print(e)
      '''), demo=True),

    Q("Final 1", 15, "What happens if you use raise without specifying an exception inside an except block?",
      ["Does nothing", "Prints an error message", "Raises TypeError", "Raises the same exception again",
       "Exits the program silently", "Raises ValueError"],
      "Raises the same exception again",
      "A bare raise inside an except block re-raises the exception that is being handled right now, "
      "unchanged. It is used to do something first (log it, clean up) and then let the error keep "
      "travelling upward to whoever called you.",
      code(r'''
        def convert(text):
            try:
                return int(text)
            except ValueError:
                print("noting the problem, then re-raising...")
                raise              # no name: the SAME ValueError continues upward

        try:
            convert("abc")
        except ValueError as e:
            print("the outer handler got the same error:", e)
      '''), demo=True),

    Q("Final 1", 16, "Which exception will be raised by this code?",
      ["NameError", "IndexError", "TypeError", "KeyError", "AttributeError", "ValueError"],
      "KeyError",
      "Asking a dictionary for a key it doesn't have raises KeyError. (IndexError is for list "
      "positions. my_dict.get(\"b\") would return None instead of crashing.)",
      code(r'''
        my_dict = {"a": 1}
        print(my_dict["b"])
      ''')),

    Q("Final 1", 17, "In a doubly linked list, each node contains:",
      ["Data and pointer to previous node only", "Data and pointer to next node only",
       "Data and pointers to both next and previous nodes", "Data and index value", "Only pointers",
       "Data only"],
      "Data and pointers to both next and previous nodes",
      "'Doubly' linked = two links per node: one to the NEXT node and one to the PREVIOUS node, "
      "plus the data. That lets you walk the list in both directions. A singly linked list only "
      "has the next pointer.",
      code(r'''
        class Node:
            def __init__(self, data):
                self.data = data
                self.next = None      # pointer to the node AFTER this one
                self.prev = None      # pointer to the node BEFORE this one

        a = Node("A")
        b = Node("B")
        c = Node("C")
        a.next = b
        b.prev = a
        b.next = c
        c.prev = b
        print(b.prev.data, b.data, b.next.data)
      '''), demo=True),

    Q("Final 1", 18, "Which of the following is true about stack overflow?",
      ["It is an error specific to linked lists", "It occurs only in queues",
       "It occurs when you pop from an empty stack", "It means the stack is empty",
       "It occurs when the stack exceeds its maximum capacity",
       "It means the program crashed due to memory leak"],
      "It occurs when the stack exceeds its maximum capacity",
      "Overflow = too much: pushing onto a stack that is already at its maximum capacity. Popping "
      "from an EMPTY stack is the opposite problem (underflow). HEADS UP: a plain Python list has "
      "no fixed capacity, so the demo adds one to show the idea. Python's own call stack does "
      "overflow, though - that is the RecursionError you get from runaway recursion.",
      code(r'''
        class Stack:
            def __init__(self, capacity):
                self.items = []
                self.capacity = capacity

            def push(self, item):
                if len(self.items) >= self.capacity:
                    raise OverflowError("stack overflow: the stack is already full")
                self.items.append(item)

        s = Stack(2)
        s.push("a")
        s.push("b")
        s.push("c")       # one more than it can hold
      '''), demo=True),

    Q("Final 1", 19, "What is the result of performing the following stack operations starting with an "
                     "empty stack:\npush(1), push(2), pop(), push(3), peek()?",
      ["3", "Error", "2", "None", "Stack is empty", "1"],
      "3",
      "push(1) -> [1].  push(2) -> [1, 2].  pop() removes the top (2) -> [1].  push(3) -> [1, 3].  "
      "peek() looks at the top WITHOUT removing it: 3.",
      code(r'''
        stack = []
        stack.append(1)       # push(1)
        stack.append(2)       # push(2)
        stack.pop()           # pop()   removes the top item (2)
        stack.append(3)       # push(3)
        print(stack[-1])      # peek()  look at the top without removing it
        print(stack)
      '''), demo=True),

    Q("Final 1", 20, "In binary search, what does the variable low represent?",
      ["The number of elements in the list", "The lowest index of the search range",
       "The value at the middle index", "The highest index of the search range", "The middle index",
       "The target value"],
      "The lowest index of the search range",
      "Binary search keeps a shrinking window of INDEXES that could still hold the target: low is "
      "its left (lowest) edge, high its right edge, and mid is the middle index that gets checked.",
      code(r'''
        data = [3, 8, 15, 21, 34, 55, 89]
        target = 55
        low = 0                     # lowest index still in play
        high = len(data) - 1        # highest index still in play
        while low <= high:
            mid = (low + high) // 2
            print(f"low={low} high={high} mid={mid} -> looking at {data[mid]}")
            if data[mid] == target:
                print("found at index", mid)
                break
            elif data[mid] < target:
                low = mid + 1       # the target must be to the right
            else:
                high = mid - 1      # the target must be to the left
      '''), demo=True),

    Q("Final 1", 21, "Which of the following is a potential issue when computing mid = (low + high) // 2 "
                     "for very large lists?",
      ["Floating point error", "Syntax error", "Logic error", "No issues with this approach",
       "Integer overflow", "Division by zero"],
      "Integer overflow",
      "In languages with fixed-size integers (C, Java), low + high can go past the largest int for a "
      "huge list and wrap around to a wrong, negative number - integer overflow. That is the expected "
      "answer. HEADS UP: Python integers grow as large as they need to, so in real Python "
      "(low + high) // 2 cannot overflow - strictly speaking 'No issues with this approach' is true "
      "for Python (the demo shows it). Answer what the course expects: Integer overflow.",
      code(r'''
        low = 2_000_000_000
        high = 2_100_000_000
        print(low + high)                 # too big for a 32-bit int in C or Java...
        print((low + high) // 2)          # ...but Python's ints never overflow
        print(low + (high - low) // 2)    # the "safe" formula lands on the same middle
      '''), demo=True),

    Q("Final 1", 22, "How can integer overflow be avoided when calculating the middle index in binary search?",
      ["Use mid = low - high", "Use mid = low + (high - low) // 2", "Use mid = high - low",
       "Use floating point division", "Use mid = (low + high) * 2", "Use mid = (low + high) % 2"],
      "Use mid = low + (high - low) // 2",
      "high - low is never bigger than high, so nothing can overflow - and adding half of that gap "
      "to low lands on exactly the same middle index as (low + high) // 2. (Same heads-up as "
      "question 21: Python itself doesn't need this, but it is the standard fix.)",
      code(r'''
        low, high = 10, 20
        print((low + high) // 2)
        print(low + (high - low) // 2)
        for low, high in [(0, 9), (4, 7), (5, 5)]:
            print(low, high, (low + high) // 2 == low + (high - low) // 2)
      '''), demo=True),

    Q("Final 1", 23, "In bubble sort, how many passes are needed to guarantee the list is sorted?",
      ["n/2", "n - 1", "2n", "log n", "n²", "1"],
      "n - 1",
      "Each pass bubbles the largest remaining value into its final place. After n - 1 passes, "
      "n - 1 values are placed - and the one left over must be in the right spot too. (A list that "
      "is nearly sorted may finish sooner, but n - 1 is what GUARANTEES it.)",
      code(r'''
        data = [4, 3, 2, 1]             # worst case: completely backwards, n = 4
        n = len(data)
        for p in range(n - 1):          # n - 1 passes
            for j in range(n - 1 - p):
                if data[j] > data[j + 1]:
                    data[j], data[j + 1] = data[j + 1], data[j]
            print(f"after pass {p + 1}: {data}")
      '''), demo=True),

    Q("Final 1", 24, "What will be the output of this recursive function call factorial(4)?",
      ["16", "1", "4", "10", "24", "0"],
      "24",
      "factorial(4) = 4 * factorial(3) = 4 * 3 * factorial(2) = ... = 4 * 3 * 2 * 1 * factorial(0), "
      "and factorial(0) is the base case that returns 1. So 4 * 3 * 2 * 1 * 1 = 24. (Dev Mode shows "
      "the calls stacking up and then returning one by one.)",
      code(r'''
        def factorial(n):
            if n == 0:
                return 1
            else:
                return n * factorial(n-1)

        print(factorial(4))
      ''')),

    Q("Final 1", 25, "Which of the following situations might cause a recursive function to run infinitely?",
      ["Having a base case", "Using a return statement", "No base case or unreachable base case",
       "Passing zero as argument", "Using global variables", "Using iterative loops inside the function"],
      "No base case or unreachable base case",
      "Recursion only stops when a call reaches the base case. With no base case - or one the calls "
      "step right over - nothing ever says stop... until Python gives up with RecursionError (about "
      "1000 calls deep). In the demo, 3 -> 1 -> -1 -> -3 skips straight past the n == 0 check.",
      code(r'''
        def countdown(n):
            if n == 0:             # there IS a base case...
                return
            print(n)
            countdown(n - 2)       # ...but 3 -> 1 -> -1 -> -3 never lands on 0

        countdown(3)
      '''), demo=True),

    Q("Final 1", 26, "What is the main disadvantage of the greedy algorithm for the coin change problem?",
      ["It cannot handle more than 3 coins", "It uses too much memory",
       "It does not always produce an optimal solution for arbitrary coin denominations",
       "It is difficult to implement", "It only works for prime coin denominations", "It is too slow"],
      "It does not always produce an optimal solution for arbitrary coin denominations",
      "Greedy always grabs the biggest coin that still fits. With US coins that happens to give the "
      "fewest coins, but not with every set of coins: for 6 using coins 4, 3 and 1 it picks "
      "4 + 1 + 1 (three coins) and misses 3 + 3 (two coins). It is fast, simple and light on "
      "memory - just not always optimal.",
      code(r'''
        def greedy_change(amount, coins):
            result = []
            for coin in coins:
                while amount >= coin:
                    amount -= coin
                    result.append(coin)
            return result

        print(greedy_change(6, [4, 3, 1]))          # greedy grabs the 4 first: 3 coins
        print([3, 3], "<- but two 3s also make 6")  # the best answer uses only 2 coins
        print(greedy_change(47, [25, 10, 5, 1]))    # with US coins greedy happens to be optimal
      '''), demo=True),
]

# ---------------------------------------------------------------------------
# FINAL EXAM PRACTICE 2
# ---------------------------------------------------------------------------
FINAL2 = [
    Q("Final 2", 1, "What will this code print?",
      ["meow", "Error", "animal", "buddy", "bark"],
      "meow",
      "cat = dog does NOT copy the object - it gives the SAME object a second name. Changing it "
      "through cat is therefore visible through dog too. (For a separate animal you would have to "
      "call Animal(...) again.)",
      code(r'''
        class Animal:
            def __init__(self, name):
                self.name = name
                self.sound = "bark"

        dog = Animal("Buddy")
        cat = dog
        cat.sound = "meow"
        print(dog.sound)
      ''')),

    Q("Final 2", 2, "Which statement about constructors in Python is true?",
      ["It cannot contain parameters", "You must call __init__ manually after creating an object",
       "__init__ must always return a value",
       "A class can have multiple __init__ methods if they have different parameters",
       "__init__ is automatically called when an object is created"],
      "__init__ is automatically called when an object is created",
      "__init__ is the constructor: Python calls it by itself the moment you write ClassName(...). "
      "It can take parameters, and it must NOT return a value. HEADS UP on the 'multiple __init__' "
      "choice: Python has no method overloading - if a class defines __init__ twice, the second "
      "one simply replaces the first.",
      code(r'''
        class Robot:
            def __init__(self, name):
                print("__init__ is running for", name)
                self.name = name

        r = Robot("R2")        # creating the object calls __init__ automatically
        print(r.name)
      '''), demo=True),

    Q("Final 2", 3, "What will this code output?",
      ["Error", "<__main__.Laptop object at ...>", "Laptop brand: Dell", "Dell", "Laptop"],
      "Laptop brand: Dell",
      "print() needs text, so it calls the object's __str__ method and prints whatever that "
      "returns. Without a __str__ you would get the default <__main__.Laptop object at 0x...>.",
      code(r'''
        class Laptop:
            def __init__(self, brand):
                self.brand = brand

            def __str__(self):
                return f"Laptop brand: {self.brand}"

        l = Laptop("Dell")
        print(l)
      ''')),

    Q("Final 2", 4, "Why is the self parameter required in class methods?",
      ["It refers to the class itself", "It allows access to global variables",
       "It indicates inheritance", "It runs static methods", "It refers to the current object instance"],
      "It refers to the current object instance",
      "A method's code is shared by every object of the class, so it has to be told WHICH object it "
      "is working on. That is self: calling a.add() passes a in as self, so self.count means "
      "a's count.",
      code(r'''
        class Counter:
            def __init__(self):
                self.count = 0

            def add(self):
                self.count += 1       # self = the object the method was called on

        a = Counter()
        b = Counter()
        a.add()
        a.add()
        b.add()
        print(a.count, b.count)
      '''), demo=True),

    Q("Final 2", 5, "What will this code output?",
      ["6 4", "4 6", "Error", "6 6", "4 4"],
      "6 6",
      "wheels lives on the CLASS, not on c1 or c2 (the only attribute they own is color). "
      "c1.wheels finds nothing on the object itself, so Python looks on the class - and the class "
      "now says 6. Changing a class variable through the class changes it for every object.",
      code(r'''
        class Car:
            wheels = 4
            def __init__(self, color):
                self.color = color

        c1 = Car("Red")
        c2 = Car("Blue")
        Car.wheels = 6
        print(c1.wheels, c2.wheels)
      ''')),

    Q("Final 2", 6, "Which of the following best describes class variables?",
      ["They are unique to each instance", "They cannot be accessed using the class name",
       "They must be declared inside __init__", "They are shared among all instances of a class",
       "They are only used for inheritance"],
      "They are shared among all instances of a class",
      "A class variable is defined in the class body (not inside __init__) and stored once, on the "
      "class. Every object shares that one value, and it can be read through the class name too. "
      "Variables that are unique to each object are INSTANCE variables (self.name = ...).",
      code(r'''
        class Student:
            school = "U of U"             # shared by every Student

            def __init__(self, name):
                self.name = name          # unique to each Student

        s1 = Student("Ana")
        s2 = Student("Ben")
        print(s1.school, s2.school)
        Student.school = "Utah"
        print(s1.school, s2.school)
        print(s1.name, s2.name)
      '''), demo=True),

    Q("Final 2", 7, "What will this code output?",
      ["Error", "super().greet()", "Hello, World!", "World!", "Hello"],
      "Hello, World!",
      "c is a Child, so c.greet() runs Child.greet. super().greet() calls the PARENT's greet "
      "(which returns 'Hello'), and ', World!' is added to that.",
      code(r'''
        class Parent:
            def greet(self):
                return "Hello"

        class Child(Parent):
            def greet(self):
                return super().greet() + ", World!"

        c = Child()
        print(c.greet())
      ''')),

    Q("Final 2", 8, "Why would you use a @classmethod?",
      ["To define a method that acts only on a single instance",
       "To work with class-level data shared by all instances", "To make the method private",
       "To replace __init__", "To restrict access to private attributes"],
      "To work with class-level data shared by all instances",
      "A classmethod receives the class (cls) instead of one object (self), so it is the natural "
      "tool for data that belongs to the whole class - counters, settings, or building objects in "
      "another way.",
      code(r'''
        class Pizza:
            sold = 0                       # class-level data

            def __init__(self):
                Pizza.sold += 1

            @classmethod
            def total_sold(cls):           # receives the CLASS, not one pizza
                return cls.sold

        Pizza()
        Pizza()
        Pizza()
        print(Pizza.total_sold())
      '''), demo=True),

    Q("Final 2", 9, "What will this code output?",
      ["0", "1", "count", "2", "Error"],
      "2",
      "count is a class variable. Every time an object is created, __init__ runs "
      "Counter.count += 1 on the CLASS. Two objects were created, so it is 2.",
      code(r'''
        class Counter:
            count = 0
            def __init__(self):
                Counter.count += 1

        a = Counter()
        b = Counter()
        print(Counter.count)
      ''')),

    Q("Final 2", 10, "Which statement about static methods is true?",
      ["They require a return value", "They are private by default", "They automatically receive self",
       "They do not access instance or class data directly", "They always modify class variables"],
      "They do not access instance or class data directly",
      "A static method receives neither self nor cls, so it has no automatic way to reach an "
      "object's data or the class's data. It is simply a helper function kept inside the class "
      "because it belongs with it.",
      code(r'''
        class MathTools:
            @staticmethod
            def add(a, b):          # no self, no cls: just a function living in the class
                return a + b

        print(MathTools.add(2, 3))
        print(MathTools().add(10, 5))
      '''), demo=True),

    Q("Final 2", 11, "What will the output be?",
      ["Cannot divide by zero", "0", "End", "Error", "None"],
      "End",
      "b is 0, so a / b raises ZeroDivisionError and the except block gets ready to return "
      "'Cannot divide by zero'. But finally ALWAYS runs before the function really leaves - and a "
      "return inside finally replaces any return that was waiting. So the function hands back "
      "'End'. (This is exactly why returning from finally is considered a bad habit.)",
      code(r'''
        def divide(a, b):
            try:
                return a / b
            except ZeroDivisionError:
                return "Cannot divide by zero"
            finally:
                return "End"
        print(divide(10, 0))
      ''')),

    Q("Final 2", 12, "In Python exception handling, what is the purpose of finally?",
      ["It catches unhandled exceptions", "It stops program execution",
       "It always executes whether or not an exception occurs", "It defines custom error messages",
       "It runs only when no exception occurs"],
      "It always executes whether or not an exception occurs",
      "finally is for clean-up that must happen no matter what (closing a file, releasing a "
      "connection). It runs after the try finishes normally AND after an exception. The block that "
      "runs only when there was no exception is else.",
      code(r'''
        def test(x):
            try:
                print("try:", 10 / x)
            except ZeroDivisionError:
                print("except: cannot divide by zero")
            finally:
                print("finally: runs either way")

        test(2)
        test(0)
      '''), demo=True),

    Q("Final 2", 13, "What will the output be?",
      ["All good", "ValueError caught", "10", "None", "Error"],
      "ValueError caught",
      "int(\"ten\") can't be converted, so it raises ValueError and the except block runs. The "
      "else block only runs when the try block finished with NO exception.",
      code(r'''
        try:
            num = int("ten")
        except ValueError:
            print("ValueError caught")
        else:
            print("All good")
      ''')),

    Q("Final 2", 14, "What will this function print?",
      ["Error", "3 2", "Infinite loop", "1 2 3", "3 2 1"],
      "3 2 1",
      "count(3) prints 3 and calls count(2), which prints 2 and calls count(1), which prints 1 and "
      "calls count(0) - the base case, which just returns. HEADS UP: print() puts each number on "
      "its own line (3, 2, 1 going down the screen); the quiz writes that as '3 2 1'.",
      code(r'''
        def count(n):
            if n == 0:
                return
            print(n)
            count(n-1)

        count(3)
      ''')),

    Q("Final 2", 15, "What is the main difference between a stack and a queue?",
      ["A stack stores unique elements", "A queue is LIFO; a stack is FIFO",
       "A stack is LIFO; a queue is FIFO", "A queue uses recursion", "Both are FIFO structures"],
      "A stack is LIFO; a queue is FIFO",
      "Stack = Last In, First Out, like a pile of plates: you take the one on top. Queue = First "
      "In, First Out, like a checkout line: whoever arrived first is served first.",
      code(r'''
        from collections import deque

        stack = [1, 2, 3]
        queue = deque([1, 2, 3])
        print("the stack gives back:", stack.pop())        # LIFO: the LAST one in
        print("the queue gives back:", queue.popleft())    # FIFO: the FIRST one in
      '''), demo=True),

    Q("Final 2", 16, "What will this code print?",
      ["['B']", "[]", "['A']", "['A', 'B']", "Error"],
      "['A']",
      "append adds to the end of the list (the top of the stack) and pop() removes the LAST item "
      "added. A goes on, B goes on, pop takes B off - leaving ['A']. (stack.pop() on a line by "
      "itself doesn't print anything.)",
      code(r'''
        stack = []
        stack.append("A")
        stack.append("B")
        stack.pop()
        print(stack)
      ''')),

    Q("Final 2", 17, "Which of these is the correct way to create a class-level exception?",
      ["class MyError: pass", "def MyError(Exception): pass", "class MyError(Exception): pass",
       "raise MyError", "MyError = Exception()"],
      "class MyError(Exception): pass",
      "A custom exception is a CLASS that inherits from Exception. Without (Exception) it is just "
      "an ordinary class that can't be raised; def would make a function; and raise MyError USES "
      "an exception rather than creating one.",
      code(r'''
        class MyError(Exception):
            pass

        try:
            raise MyError("something specific went wrong")
        except MyError as e:
            print("Caught MyError:", e)
        print(issubclass(MyError, Exception))
      '''), demo=True),

    Q("Final 2", 18, "What is printed by this code?",
      ["Error", "None", "salary", "Private variable inaccessible", "5000"],
      "5000",
      "Inside the class, self.__salary is stored under the mangled name _Employee__salary. Using "
      "that full name from outside reaches it, so 5000 is printed. (e.__salary would raise "
      "AttributeError.)",
      code(r'''
        class Employee:
            def __init__(self, name, salary):
                self.__salary = salary
                self.name = name

        e = Employee("Alex", 5000)
        print(e._Employee__salary)
      ''')),

    Q("Final 2", 19, "Why is double underscore (__var) used in Python classes?",
      ["To enable name mangling for pseudo-private attributes", "To define magic methods",
       "To declare global variables", "To create constants", "To hide variables from IDEs"],
      "To enable name mangling for pseudo-private attributes",
      "Two LEADING underscores trigger name mangling: __var is quietly renamed to _ClassName__var. "
      "That protects it from accidental use outside the class (or from being overwritten by a "
      "subclass) - 'pseudo-private', because the mangled name still works. Magic methods are "
      "different: they have double underscores on BOTH sides, like __init__.",
      code(r'''
        class Account:
            def __init__(self):
                self.__pin = 1234         # Python renames this to _Account__pin

        a = Account()
        print(vars(a))
        try:
            print(a.__pin)
        except AttributeError as e:
            print("AttributeError:", e)
      '''), demo=True),

    Q("Final 2", 20, "What is the output of the code?",
      ["False", "12", "24", "True", "None"],
      "True",
      "r1 == r2 calls r1.__eq__(r2), and that method compares the AREAS: 2 * 6 = 12 and "
      "3 * 4 = 12. They match, so it returns True - even though the sides are different. Without "
      "__eq__, == would only be True for the very same object.",
      code(r'''
        class Rectangle:
            def __init__(self, w, h):
                self.w = w
                self.h = h

            def __eq__(self, other):
                return self.w * self.h == other.w * other.h

        r1 = Rectangle(2, 6)
        r2 = Rectangle(3, 4)
        print(r1 == r2)
      ''')),

    Q("Final 2", 21, "Which best describes recursion?",
      ["A function that modifies global variables", "A method that creates objects",
       "A loop inside a class", "A function that calls itself until a base condition is met",
       "A function that repeats forever"],
      "A function that calls itself until a base condition is met",
      "A recursive function solves a problem by calling ITSELF on a smaller version of it, and "
      "stops when it reaches the base condition. Without that stopping point it would not be "
      "useful recursion - just a crash waiting to happen.",
      code(r'''
        def countdown(n):
            if n == 0:               # the base condition: stop here
                print("Liftoff!")
                return
            print(n)
            countdown(n - 1)         # the function calls ITSELF on a smaller problem

        countdown(3)
      '''), demo=True),

    Q("Final 2", 22, "What will this code output?",
      ["0", "9", "Error", "6", "3"],
      "6",
      "mystery(3) = 3 + mystery(2) = 3 + 2 + mystery(1) = 3 + 2 + 1 + mystery(0), and mystery(0) "
      "is the base case that returns 0. So 3 + 2 + 1 + 0 = 6.",
      code(r'''
        def mystery(x):
            if x == 0:
                return 0
            return x + mystery(x - 1)

        print(mystery(3))
      ''')),

    Q("Final 2", 23, "What will the code print?",
      ["Error", "[3, 1, 2]", "[2, 3, 1]", "[1, 2, 3]", "6"],
      "[1, 2, 3]",
      "Bubble sort keeps swapping neighbours that are in the wrong order. [3, 1, 2]: 3 > 1, swap "
      "-> [1, 3, 2]; 3 > 2, swap -> [1, 2, 3]. The later passes find nothing left to swap.",
      code(r'''
        def bubble_sort(data):
            for i in range(len(data)):
                for j in range(len(data)-i-1):
                    if data[j] > data[j+1]:
                        data[j], data[j+1] = data[j+1], data[j]
            return data

        print(bubble_sort([3,1,2]))
      ''')),

    Q("Final 2", 24, "What is the key requirement for binary search to work correctly?",
      ["The list must be sorted", "Large dataset size", "A recursive function",
       "Randomized input data", "Only integers allowed"],
      "The list must be sorted",
      "Binary search looks at the middle item and throws away the half that can't contain the "
      "target. That reasoning is only valid when the list is in order. On an unsorted list it can "
      "walk right past a value that IS there (the demo's second call). It works with a loop or "
      "with recursion, on any size, and on anything that can be compared (not just integers).",
      code(r'''
        def binary_search(data, target):
            low, high = 0, len(data) - 1
            while low <= high:
                mid = (low + high) // 2
                if data[mid] == target:
                    return mid
                elif data[mid] < target:
                    low = mid + 1
                else:
                    high = mid - 1
            return -1

        print(binary_search([1, 3, 5, 7, 9], 7))     # sorted: found at index 3
        print(binary_search([9, 7, 1, 3, 5], 7))     # NOT sorted: 7 is there, but it is missed
      '''), demo=True),

    Q("Final 2", 25, "Which statement about hashing is correct?",
      ["Hashing can be reversed easily", "Different inputs always yield the same hash",
       "A hash function always returns the same output for the same input",
       "It is used only in encryption", "Hashing changes variable names"],
      "A hash function always returns the same output for the same input",
      "A hash function is deterministic: the same input always gives the same output. It is "
      "one-way (not easily reversed), and different inputs are supposed to give DIFFERENT hashes. "
      "HEADS UP: that is always true for hashlib (sha256 and friends). Python's built-in hash() "
      "of a string is only consistent within one run of a program - it is re-seeded each run.",
      code(r'''
        import hashlib

        a = hashlib.sha256("hello".encode()).hexdigest()
        b = hashlib.sha256("hello".encode()).hexdigest()
        c = hashlib.sha256("hellp".encode()).hexdigest()
        print(a[:16])
        print(b[:16])
        print(c[:16])
        print(a == b, a == c)
      '''), demo=True),

    Q("Final 2", 26, "What will this code output?",
      ["1 4 5", "1 3 4 5", "1 3 5", "1 2 3 4 5", "ValueError"],
      "1 3 5",
      "print(1) runs. raise ValueError jumps straight to the except block, so print(2) is skipped "
      "and 3 is printed. else runs only when NO exception happened, so 4 is skipped. finally "
      "always runs: 5. (Each number is printed on its own line.)",
      code(r'''
        try:
            print(1)
            raise ValueError
            print(2)
        except:
            print(3)
        else:
            print(4)
        finally:
            print(5)
      ''')),

    Q("Final 2", 27, "Which code will cause no error?",
      ['int("10")', '5 + "5"', "[1,2][5]", "print(1/0)", 'int("abc")'],
      'int("10")',
      'int("10") converts cleanly to 10. The others all fail: 5 + "5" is a TypeError (int + str), '
      '[1,2][5] is an IndexError (there is no position 5), 1/0 is a ZeroDivisionError, and '
      'int("abc") is a ValueError.',
      code(r'''
        print(int("10"))

        try:
            5 + "5"
        except TypeError:
            print('5 + "5"     -> TypeError')
        try:
            [1, 2][5]
        except IndexError:
            print("[1,2][5]    -> IndexError")
        try:
            print(1 / 0)
        except ZeroDivisionError:
            print("print(1/0)  -> ZeroDivisionError")
        try:
            int("abc")
        except ValueError:
            print('int("abc")  -> ValueError')
      '''), demo=True),

    Q("Final 2", 28, "What will this code output?",
      ["[47]", "[25,20,2]", "[25,10,5,5,1,1]", "Error", "[25,10,10,1,1]"],
      "[25,10,10,1,1]",
      "Greedy takes the largest coin that still fits, again and again: 47 -> 25 (22 left) -> 10 "
      "(12 left) -> 10 (2 left) -> 5 doesn't fit -> 1 (1 left) -> 1 (0 left). HEADS UP: real "
      "Python prints a list with spaces after the commas - [25, 10, 10, 1, 1]. The quiz choice "
      "just leaves the spaces out.",
      code(r'''
        def greedy_change(amount, coins):
            result = []
            for coin in coins:
                while amount >= coin:
                    amount -= coin
                    result.append(coin)
            return result

        print(greedy_change(47, [25,10,5,1]))
      ''')),

    Q("Final 2", 29, "What does this hashing code print?",
      ['A 6-character hex string like "a7b3f1"', "Error", "Encrypted string with Fernet", "python",
       "None"],
      'A 6-character hex string like "a7b3f1"',
      "sha256(...).hexdigest() gives 64 hexadecimal characters, and [:6] keeps the first six. It "
      "is a hash, not encryption, and it looks nothing like the word 'python'. For this exact text "
      "the real output is 11a4a6 - the 'a7b3f1' in the answer is only an example of what such a "
      "string looks like.",
      code(r'''
        import hashlib
        text = "python"
        print(hashlib.sha256(text.encode()).hexdigest()[:6])
      ''')),

    Q("Final 2", 30, "What will this code output?",
      ["Logical error, no output", "Infinite print loop forever", "RecursionError after many calls",
       "Stack overflow immediately", "Prints 1 and stops"],
      "RecursionError after many calls",
      "There is no base case, so loop keeps calling itself: 1, 2, 3, ... Python allows roughly "
      "1000 calls nested inside each other and then stops the program with RecursionError. So it "
      "is not forever and not immediate - plenty gets printed first. (Dev Mode records the first "
      "2000 steps and then shows how it ends.)",
      code(r'''
        def loop(n):
            print(n)
            loop(n+1)

        loop(1)
      ''')),

    Q("Final 2", 31, "If a subclass defines its own __init__ without calling super().__init__(), what happens?",
      ["Causes import error", "The child loses access to attributes",
       "The parent class __init__ will not execute unless explicitly called",
       "The parent class __init__ still runs automatically", "The subclass fails to initialize"],
      "The parent class __init__ will not execute unless explicitly called",
      "Defining __init__ in the child REPLACES the parent's. Python runs only the child's version, "
      "so whatever the parent's __init__ would have set up is simply missing unless the child "
      "calls super().__init__() itself. The child still inherits the parent's methods.",
      code(r'''
        class Parent:
            def __init__(self):
                print("Parent __init__ ran")
                self.money = 100

        class Child(Parent):
            def __init__(self):
                print("Child __init__ ran")      # no super().__init__() here

        c = Child()
        print(hasattr(c, "money"))
      '''), demo=True),

    Q("Final 2", 32, "In Python, what is the best description of @staticmethod?",
      ["It is bound to a class but doesn't access instance or class data",
       "It requires an object to be called", "It automatically modifies instance variables",
       "It must be called using super()", "It returns the same value always"],
      "It is bound to a class but doesn't access instance or class data",
      "A static method lives inside the class (you call it as ClassName.method()), but it gets no "
      "self and no cls - so it doesn't touch the object's data or the class's data. It can be "
      "called on the class directly; no object is needed.",
      code(r'''
        class Temperature:
            @staticmethod
            def to_f(c):                    # no self, no cls
                return c * 9 / 5 + 32

        print(Temperature.to_f(100))        # called on the class
        print(Temperature().to_f(0))        # works on an object too
      '''), demo=True),

    Q("Final 2", 33, "What will this code print?",
      ["b'hello'", "Key", "hello", "None", "Encrypted string"],
      "hello",
      "Fernet is symmetric encryption: the same key locks and unlocks. encrypt() turns b\"hello\" "
      "into a scrambled token, decrypt() with the same key gives back the bytes b'hello', and "
      ".decode() turns those bytes into the plain string hello (no b'...'). Unlike hashing, "
      "encryption is reversible. (If the cryptography package isn't installed, this tool uses a "
      "small stand-in that behaves the same way for this question.)",
      code(r'''
        from cryptography.fernet import Fernet

        key = Fernet.generate_key()
        f = Fernet(key)
        token = f.encrypt(b"hello")
        print(f.decrypt(token).decode())
      ''')),

    Q("Final 2", 34, "What will this code print?",
      ["1000", "500", "Error", "None", "1500"],
      "1500",
      "balance is a class variable, and deposit changes it ON THE CLASS "
      "(BankAccount.balance += amount). There is only one shared balance, so a deposit made "
      "through a2 shows up when a1 looks: 1000 + 500 = 1500. (For a balance per account it would "
      "have to be self.balance, set in __init__.)",
      code(r'''
        class BankAccount:
            balance = 1000
            def __init__(self, owner):
                self.owner = owner

            def deposit(self, amount):
                BankAccount.balance += amount

        a1 = BankAccount("Alex")
        a2 = BankAccount("Jordan")
        a2.deposit(500)
        print(a1.balance)
      ''')),

    Q("Final 2", 35, "When designing a secure system, why is hashing preferred over encryption for "
                     "storing passwords?",
      ["Hashing automatically hides all system errors during authentication",
       "Encryption produces shorter outputs and is faster than hashing",
       "Hashing allows passwords to be easily recovered later if needed",
       "Encryption is slower but more random than hashing",
       "Hashing is one-way and prevents the original password from being revealed, unlike "
       "reversible encryption"],
      "Hashing is one-way and prevents the original password from being revealed, unlike "
      "reversible encryption",
      "A hash can't be turned back into the password, so even someone who steals the database "
      "doesn't get the passwords. To log in, the site hashes what you typed and compares the two "
      "hashes. Encryption is reversible: whoever gets the key gets every password. (Real systems "
      "also add a random 'salt' and use deliberately slow hashes such as bcrypt.)",
      code(r'''
        import hashlib

        stored = hashlib.sha256("hunter2".encode()).hexdigest()    # what the site saves
        print(stored[:20] + "...")

        attempt = "hunter2"
        print(hashlib.sha256(attempt.encode()).hexdigest() == stored)   # login: hash again, compare
        attempt = "letmein"
        print(hashlib.sha256(attempt.encode()).hexdigest() == stored)
      '''), demo=True),
]

# ---------------------------------------------------------------------------
# FINAL BONUS QUESTIONS (written to stretch the final's topics a bit further)
# ---------------------------------------------------------------------------
FINAL_BONUS = [
    Q("Final Bonus", 1, "What does this print?",
      ["5 2", "2 2", "5 5", "5 0", "0 2", "Error"],
      "5 2",
      "a.tricks = 5 does NOT change the class variable - it creates a brand-new attribute on the "
      "object a, which now hides the class's value for a only. Dog.tricks = 2 changes the class "
      "variable, and b (which has no tricks of its own) sees that. So: a's own 5, then the class's 2.",
      code(r'''
        class Dog:
            tricks = 0

        a = Dog()
        b = Dog()
        a.tricks = 5
        Dog.tricks = 2
        print(a.tricks, b.tricks)
      ''')),

    Q("Final Bonus", 2, "What does this print?",
      ["1 1", "2 2", "2 1", "1 2", "0 0", "Error"],
      "2 2",
      "members is ONE list, stored on the class. self.members.append(...) doesn't assign anything "
      "to self - it finds the class's list and changes it in place. Both objects are looking at "
      "that same list, so both see 2 names. (A list per team needs self.members = [] in __init__.)",
      code(r'''
        class Team:
            members = []

            def add(self, name):
                self.members.append(name)

        x = Team()
        y = Team()
        x.add("Ana")
        y.add("Bo")
        print(len(x.members), len(y.members))
      ''')),

    Q("Final Bonus", 3, "What does this print?",
      ["2 0 0", "2 2 2", "2 0 2", "1 0 0", "2 2 0", "Error"],
      "2 0 0",
      "self.count += 1 means self.count = self.count + 1. The READ finds the class's 0, but the "
      "ASSIGNMENT always stores on the object - so a gets its own count (1, then 2) and the class "
      "variable is never touched. b has no count of its own and still sees the class's 0. To "
      "count on the class you must write Counter.count += 1.",
      code(r'''
        class Counter:
            count = 0

            def bump(self):
                self.count += 1

        a = Counter()
        a.bump()
        a.bump()
        b = Counter()
        print(a.count, b.count, Counter.count)
      ''')),

    Q("Final Bonus", 4, "What does this print?",
      ["CBA", "ABC", "C", "CA", "CB", "Error"],
      "CBA",
      "C().who() runs C.who: 'C' + super().who(). super() from C means B, whose who() is "
      "'B' + super().who(), and super() from B means A, which returns 'A'. Unwinding: "
      "'B' + 'A' = 'BA', then 'C' + 'BA' = 'CBA'.",
      code(r'''
        class A:
            def who(self):
                return "A"

        class B(A):
            def who(self):
                return "B" + super().who()

        class C(B):
            def who(self):
                return "C" + super().who()

        print(C().who())
      ''')),

    Q("Final Bonus", 5, "What happens when this runs?",
      ["It prints 2 and then crashes with an AttributeError", "It prints 2 and then 4",
       "It prints 4 and then 2", "It prints 2 and then None",
       "It crashes with an AttributeError before printing anything", "It prints 2 and then 0"],
      "It prints 2 and then crashes with an AttributeError",
      "Bird defines its own __init__, which REPLACES Animal's - and it never calls "
      "super().__init__(). So self.legs = 4 never runs: the bird has wings but no legs attribute. "
      "b.wings prints 2, then b.legs raises AttributeError.",
      code(r'''
        class Animal:
            def __init__(self):
                self.legs = 4

        class Bird(Animal):
            def __init__(self):
                self.wings = 2

        b = Bird()
        print(b.wings)
        print(b.legs)
      ''')),

    Q("Final Bonus", 6, "What does this print?",
      ["Area is 9", "Area is 0", "Area is 6", "Error", "Area is None", "Area is self.area()"],
      "Area is 9",
      "describe() is inherited from Shape, but self is a Square. self.area() looks for area "
      "starting at the object's OWN class, so it finds Square.area (3 ** 2 = 9), not Shape's. "
      "The parent's code ends up calling the child's override - that is polymorphism.",
      code(r'''
        class Shape:
            def area(self):
                return 0

            def describe(self):
                return f"Area is {self.area()}"

        class Square(Shape):
            def __init__(self, side):
                self.side = side

            def area(self):
                return self.side ** 2

        print(Square(3).describe())
      ''')),

    Q("Final Bonus", 7, "What does this print?",
      ["Rae True False", "Rae True True", "Rae False False", "Error: Student has no attribute name",
       "IS True False", "Rae False True"],
      "Rae True False",
      "super().__init__(name) runs Person's __init__ on the same object, so s.name exists. "
      "isinstance(s, Person) is True because a Student IS a Person (inheritance counts). But "
      "type(s) is exactly Student, so type(s) == Person is False.",
      code(r'''
        class Person:
            def __init__(self, name):
                self.name = name

        class Student(Person):
            def __init__(self, name, major):
                super().__init__(name)
                self.major = major

        s = Student("Rae", "IS")
        print(s.name, isinstance(s, Person), type(s) == Person)
      ''')),

    Q("Final Bonus", 8, "What does this print?",
      ["65", "40", "95", "70", "Error", "None"],
      "65",
      "Every assignment to t.temp goes through the setter, which only accepts 50 to 90. 95 is "
      "rejected (still 70), 65 is accepted, 40 is rejected (still 65). A rejected value isn't an "
      "error here - the setter just quietly ignores it.",
      code(r'''
        class Thermostat:
            def __init__(self):
                self._temp = 70

            @property
            def temp(self):
                return self._temp

            @temp.setter
            def temp(self, value):
                if 50 <= value <= 90:
                    self._temp = value

        t = Thermostat()
        t.temp = 95
        t.temp = 65
        t.temp = 40
        print(t.temp)
      ''')),

    Q("Final Bonus", 9, "What happens when this runs?",
      ["It prints 12 and then crashes with an AttributeError", "It prints 12 and then 50",
       "It prints 12 twice", "It crashes before printing anything", "It prints 50 twice",
       "It prints <property object> and then 50"],
      "It prints 12 and then crashes with an AttributeError",
      "area is a property with only a getter. Reading c.area runs it (3 * 2 ** 2 = 12 - the power "
      "happens first). Assigning c.area = 50 needs a setter, and there isn't one, so Python raises "
      "AttributeError. A property without a setter is read-only.",
      code(r'''
        class Circle:
            def __init__(self, r):
                self._r = r

            @property
            def area(self):
                return 3 * self._r ** 2

        c = Circle(2)
        print(c.area)
        c.area = 50
        print(c.area)
      ''')),

    Q("Final Bonus", 10, "What does this print?",
      ["1234 9999", "9999 9999", "1234 1234", "AttributeError", "9999 1234", "None 9999"],
      "1234 9999",
      "Inside the class, self.__code is really stored as _Vault__code. Outside the class nothing "
      "is renamed, so v.__code = 9999 creates a NEW, unrelated attribute literally called __code. "
      "check() still reads the mangled one (1234), and v.__code reads the new one (9999). Dev Mode "
      "shows both attributes sitting side by side on the object.",
      code(r'''
        class Vault:
            def __init__(self):
                self.__code = 1234

            def check(self):
                return self.__code

        v = Vault()
        v.__code = 9999
        print(v.check(), v.__code)
      ''')),

    Q("Final Bonus", 11, "What does this print?",
      ["Guest 2 Be nice", "Guest 1 Be nice", "Kim 2 Be nice", "Error: rules() takes 0 arguments",
       "Guest 2 None", "cls 2 Be nice"],
      "Guest 2 Be nice",
      "Player.guest() is a classmethod: cls is Player, so cls(\"Guest\") builds a normal Player - "
      "and __init__ runs for it too, making count 2. rules() is a staticmethod, so calling it on "
      "an object (p.rules()) is fine: no self is passed in.",
      code(r'''
        class Player:
            count = 0

            def __init__(self, name):
                self.name = name
                Player.count += 1

            @classmethod
            def guest(cls):
                return cls("Guest")

            @staticmethod
            def rules():
                return "Be nice"

        p = Player("Kim")
        g = Player.guest()
        print(g.name, Player.count, p.rules())
      ''')),

    Q("Final Bonus", 12, "What does this print?",
      ["False True True", "True True True", "True True False", "False False True",
       "False False False", "Error"],
      "False True True",
      "Point has no __eq__, so == falls back to 'is it the very same object?'. a and b hold equal "
      "numbers but are two separate objects -> False. c = a is a second name for a's object, so "
      "a == c and a is c are both True. (Final Practice 2 question 20 shows how __eq__ changes this.)",
      code(r'''
        class Point:
            def __init__(self, x, y):
                self.x = x
                self.y = y

        a = Point(1, 2)
        b = Point(1, 2)
        c = a
        print(a == b, a == c, a is c)
      ''')),

    Q("Final Bonus", 13, "What does this print? (each item appears on its own line)",
      ["A D B C D 2.0", "A B D C 2.0 D", "A B C D 2.0", "A D B C 2.0 D", "A B D C D 2.0", "Error"],
      "A D B C D 2.0",
      "risky(0): the division fails -> except prints A and gets ready to return 'B' - but finally "
      "runs BEFORE the function actually leaves, printing D. Only then does print show B. "
      "risky(5): no error -> else prints C and gets ready to return 2.0, finally prints D, and "
      "then 2.0 is printed.",
      code(r'''
        def risky(x):
            try:
                result = 10 / x
            except ZeroDivisionError:
                print("A")
                return "B"
            else:
                print("C")
                return result
            finally:
                print("D")

        print(risky(0))
        print(risky(5))
      ''')),

    Q("Final Bonus", 14, "What does this print?",
      ["general", "value", "abc", "SyntaxError", "None", "ValueError"],
      "general",
      "int(\"abc\") raises ValueError. Python tries the except clauses from top to bottom and "
      "uses the FIRST one that matches. ValueError is a kind of Exception, so 'except Exception' "
      "catches it and the more specific clause below is never reached. Rule of thumb: put the "
      "most specific exceptions first.",
      code(r'''
        def check(value):
            try:
                return int(value)
            except Exception:
                return "general"
            except ValueError:
                return "value"

        print(check("abc"))
      ''')),

    Q("Final Bonus", 15, "What does this print?",
      ["12 and then Caught: 3 is too small", "12, then Caught: 3 is too small, then 20",
       "Only Caught: 3 is too small", "12, then 3, then 20", "12 and then TooSmall",
       "It crashes with TooSmall"],
      "12 and then Caught: 3 is too small",
      "check(12) is fine and prints 12. check(3) raises TooSmall, which leaves the try block "
      "immediately - so the line with check(20) never runs. The except block prints the message "
      "that was passed in when the exception was raised.",
      code(r'''
        class TooSmall(Exception):
            pass

        def check(n):
            if n < 10:
                raise TooSmall(f"{n} is too small")
            return n

        try:
            print(check(12))
            print(check(3))
            print(check(20))
        except TooSmall as e:
            print("Caught:", e)
      ''')),

    Q("Final Bonus", 16, "What does this print? (each item appears on its own line)",
      ["missing handled bye", "missing bye", "missing done handled bye", "missing handled",
       "handled bye", "missing, and then the program crashes"],
      "missing handled bye",
      "The first load() works. The second raises KeyError inside load: its except prints "
      "'missing' and the bare raise sends the SAME KeyError back out to the caller. That skips "
      "print(\"done\"), the outer except prints 'handled', and finally prints 'bye' as always.",
      code(r'''
        def load(d, key):
            try:
                return d[key]
            except KeyError:
                print("missing")
                raise

        try:
            load({"a": 1}, "a")
            load({"a": 1}, "b")
            print("done")
        except KeyError:
            print("handled")
        finally:
            print("bye")
      ''')),

    Q("Final Bonus", 17, "What does this print?",
      ["cabb", "caba", "acbb", "ccaa", "cbab", "abcb"],
      "cabb",
      "Both hold a, b, c. The stack gives back the LAST item in (pop -> c, then b). The queue "
      "gives back the FIRST item in (popleft -> a, then b). In the order of the line: "
      "c + a + b + b.",
      code(r'''
        from collections import deque

        stack = []
        queue = deque()
        for ch in "abc":
            stack.append(ch)
            queue.append(ch)

        print(stack.pop() + queue.popleft() + stack.pop() + queue.popleft())
      ''')),

    Q("Final Bonus", 18, "What does this print?",
      ["False False True", "True False True", "False True True", "False False False",
       "True True True", "Error: pop from empty list"],
      "False False True",
      "Every '(' is pushed and every ')' pops one. \"(()\" ends with one '(' still on the stack -> "
      "False. \"())(\" meets a ')' when the stack is already empty -> False right there (the "
      "'if not stack' check is what prevents a pop-from-empty crash). \"(())\" ends with an empty "
      "stack -> True.",
      code(r'''
        def balanced(text):
            stack = []
            for ch in text:
                if ch == "(":
                    stack.append(ch)
                elif ch == ")":
                    if not stack:
                        return False
                    stack.pop()
            return len(stack) == 0

        print(balanced("(()"), balanced("())("), balanced("(())"))
      ''')),

    Q("Final Bonus", 19, "What does this print?",
      ["4", "6", "3", "5", "1", "Error"],
      "4",
      "The list starts as 1 -> 2 -> 3. head.next = head.next.next makes node 1 point straight at "
      "node 3, cutting node 2 out of the chain. The loop then walks 1 -> 3 and adds 1 + 3 = 4. "
      "(Removing a node from a linked list is just re-pointing a link.)",
      code(r'''
        class Node:
            def __init__(self, data, next=None):
                self.data = data
                self.next = next

        head = Node(1, Node(2, Node(3)))
        head.next = head.next.next
        total = 0
        node = head
        while node:
            total += node.data
            node = node.next
        print(total)
      ''')),

    Q("Final Bonus", 20, "What does this print?",
      ["(5, 2)", "(5, 3)", "(5, 1)", "(6, 2)", "(-1, 3)", "(5, 6)"],
      "(5, 2)",
      "Step 1: low = 0, high = 6, mid = 3 -> 12 is less than 23, so low = 4. Step 2: mid = "
      "(4 + 6) // 2 = 5 -> data[5] is 23: found at index 5 after 2 steps. Binary search halves "
      "the range each time, so 7 items never need more than 3 steps.",
      code(r'''
        def search(data, target):
            low, high, steps = 0, len(data) - 1, 0
            while low <= high:
                steps += 1
                mid = (low + high) // 2
                if data[mid] == target:
                    return mid, steps
                elif data[mid] < target:
                    low = mid + 1
                else:
                    high = mid - 1
            return -1, steps

        print(search([2, 5, 8, 12, 16, 23, 38], 23))
      ''')),

    Q("Final Bonus", 21, "What does this print?",
      ["-1", "1", "0", "4", "None", "Error"],
      "-1",
      "4 IS in the list (at index 1) - but the list is not sorted, and binary search trusts that "
      "it is. mid = 2 -> 7 is bigger than 4, so it throws away everything to the right. mid = 0 "
      "-> 9 is bigger than 4, so it throws away the rest. Nothing is left: -1. No error, just a "
      "wrong answer - which is why sorted input is THE requirement.",
      code(r'''
        def search(data, target):
            low, high = 0, len(data) - 1
            while low <= high:
                mid = (low + high) // 2
                if data[mid] == target:
                    return mid
                elif data[mid] < target:
                    low = mid + 1
                else:
                    high = mid - 1
            return -1

        print(search([9, 4, 7, 1, 5], 4))
      ''')),

    Q("Final Bonus", 22, "What does this print?",
      ["[1, 4, 2, 5] and then 4", "[1, 2, 4, 5] and then 4", "[1, 4, 2, 5] and then 3",
       "[1, 5, 4, 2] and then 4", "[1, 2, 4, 5] and then 6", "[5, 1, 4, 2] and then 0"],
      "[1, 4, 2, 5] and then 4",
      "Pass 1 carries the 5 all the way to the end with three swaps: [1, 5, 4, 2] -> "
      "[1, 4, 5, 2] -> [1, 4, 2, 5]. That is what gets printed (the list is NOT sorted yet after "
      "one pass - only the largest value is in place). Pass 2 swaps 4 and 2 (swap number 4), and "
      "pass 3 finds nothing to do.",
      code(r'''
        data = [5, 1, 4, 2]
        swaps = 0
        for i in range(len(data) - 1):
            for j in range(len(data) - 1 - i):
                if data[j] > data[j + 1]:
                    data[j], data[j + 1] = data[j + 1], data[j]
                    swaps += 1
            if i == 0:
                print(data)
        print(swaps)
      ''')),

    Q("Final Bonus", 23, "What does this print?",
      ["3 2 1 1 2 3", "3 2 1 3 2 1", "3 2 1", "1 2 3 3 2 1", "3 3 2 2 1 1", "RecursionError"],
      "3 2 1 1 2 3",
      "Each call prints its number, THEN makes the recursive call, and prints its number again "
      "only after that call has come back. Going down: 3 2 1. show(0) returns straight away, and "
      "the waiting calls finish in reverse order on the way back up: 1 2 3.",
      code(r'''
        def show(n):
            if n == 0:
                return
            print(n, end=" ")
            show(n - 1)
            print(n, end=" ")

        show(3)
      ''')),

    Q("Final Bonus", 24, "What does this print?",
      ["3 2", "2 2", "2 3", "3 3", "2 6", "Error"],
      "3 2",
      "With coins 4, 3, 1 greedy grabs the 4 first and is then stuck making the last 2 out of "
      "ones: [4, 1, 1] = 3 coins. Take the 4 away and it uses [3, 3] = 2 coins - a BETTER answer "
      "with FEWER kinds of coins. That is the weakness of greedy: the biggest coin first is not "
      "always the best choice.",
      code(r'''
        def greedy(amount, coins):
            used = []
            for coin in coins:
                while amount >= coin:
                    amount -= coin
                    used.append(coin)
            return used

        print(len(greedy(6, [4, 3, 1])), len(greedy(6, [3, 1])))
      ''')),

    Q("Final Bonus", 25, "What does this print?",
      ["True False True", "True True True", "True False False", "False False True",
       "False False False", "Error"],
      "True False True",
      "Same input -> same hash, every time (a == b). Change one letter - even just p to P - and "
      "the hash is completely different (a == c is False). And a sha256 hex digest is always 64 "
      "characters, whether the input is 1 character or 500.",
      code(r'''
        import hashlib

        def h(text):
            return hashlib.sha256(text.encode()).hexdigest()

        a = h("password")
        b = h("password")
        c = h("Password")
        print(a == b, a == c, len(a) == len(h("x" * 500)))
      ''')),
]


# ===========================================================================
# The two courses. Nothing below ever mixes questions from one with the other.
# ===========================================================================
COURSES = {
    "midterm": {"key": "midterm", "name": "Midterm",
                "exams": [("Practice Exam 1", QUIZ1), ("Practice Exam 2", QUIZ2)],
                "bonus": BONUS, "bye": "Good luck on the midterm!"},
    "final": {"key": "final", "name": "Final",
              "exams": [("Final Practice 1", FINAL1), ("Final Practice 2", FINAL2)],
              "bonus": FINAL_BONUS, "bye": "Good luck on the final!"},
}


def course_questions(course, bonus=True):
    """Every question of one course, in order (a new list each time)."""
    out = []
    for _, qs in course["exams"]:
        out += qs
    return out + (list(course["bonus"]) if bonus else [])


def course_summary(course):
    parts = [f"{name} ({len(qs)})" for name, qs in course["exams"]]
    return "  -  ".join(parts + [f"{len(course['bonus'])} bonus questions"])


# ===========================================================================
# Terminal helpers
# ===========================================================================
if os.name == "nt":
    os.system("")  # turns on ANSI colors in Windows terminals
USE_COLOR = bool(sys.stdout) and sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _c(code_):
    return lambda t: f"\033[{code_}m{t}\033[0m" if USE_COLOR else str(t)


BOLD, DIM, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN = (
    _c("1"), _c("2"), _c("31"), _c("32"), _c("33"), _c("34"), _c("35"), _c("36"))


def ask(prompt=""):
    try:
        return input(prompt)
    except EOFError:
        print()
        sys.exit(0)


def label(q):
    return f"{q['source']} Q{q['num']}"


def parse_inputs(raw):
    raw = raw.strip()
    return [v.strip() for v in raw.split(",")] if raw else []


def show_code(src, arrow_line=None):
    for n, line in enumerate(src.split("\n"), 1):
        if n == arrow_line:
            print(YELLOW(f" ->{n:>3} | {line}"))
        else:
            print(DIM(f"   {n:>3} | ") + line)


def show_output(text, indent="   "):
    """Print program output with a visible left edge so leading spaces show."""
    if text == "":
        print(indent + DIM("(nothing printed)"))
        return
    for line in text.rstrip("\n").split("\n"):
        print(indent + CYAN("|") + line)


# ===========================================================================
# Code runner + tracer (the engine behind dev mode)
# ===========================================================================
STEP_LIMIT = 2000
TIME_LIMIT = 5.0        # seconds a traced program may run
CONSOLE_TIME = 3.0      # seconds one thing typed into the Try-it console may run
OUTPUT_LIMIT = 200_000  # characters a traced program may print
FREEZE_BUDGET = 1.5     # seconds of total variable-copying per traced run (see freeze_state)

# Code run by this tool (the questions, the Try-it console, and anything pasted into the
# Playground) may only import from this list. This is a safety net, not a real sandbox.
ALLOWED_MODULES = {"random", "math", "string", "datetime", "collections", "itertools",
                   "functools", "json", "re", "statistics", "decimal", "fractions",
                   "operator", "copy", "textwrap", "typing", "emoji", "enum", "dataclasses",
                   "calendar", "heapq", "bisect", "numbers", "array",
                   "hashlib", "hmac", "base64", "secrets", "abc", "cryptography"}
RECURSION_DEPTH = 40    # calls deep at the step limit = runaway recursion (it ends by itself)
_REAL_IMPORT = builtins.__import__


class StopTrace(BaseException):
    """Raised to stop a runaway program (BaseException so `except Exception` can't swallow it)."""


def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    root = name.split(".")[0]
    if level == 0 and root in ALLOWED_MODULES:
        return _REAL_IMPORT(name, globals, locals, fromlist, level)
    try:
        import importlib.util
        exists = level == 0 and importlib.util.find_spec(root) is not None
    except Exception:
        exists = False
    if exists:
        raise ImportError(f"'{root}' is blocked in this study tool (allowed: random, math, "
                          f"string, datetime, collections, itertools, re, json, hashlib, ...)")
    raise ModuleNotFoundError(f"No module named '{name}'", name=name)


def _blocked(what):
    def blocked(*args, **kwargs):
        raise PermissionError(f"{what}() is disabled in this study tool")
    return blocked


# --- open() on a pretend folder ----------------------------------------------
# Code run by this tool never touches the real disk. open() works on a dict of pretend files
# (name -> text) that lives for one run. Reading a name nobody wrote raises the real
# FileNotFoundError, exactly as Python does for a missing file.
class _PretendFile:
    __module__ = "study_tool"

    def _setup(self, files, name, mode, readable, writable):
        self._files, self.name, self.mode = files, name, mode
        self._readable, self._writable = readable, writable
        return self

    def write(self, s):
        if not self._writable:
            raise io.UnsupportedOperation("not writable")
        n = super().write(s)
        self._files[self.name] = self.getvalue()
        return n

    def read(self, *args):
        if not self._readable:
            raise io.UnsupportedOperation("not readable")
        return super().read(*args)

    def __repr__(self):
        return f"<pretend file {self.name!r} mode={self.mode!r}>"


class _PretendText(_PretendFile, io.StringIO):
    __module__ = "study_tool"


class _PretendBytes(_PretendFile, io.BytesIO):
    __module__ = "study_tool"


def make_pretend_open(files):
    def pretend_open(file, mode="r", *args, **kwargs):
        if not isinstance(file, str):
            raise PermissionError("open() in this study tool needs a file NAME (a string)")
        if not isinstance(mode, str):
            raise TypeError("open() mode must be a string like 'r' or 'w'")
        kinds = set(mode) - set("bt+")
        if len(kinds) != 1 or not kinds <= set("rwax"):
            raise ValueError(f"invalid mode: {mode!r}")
        kind, binary = kinds.pop(), "b" in mode
        if kind == "r" and file not in files:
            raise FileNotFoundError(2, "No such file or directory", file)
        if kind == "x" and file in files:
            raise FileExistsError(17, "File exists", file)
        start = files.get(file, "") if kind in "ra" else ""
        if binary != isinstance(start, bytes):
            start = start.encode() if binary else start.decode(errors="replace")
        f = (_PretendBytes if binary else _PretendText)(start)
        f._setup(files, file, mode, kind == "r" or "+" in mode, kind != "r" or "+" in mode)
        if kind == "a":
            f.seek(0, 2)
        if kind != "r":
            files[file] = start
        return f
    return pretend_open


def sandbox_builtins(fake_input, files=None):
    files = {} if files is None else files
    b = dict(vars(builtins))
    b["__import__"] = _safe_import
    b["input"] = fake_input
    b["open"] = make_pretend_open(files)
    b["__pretend_files__"] = files
    for name in ("breakpoint", "help", "exit", "quit"):
        b[name] = _blocked(name)
    return b


def make_fake_input(values):
    queue = list(values)

    def fake_input(prompt=""):
        value = queue.pop(0) if queue else ""
        print(f"{prompt}{value}")  # echo it like a real terminal would
        return value
    return fake_input


def _emoji_standin():
    stub = types.ModuleType("emoji")
    table = {":fire:": "\U0001F525", ":snake:": "\U0001F40D", ":thumbs_up:": "\U0001F44D",
             ":red_heart:": "❤️", ":smile:": "\U0001F604"}

    def emojize(s, **kwargs):
        for k, v in table.items():
            s = s.replace(k, v)
        return s
    stub.emojize = emojize
    return {"emoji": stub}


def _fernet_standin():
    """A small pretend version of cryptography.fernet.Fernet, used only when the real package
    isn't installed. It behaves the same for the practice question (encrypt, then decrypt with
    the same key gives the bytes back; a wrong key fails) but it is NOT real security."""
    import base64
    import hashlib
    import hmac

    class InvalidToken(Exception):
        __module__ = "cryptography.fernet"

    class Fernet:
        __module__ = "cryptography.fernet"

        def __init__(self, key):
            try:
                raw = base64.urlsafe_b64decode(key)
            except Exception:
                raw = b""
            if len(raw) != 32:
                raise ValueError("Fernet key must be 32 url-safe base64-encoded bytes.")
            self._key = raw

        @staticmethod
        def generate_key():
            return base64.urlsafe_b64encode(os.urandom(32))

        def _stream(self, salt, n):
            out, i = b"", 0
            while len(out) < n:
                out += hashlib.sha256(self._key + salt + i.to_bytes(4, "big")).digest()
                i += 1
            return out[:n]

        def encrypt(self, data):
            if not isinstance(data, (bytes, bytearray)):
                raise TypeError("data must be bytes")
            head = b"\x80" + int(time.time()).to_bytes(8, "big") + os.urandom(16)
            body = bytes(a ^ b for a, b in zip(data, self._stream(head, len(data))))
            tag = hmac.new(self._key, head + body, hashlib.sha256).digest()
            return base64.urlsafe_b64encode(head + body + tag)

        def decrypt(self, token, ttl=None):
            try:
                raw = base64.urlsafe_b64decode(token)
            except Exception:
                raise InvalidToken() from None
            head, body, tag = raw[:25], raw[25:-32], raw[-32:]
            good = hmac.new(self._key, head + body, hashlib.sha256).digest()
            if len(raw) < 57 or not hmac.compare_digest(tag, good):
                raise InvalidToken()
            return bytes(a ^ b for a, b in zip(body, self._stream(head, len(body))))

    pkg, sub = types.ModuleType("cryptography"), types.ModuleType("cryptography.fernet")
    pkg.__path__ = []
    pkg.fernet, sub.Fernet, sub.InvalidToken = sub, Fernet, InvalidToken
    return {"cryptography": pkg, "cryptography.fernet": sub}


STANDINS = {"emoji": _emoji_standin, "cryptography": _fernet_standin}


def ensure_standins(src):
    """A couple of practice questions import a package that may not be installed (emoji,
    cryptography). When one is missing, a small stand-in is registered for this run only.
    Returns (note for the user or None, the module names to remove again afterwards)."""
    notes, added = [], []
    for name, make in STANDINS.items():
        if name not in src or name in sys.modules:
            continue
        try:
            import importlib.util
            if importlib.util.find_spec(name) is not None:
                continue
        except Exception:
            pass
        mods = make()
        sys.modules.update(mods)
        added += list(mods)
        notes.append(f"note: the {name} package isn't installed, so a small stand-in is used "
                     f"(same result for this question). Run `pip install {name}` for the real one.")
    return (" ".join(notes) or None), added


# --- showing values ----------------------------------------------------------
# Objects of the program's OWN classes are shown by what they hold, like <Dog: name='Rex'>.
# None of the program's code is run to do that (no __repr__ / __str__ / property call), so
# looking at a value can never print something or change anything.
def user_class(c):
    """True for a class the traced program itself defined (not a built-in or library class)."""
    return isinstance(c, type) and getattr(c, "__module__", None) == "__main__"


def _own_attrs(v):
    """An object's own attributes (its __dict__), fetched without running the program's code."""
    try:
        d = object.__getattribute__(v, "__dict__")
    except Exception:
        return {}
    return d if isinstance(d, dict) else {}


def _class_vars(c):
    """The class variables defined directly on a class (not its methods)."""
    out = {}
    for k, v in list(vars(c).items()):
        if (k.startswith("__") and k.endswith("__")) or \
                isinstance(v, (types.FunctionType, classmethod, staticmethod, property)):
            continue
        out[k] = v
    return out


def holds_user_obj(v, depth=0):
    """Is this one of the program's own objects / classes, or a container holding one?"""
    if user_class(v) or user_class(type(v)):
        return True
    if depth < 2 and isinstance(v, (list, tuple, set, frozenset)):
        return any(holds_user_obj(x, depth + 1) for x in (v if len(v) <= 200 else list(v)[:20]))
    if depth < 2 and isinstance(v, dict):
        pairs = list(v.items()) if len(v) <= 200 else list(v.items())[:20]
        return any(user_class(type(k)) or holds_user_obj(x, depth + 1) for k, x in pairs)
    return False


BUILTIN_BASES = (list, tuple, dict, set, frozenset, str, bytes, int, float)


def _show(v, depth=0):
    if isinstance(v, types.ModuleType):
        return f"<module {v.__name__}>"
    if isinstance(v, (types.FunctionType, types.BuiltinFunctionType, types.MethodType)):
        return f"<function {getattr(v, '__name__', '?')}>"
    if isinstance(v, type):
        if depth == 0 and user_class(v):
            cv = _class_vars(v)
            if cv:
                return f"<class {v.__name__}: " + ", ".join(f"{k}={_show(x, 1)}" for k, x in cv.items()) + ">"
        return f"<class {v.__name__}>"
    if user_class(type(v)):
        name = type(v).__name__
        if isinstance(v, BaseException):
            return f"{name}({', '.join(_show(a, depth + 1) for a in v.args)})"
        for base in BUILTIN_BASES:  # e.g. class Stack(list): show what the list part holds
            if isinstance(v, base):
                try:
                    return f"{name}({base.__repr__(v)})"
                except Exception:
                    return f"<{name}>"
        attrs = _own_attrs(v)
        if depth >= 1:  # an object inside another object or a list: keep it short
            first = next(((k, x) for k, x in attrs.items() if not holds_user_obj(x)), None)
            return f"<{name} {first[0]}={_show(first[1], 3)}>" if first else f"<{name}>"
        if not attrs:
            return f"<{name}: no attributes yet>"
        return f"<{name}: " + ", ".join(f"{k}={_show(x, depth + 1)}" for k, x in attrs.items()) + ">"
    if depth < 3 and isinstance(v, (list, tuple, set, frozenset, dict)) and holds_user_obj(v):
        more = ", ..." if len(v) > 12 else ""
        if isinstance(v, dict):
            inner = ", ".join(f"{_show(k, depth + 1)}: {_show(x, depth + 1)}" for k, x in list(v.items())[:12])
            return "{" + inner + more + "}"
        inner = ", ".join(_show(x, depth + 1) for x in list(v)[:12]) + more
        if isinstance(v, list):
            return "[" + inner + "]"
        if isinstance(v, tuple):
            return "(" + inner + ("," if len(v) == 1 else "") + ")"
        return "{" + inner + "}"
    try:
        # a full repr() of a huge list at every step would make tracing crawl
        big = isinstance(v, (list, tuple, set, frozenset, dict, str, bytes)) and len(v) > 500
        return reprlib.repr(v) if big else repr(v)
    except Exception:
        return "<?>"


def describe(v):
    """(display text, type name) for a value."""
    r = _show(v)
    limit = 110 if holds_user_obj(v) else 70
    if len(r) > limit:
        r = r[:limit - 3] + "..."
    if isinstance(v, types.ModuleType):
        return r, "module"
    if isinstance(v, (types.FunctionType, types.BuiltinFunctionType, types.MethodType)):
        return r, "function"
    if isinstance(v, type):
        return r, "class"
    return r, type(v).__name__


def full_repr(v, limit=500):
    """What a real Python console would show for a value (so this one may call the program's
    own __repr__). Used for console answers only."""
    if isinstance(v, (types.ModuleType, types.FunctionType, types.BuiltinFunctionType,
                      types.MethodType, type)):
        return describe(v)[0]
    try:
        r = repr(v)
    except Exception:
        r = "<?>"
    return r if len(r) <= limit else r[:limit - 3] + "..."


def snapshot(frame, is_module):
    src = frame.f_globals if is_module else frame.f_locals
    snap = {}
    for k, v in list(src.items()):
        if k.startswith("__") or (is_module and k == "input"):
            continue
        snap[k] = describe(v)
    return snap


# --- real copies of the variables, so the Try-it console can use them -------
# snapshot() above only keeps display text. For the console we also keep an actual
# (deep) copy of the variables at each step, so you can run real Python against them.
class FuncSnap:
    """A function the program defined, as it was at one step: its code plus the default
    values it had THEN (so a mutable default like bucket=[] shows what it held at that moment)."""

    def __init__(self, f, memo):
        self.f = f
        self.defaults = copy.deepcopy(f.__defaults__, memo)
        self.kwdefaults = copy.deepcopy(f.__kwdefaults__, memo)

    def __deepcopy__(self, memo):
        new = FuncSnap.__new__(FuncSnap)
        new.f = self.f
        new.defaults = copy.deepcopy(self.defaults, memo)
        new.kwdefaults = copy.deepcopy(self.kwdefaults, memo)
        return new

    def build(self, ns, classes=None):
        """A real function whose globals are `ns`, so it sees THIS step's variables."""
        closure = self.f.__closure__
        if closure and classes:
            # a method that uses super() carries a hidden __class__ cell: point it at the rebuilt class
            cells = []
            for cell in closure:
                try:
                    new = classes.get(id(cell.cell_contents))
                except ValueError:  # an empty cell
                    new = None
                cells.append(cell if new is None else types.CellType(new))
            closure = tuple(cells)
        f = types.FunctionType(self.f.__code__, ns, self.f.__name__, self.defaults, closure)
        f.__kwdefaults__ = self.kwdefaults
        f.__qualname__ = self.f.__qualname__
        f.__doc__ = self.f.__doc__
        return f


class WrapSnap:
    """A classmethod / staticmethod / property, holding FuncSnaps of the functions inside it."""

    def __init__(self, kind, parts):
        self.kind, self.parts = kind, parts

    def __deepcopy__(self, memo):
        return WrapSnap(self.kind, [copy.deepcopy(p, memo) for p in self.parts])


class ClassSnap:
    """A class the program defined, as it was at one step: its methods plus the values its class
    variables had THEN. The Try-it console rebuilds a private copy of the class from this, so
    typing  Car.wheels = 9  there can never leak into the real program or into another step."""

    def fill(self, cls, memo, snaps):
        self.cls, self.items = cls, {}
        for k, v in list(vars(cls).items()):
            if k in ("__dict__", "__weakref__", "__module__", "__qualname__"):
                continue
            try:
                self.items[k] = _freeze(v, memo, snaps)
            except Exception:
                self.items[k] = v  # can't be copied: share the original
        return self

    def __deepcopy__(self, memo):
        new = ClassSnap()
        memo[id(self)] = new
        new.cls = self.cls
        new.items = {}
        for k, v in self.items.items():
            try:
                new.items[k] = copy.deepcopy(v, memo)
            except Exception:
                new.items[k] = v
        return new


def _snappable(c):
    """Plain classes only: Enum / ABC classes and classes with __slots__ can't be rebuilt simply."""
    return user_class(c) and type(c) is type and "__slots__" not in vars(c)


def _freeze(v, memo, snaps):
    """One value -> an independent copy. The program's own functions and classes become
    FuncSnap / ClassSnap (they can't be deep-copied: their state lives outside the variables)."""
    if id(v) in snaps:
        return snaps[id(v)]
    if isinstance(v, types.FunctionType) and v.__code__.co_filename == "<quiz>":
        snaps[id(v)] = FuncSnap(v, memo)
        return snaps[id(v)]
    if _snappable(v):
        snaps[id(v)] = ClassSnap()  # registered before it is filled: a class may refer to itself
        return snaps[id(v)].fill(v, memo, snaps)
    if isinstance(v, (classmethod, staticmethod)):
        return WrapSnap(type(v).__name__, [_freeze(v.__func__, memo, snaps)])
    if isinstance(v, property):
        return WrapSnap("property", [None if f is None else _freeze(f, memo, snaps)
                                     for f in (v.fget, v.fset, v.fdel)] + [v.__doc__])
    return copy.deepcopy(v, memo)


def copy_vars(dicts, wrap=False, memo=None):
    """Deep-copy several {name: value} dicts TOGETHER, so two names that point at the same list
    still point at the same (copied) list - the aliasing from questions like b = [a, a] survives."""
    memo = {} if memo is None else memo
    snaps, out = {}, []
    for d in dicts:
        for v in d.values():
            if isinstance(v, types.ModuleType):
                memo[id(v)] = v  # modules can't be copied; share them
    for d in dicts:
        new = {}
        for k, v in d.items():
            try:
                new[k] = _freeze(v, memo, snaps) if wrap else copy.deepcopy(v, memo)
            except Exception:
                new[k] = v  # can't be copied (generator, file...): share the original
        out.append(new)
    return out


def freeze_state(frame, is_module):
    """(variables of this frame, the global variables) as independent copies."""
    glob = {k: v for k, v in list(frame.f_globals.items()) if not k.startswith("__") and k != "input"}
    files = frame.f_builtins.get("__pretend_files__")
    if is_module:
        live, live_g = copy_vars([glob], wrap=True)[0], None
    else:
        loc = {k: v for k, v in list(frame.f_locals.items()) if not k.startswith("__")}
        live, live_g = copy_vars([loc, glob], wrap=True)
    if files:  # the pretend files written so far travel with the step too
        (live if live_g is None else live_g)["__files__"] = dict(files)
    return live, live_g


def _find_class_snaps(values, found):
    for v in values:
        if isinstance(v, ClassSnap):
            if id(v) not in found:
                found[id(v)] = v
                _find_class_snaps(v.items.values(), found)
        elif isinstance(v, WrapSnap):
            _find_class_snaps(v.parts, found)


def _blank_copies(snaps):
    """An empty twin for every snapshotted class (parents before children).
    -> {id(original class): twin}. A class that can't be rebuilt simply maps to itself."""
    by_cls = {id(s.cls): s for s in snaps}
    classes = {}

    def twin(cls):
        if id(cls) not in classes:
            if id(cls) not in by_cls:
                return cls  # a library class, or one that wasn't snapshotted: used as it is
            classes[id(cls)] = cls  # placeholder (guards against odd cycles)
            try:
                bases = tuple(twin(b) for b in cls.__bases__)
                classes[id(cls)] = type(cls.__name__, bases,
                                        {"__module__": "__main__", "__qualname__": cls.__qualname__})
            except Exception:
                classes[id(cls)] = cls
        return classes[id(cls)]

    for s in snaps:
        twin(s.cls)
    return classes


def _thaw(v, ns, classes, built):
    """Turn a FuncSnap / WrapSnap / ClassSnap back into the real thing for the namespace `ns`."""
    if isinstance(v, FuncSnap):
        if id(v) not in built:
            built[id(v)] = v.build(ns, classes)
        return built[id(v)]
    if isinstance(v, ClassSnap):
        return classes.get(id(v.cls), v.cls)
    if isinstance(v, WrapSnap):
        parts = [_thaw(p, ns, classes, built) for p in v.parts]
        if v.kind == "property":
            return property(*parts)
        return (classmethod if v.kind == "classmethod" else staticmethod)(parts[0])
    return v


def build_namespace(state):
    """A fresh, independent namespace for the Try-it console from one step's frozen
    state = (locals, globals). Anything you do to it never touches the recorded steps."""
    ns = {"__name__": "__main__"}
    files = {}
    if state and state[0] is not None:
        live, live_g = state
        dicts = [d for d in (live_g, live) if d is not None]
        found = {}
        for d in dicts:
            _find_class_snaps(d.values(), found)
        classes = _blank_copies(list(found.values()))
        # seeding the copy with "old class -> twin" makes every copied object an instance of the twin
        memo = {k: c for k, c in classes.items()}
        keep = [s.cls for s in found.values()]  # (keeps the ids above valid while copying)
        for d in copy_vars(dicts, memo=memo):  # locals override globals
            ns.update(d)
        del keep
        files = ns.pop("__files__", None) or {}
        for obj in list(memo.values()):  # objects rebuilt another way (e.g. exceptions)
            new = classes.get(id(type(obj)))
            if new is not None and new is not type(obj):
                try:
                    obj.__class__ = new
                except Exception:
                    pass
        built, copied = {}, {}
        _find_class_snaps(ns.values(), copied)
        for snap in copied.values():
            new = classes.get(id(snap.cls))
            if new is None or new is snap.cls:
                continue
            for k, v in snap.items.items():
                try:
                    setattr(new, k, _thaw(v, ns, classes, built))
                except Exception:
                    pass
        for k, v in list(ns.items()):
            if isinstance(v, (FuncSnap, ClassSnap, WrapSnap)):
                ns[k] = _thaw(v, ns, classes, built)
    ns["__builtins__"] = sandbox_builtins(make_fake_input([]), dict(files))
    return ns


# --- evaluating pieces of a line (without side effects) ---------------------
# Only calls that can't change anything are re-evaluated for the explanation.
# User-defined functions, print(), .append() etc. are never re-run.
SAFE_FUNCS = {"len", "int", "float", "str", "abs", "min", "max", "sum", "round", "sorted",
              "list", "tuple", "set", "dict", "bool", "repr", "ord", "chr", "isinstance",
              "issubclass", "type", "range", "reversed", "enumerate", "zip", "divmod", "pow"}
IDENTITY_FUNCS = {"isinstance", "issubclass", "type"}  # look at an object without running its code
SAFE_METHODS = {"lower", "upper", "strip", "lstrip", "rstrip", "split", "replace", "join",
                "format", "title", "capitalize", "count", "find", "index", "startswith",
                "endswith", "get", "keys", "values", "items", "copy", "isdigit", "isalpha"}
OP_SYMBOLS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//",
              ast.Mod: "%", ast.Pow: "**"}


def make_env(frame):
    env = dict(frame.f_globals)
    env.update(frame.f_locals)
    return env


def is_safe(node, env):
    for n in ast.walk(node):
        if isinstance(n, (ast.Lambda, ast.NamedExpr, ast.Await, ast.Yield, ast.YieldFrom)):
            return False
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                if f.id not in SAFE_FUNCS or isinstance(env.get(f.id), types.FunctionType):
                    return False
            elif isinstance(f, ast.Attribute):
                if f.attr not in SAFE_METHODS:
                    return False
            else:
                return False
    return _user_objects_ok(node, env)


_MISSING = object()


def plain_attr(obj, name):
    """Look up obj.name WITHOUT running any of the program's code (no property, no __getattr__).
    -> (found, value, name of the class it was found on - None when it is the object's own)."""
    cls = obj if isinstance(obj, type) else type(obj)
    on_class, owner = _MISSING, None
    for k in cls.__mro__:
        d = vars(k)
        if user_class(k) and ("__getattr__" in d or "__getattribute__" in d):
            return False, None, None
        if on_class is _MISSING and name in d:
            on_class, owner = d[name], k
    if on_class is not _MISSING and hasattr(type(on_class), "__get__"):
        return False, None, None  # a method / property / classmethod, not plain data
    if not isinstance(obj, type):
        own = _own_attrs(obj)
        if name in own:
            return True, own[name], None
    if on_class is not _MISSING:
        return True, on_class, owner.__name__
    return False, None, None


def plain_truth(v):
    """True when `if v:` can be decided without running the program's code (__bool__ / __len__)."""
    return not any(user_class(k) and ("__bool__" in vars(k) or "__len__" in vars(k))
                   for k in type(v).__mro__)


def _user_objects_ok(node, env):
    """The program's own objects can run code on almost any operation (== calls __eq__, + calls
    __add__, print calls __str__, a property runs on a plain read...). A piece of a line is only
    re-evaluated for the explanation when that can't happen: every name that refers to one of the
    program's objects has to be followed by plain data attributes (obj.width, self.items) that
    end in an ordinary value - or be used in a way that only LOOKS at the object (is, isinstance)."""
    names = [n for n in ast.walk(node) if isinstance(n, ast.Name) and holds_user_obj(env.get(n.id))]
    if not names:
        return True
    parent = {c: p for p in ast.walk(node) for c in ast.iter_child_nodes(p)}
    for n in names:
        obj, cur = env[n.id], n
        while holds_user_obj(obj):
            p = parent.get(cur)
            if not (isinstance(p, ast.Attribute) and p.value is cur):
                break
            if not (user_class(obj) or user_class(type(obj))):
                return False  # e.g. a list of objects: its methods would compare / print them
            ok, obj, _ = plain_attr(obj, p.attr)
            if not ok:
                return False
            cur = p
        if not holds_user_obj(obj) or cur is node:
            continue  # ended in an ordinary value, or the object itself is the whole piece
        p = parent.get(cur)
        if isinstance(p, ast.Compare) and all(isinstance(o, (ast.Is, ast.IsNot)) for o in p.ops):
            continue
        if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id in IDENTITY_FUNCS \
                and cur is not p.func:
            continue
        top = cur
        while isinstance(parent.get(top), ast.BoolOp) or \
                (isinstance(parent.get(top), ast.UnaryOp) and isinstance(parent[top].op, ast.Not)):
            top = parent[top]
        if top is not cur and top is node and plain_truth(obj):
            continue  # `not obj`, `a and b`: only asks whether the object counts as True
        return False
    return True


class _Mangle(ast.NodeTransformer):
    """Inside a class, Python quietly renames  self.__x  to  self._ClassName__x."""

    def __init__(self, cls_name):
        self.prefix = "_" + cls_name.lstrip("_")

    def visit_Attribute(self, node):
        self.generic_visit(node)
        if node.attr.startswith("__") and not node.attr.endswith("__"):
            node.attr = self.prefix + node.attr
        return node


def eval_node(node, env, cls=None):
    e = ast.Expression(body=node)
    if cls:
        e = _Mangle(cls).visit(copy.deepcopy(e))
    ast.fix_missing_locations(e)
    return eval(compile(e, "<expr>", "eval"), dict(env))


def _mangled(tree, cls):
    return _Mangle(cls).visit(copy.deepcopy(tree)) if cls else tree


def condition_info(src_line, frame, cls=None):
    """For if/elif/while lines: evaluate the condition (and its and/or parts)."""
    s = src_line.strip()
    expr = None
    for kw in ("if ", "elif ", "while "):
        if s.startswith(kw) and s.endswith(":"):
            expr = s[len(kw):-1].strip()
            break
    if not expr or "input(" in expr:
        return None
    try:
        tree = ast.parse(expr, mode="eval").body
    except SyntaxError:
        return None
    env = make_env(frame)
    if not is_safe(_mangled(tree, cls), env):
        return None

    parts = []
    try:
        if isinstance(tree, ast.BoolOp):
            is_and = isinstance(tree.op, ast.And)
            stopped = False
            for node in tree.values:
                seg = ast.get_source_segment(expr, node) or "?"
                if stopped:
                    parts.append((seg, None))
                    continue
                val = eval_node(node, env, cls)
                if not plain_truth(val):
                    return None
                parts.append((seg, describe(val)[0]))
                if (is_and and not val) or (not is_and and val):
                    stopped = True
        val = eval_node(tree, env, cls)
        if not plain_truth(val):
            return None
    except Exception:
        return None
    return {"expr": expr, "parts": parts,
            "value": describe(val)[0], "truth": bool(val)}


def _post_order(n):
    """Inner expressions first. f-strings and comprehensions are shown as one piece
    (their insides use variables that only exist while they run)."""
    if not isinstance(n, (ast.JoinedStr, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
        for c in ast.iter_child_nodes(n):
            yield from _post_order(c)
    yield n


INTERESTING = (ast.BinOp, ast.BoolOp, ast.Compare, ast.UnaryOp, ast.Subscript, ast.Call,
               ast.JoinedStr, ast.IfExp, ast.ListComp, ast.Attribute)


def expression_evals(src_line, frame=None, env=None, cls=None):
    """
    Work out the pieces of the line's expressions, innermost first, using the
    variable values from BEFORE the line runs (from `frame`, or from `env` if given).
    `cls` = the class whose method this line is in (for __private names).
    Returns [(text, value, is_error)].
    """
    s = src_line.strip()
    if not s or s.startswith("#") or "input(" in s:
        return None
    try:
        if s.startswith(("if ", "elif ", "while ", "def ", "class ", "import ", "from ")):
            return None
        if s.endswith(":"):
            if not s.startswith("for "):
                return None
            stmt = ast.parse(s + " pass").body[0]
            roots = [stmt.iter]
        else:
            body = ast.parse(s).body
            if len(body) != 1:
                return None
            stmt = body[0]
            roots = []
            if isinstance(stmt, (ast.Assign, ast.Expr)):
                roots = [stmt.value]
            elif isinstance(stmt, ast.Return) and stmt.value is not None:
                roots = [stmt.value]
            elif isinstance(stmt, ast.Raise) and stmt.exc is not None:
                roots = [stmt.exc]
            elif isinstance(stmt, ast.AugAssign) and \
                    isinstance(stmt.target, (ast.Name, ast.Attribute, ast.Subscript)):
                left = copy.deepcopy(stmt.target)  # x += 1 is worked out as x + 1
                left.ctx = ast.Load()
                roots = [ast.BinOp(left=left, op=stmt.op, right=stmt.value)]
    except SyntaxError:
        return None
    if not roots:
        return None

    if env is None:
        env = make_env(frame)
    out, seen = [], set()
    for root in roots:
        skip = set()  # obj.method in obj.method(...), and the inner part of a.b.c
        for n in ast.walk(root):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                skip.add(id(n.func))
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Attribute):
                skip.add(id(n.value))
        for node in _post_order(root):
            if not isinstance(node, INTERESTING) or id(node) in skip:
                continue
            if isinstance(node, (ast.Subscript, ast.Attribute)) and not isinstance(node.ctx, ast.Load):
                continue
            if isinstance(node, ast.BinOp) and isinstance(root, ast.BinOp) and node is root \
                    and isinstance(stmt, ast.AugAssign):
                seg = f"{ast.get_source_segment(s, stmt.target)} {OP_SYMBOLS.get(type(stmt.op), '?')} " \
                      f"{ast.get_source_segment(s, stmt.value)}"
            else:
                seg = ast.get_source_segment(s, node)
            if not seg or seg in seen or not is_safe(_mangled(node, cls), env):
                continue
            seen.add(seg)
            try:
                val = describe(eval_node(node, env, cls))[0]
            except Exception as ex:
                out.append((seg, f"{type(ex).__name__}: {ex}  <- this is where it fails", True))
                return out
            out.append((seg, val + _attr_note(node, env, cls), False))
    return out[:10] or None


def _attr_note(node, env, cls=None):
    """For obj.name: say so when the value does NOT live on the object but on its class."""
    if not isinstance(node, ast.Attribute):
        return ""
    try:
        base = eval_node(node.value, env, cls)
        if not user_class(type(base)):
            return ""
        attr = node.attr
        if cls and attr.startswith("__") and not attr.endswith("__"):
            attr = "_" + cls.lstrip("_") + attr
        ok, _, owner = plain_attr(base, attr)
    except Exception:
        return ""
    if ok and owner:
        return (f"     <- not stored on this {type(base).__name__} object: Python found the "
                f"class variable {owner}.{node.attr}")
    return ""


# --- plain-English meaning of the common errors ------------------------------
ERROR_HINTS = {
    "NameError": "Python has no variable with that name at this point. A name only exists after "
                 "the line that creates it has run - check the variable tables (and whether you "
                 "are using the 'before' or 'after' values).",
    "UnboundLocalError": "A variable is used inside a function before it is given a value there. "
                         "Assigning to a name anywhere in a function makes it local to that function.",
    "TypeError": "An operation was used on the wrong kind of value, like str + int, or calling "
                 "something that isn't a function. Check the TYPE column in the variable table.",
    "ValueError": "The type was right but the value wasn't, like int('3.5') or int('abc'). "
                  "Convert in the right order, e.g. int(float('3.5')).",
    "IndexError": "That position doesn't exist. Indexes start at 0 and the last valid one is len(x) - 1.",
    "KeyError": "That key isn't in the dictionary. Use d.get(key) to avoid the crash, or check "
                "with  key in d  first.",
    "ZeroDivisionError": "You can't divide (or use % or //) by zero.",
    "AttributeError": "That kind of value doesn't have that method or attribute. Check its type "
                      "(e.g. a string has .upper(), but an int does not). For an object of your own "
                      "class: an attribute only exists once some line has assigned it (usually in "
                      "__init__), a name starting with __ is really stored as _ClassName__name, and "
                      "a property without a setter can't be assigned to.",
    "FileNotFoundError": "There is no file with that name. (In this study tool open() works on a "
                         "pretend, empty folder - your real files are never touched.)",
    "OverflowError": "Something went past the size it is allowed to have.",
    "NotImplementedError": "This method was left as a placeholder: a subclass is expected to override it.",
    "SyntaxError": "Python can't read this as code. Check quotes, brackets, colons, and = versus ==.",
    "IndentationError": "The indentation is off. Everything inside an if/for/def must be indented the same.",
    "ModuleNotFoundError": "There is no module with that name on this computer (or it is misspelled).",
    "ImportError": "That module or name can't be imported here (it may be blocked by this study tool).",
    "PermissionError": "This study tool blocks that action for safety (for example open()).",
    "RecursionError": "A function kept calling itself with no stopping point (no base case, or one "
                      "that is never reached). Python gives up after about 1000 calls deep.",
    "StopIteration": "There were no more items left to take.",
}


def hint_for(error_text):
    if not error_text:
        return None
    return ERROR_HINTS.get(error_text.split(":")[0].strip())


# --- the Try-it console ------------------------------------------------------
def _compile_console(src):
    """('eval' | 'exec', code object, None) or (None, None, the error)."""
    err = None
    for mode in ("eval", "exec"):
        try:
            return mode, compile(src, "<console>", mode), None
        except SyntaxError as e:
            err = e
        except (ValueError, OverflowError) as e:
            return None, None, e
    return None, None, err


def console_eval(src, ns, input_fn=None):
    """
    Run what the user typed against the namespace `ns` (changed in place, like a real
    console). Returns a dict: out, value, vtype, truth, error, hint, changes, pieces.
    Turn it into display lines with console_report().
    """
    res = {"out": "", "value": None, "vtype": None, "truth": None, "error": None,
           "hint": None, "changes": [], "pieces": None, "holds": None}
    src = textwrap.dedent(src).strip("\n")
    if not src.strip():
        return res
    mode, compiled, err = _compile_console(src)
    if mode is None:
        msg = err.msg if isinstance(err, SyntaxError) else str(err)
        res["error"] = f"{type(err).__name__}: {msg}"
        res["hint"] = hint_for(res["error"])
        return res

    b = ns.get("__builtins__")
    if not isinstance(b, dict) or "__pretend_files__" not in b:
        b = ns["__builtins__"] = sandbox_builtins(make_fake_input([]))
    clock = {"deadline": time.monotonic() + CONSOLE_TIME}
    base_input = input_fn or make_fake_input([])

    def timed_input(prompt=""):  # time spent waiting for the person doesn't count
        t0 = time.monotonic()
        try:
            return base_input(prompt)
        finally:
            clock["deadline"] += time.monotonic() - t0
    b["input"] = timed_input

    before = {k: describe(v) for k, v in list(ns.items()) if not k.startswith("__")}
    if mode == "eval":  # break the expression into pieces BEFORE running it
        try:
            res["pieces"] = expression_evals(src, env=ns)
        except Exception:
            res["pieces"] = None

    buf = io.StringIO()

    def tracer(frame, event, arg):
        if frame.f_code.co_filename not in ("<console>", "<quiz>"):
            return None
        if time.monotonic() > clock["deadline"]:
            raise StopTrace(f"stopped after {CONSOLE_TIME:g} seconds (infinite loop?)")
        if buf.tell() > OUTPUT_LIMIT:
            raise StopTrace("stopped: the code printed too much")
        return tracer

    value, error, shown, truth = None, None, None, None
    old = sys.gettrace()
    try:
        with contextlib.redirect_stdout(buf):
            sys.settrace(tracer)
            try:
                if mode == "eval":
                    value = eval(compiled, ns)
                    if value is not None:  # (inside the time limit: these may run a __repr__ / __bool__)
                        shown = full_repr(value)
                        if not isinstance(value, bool):
                            try:
                                truth = bool(value)
                            except Exception:
                                truth = None
                else:
                    exec(compiled, ns)
            finally:
                sys.settrace(old)
    except StopTrace as e:
        error = str(e)
    except (Exception, SystemExit, KeyboardInterrupt) as e:
        error = f"{type(e).__name__}: {e}"

    after = {k: describe(v) for k, v in list(ns.items()) if not k.startswith("__")}
    res["changes"] = diff_vars(before, after)
    res["out"] = buf.getvalue()
    if error:
        res["error"] = error
        res["hint"] = hint_for(error) or ("The study tool stops code that runs too long." if error.startswith("stopped") else None)
    elif mode == "eval" and value is not None:
        res["value"], res["truth"] = shown, truth
        res["vtype"] = type(value).__name__
        if user_class(type(value)) and not isinstance(value, BaseException):
            res["holds"] = describe(value)[0]
    if res["pieces"] and not error:
        # a piece that "fails" here was just skipped by and/or short-circuiting; and the whole
        # expression is shown as the answer anyway (unless it has a note worth reading).
        # (When the run failed, keep the flagged piece.)
        whole = src.strip()
        res["pieces"] = [p for p in res["pieces"]
                         if not p[2] and (p[0] != whole or "<- not stored" in p[1])] or None
    return res


def console_report(res):
    """Turn a console_eval result into display rows [(text, tag)]. Tags: head, val, dim, out, err, chg."""
    rows = []
    if res["pieces"]:
        rows.append(("Worked out, inside first:", "head"))
        for seg, val, is_err in res["pieces"]:
            rows.append((f"   {seg}  ->  {val}", "err" if is_err else "val"))
    if res["out"]:
        rows.append(("Printed:", "head"))
        for ln in res["out"].rstrip("\n").split("\n"):
            rows.append((f"   | {ln}", "out"))
    if res["value"] is not None:
        rows.append((f"{res['value']}     ({res['vtype']})", "val"))
        if res.get("holds"):
            rows.append((f"what this object holds:  {res['holds']}", "dim"))
        if res["truth"] is not None:
            rows.append((f"(as an if-condition this counts as {res['truth']})", "dim"))
    if res["changes"]:
        rows.append(("Variables changed by your code:", "head"))
        for ch in res["changes"]:
            rows.append(("   " + ch, "chg"))
    if res["error"]:
        rows.append((res["error"], "err"))
        if res["hint"]:
            rows.append(("-> " + res["hint"], "dim"))
    if not rows:
        rows.append(("(ran fine - nothing to show)", "dim"))
    return rows


# --- tracing a whole program --------------------------------------------------
def is_class_body(code_obj):
    """The indented body of a `class` statement runs as a frame of its own, once, to collect the
    methods and class variables. (Unlike a function it has no CO_NEWLOCALS flag.)"""
    return code_obj.co_name != "<module>" and not code_obj.co_flags & 0x02


def frame_label(frame):
    """(name to show, class it belongs to, kind) for a function's frame, e.g.
    ('Circle.area', 'Circle', None). kind is None, 'getter', 'setter', 'deleter',
    'classmethod' or 'staticmethod'. A plain function gives (its name, None, None)."""
    code_obj = frame.f_code
    candidates = []
    if code_obj.co_argcount:
        first = frame.f_locals.get(code_obj.co_varnames[0])
        candidates += list(getattr(first if isinstance(first, type) else type(first), "__mro__", ()))
    candidates += [v for v in list(frame.f_globals.values()) if isinstance(v, type)]
    for k in candidates:
        if not user_class(k):
            continue
        for name, v in list(vars(k).items()):
            if isinstance(v, property):
                for kind, f in (("getter", v.fget), ("setter", v.fset), ("deleter", v.fdel)):
                    if getattr(f, "__code__", None) is code_obj:
                        return f"{k.__name__}.{name}", k.__name__, kind
            elif isinstance(v, (classmethod, staticmethod)):
                if getattr(v.__func__, "__code__", None) is code_obj:
                    return f"{k.__name__}.{name}", k.__name__, type(v).__name__
            elif getattr(v, "__code__", None) is code_obj:
                return f"{k.__name__}.{name}", k.__name__, None
    return code_obj.co_name, None, None


def quiz_depth(frame):
    n = 0
    while frame is not None:
        n += frame.f_code.co_filename == "<quiz>"
        frame = frame.f_back
    return n


def trace_run(src, inputs=(), live=True):
    """Run code, recording every step. Returns (events, output, error_text, note).
    live=True also keeps real copies of the variables for the Try-it console."""
    note, standins = ensure_standins(src)
    lines = src.split("\n")
    events, buf, frame_ids, labels, counter = [], io.StringIO(), {}, {}, [0]
    clock = {"deadline": 0.0, "freeze": 0.0, "cut": False}
    try:
        compiled = compile(src, "<quiz>", "exec")
    except SyntaxError as e:
        for name in standins:
            sys.modules.pop(name, None)
        return [], "", f"SyntaxError: {e.msg} (line {e.lineno})", note

    def frozen(frame, is_module):
        if not live or clock["freeze"] > FREEZE_BUDGET:
            return None, None  # too much copying already: this step just has no console data
        t0 = time.monotonic()
        try:
            return freeze_state(frame, is_module)
        except Exception:
            return None, None
        finally:
            dt = time.monotonic() - t0
            clock["freeze"] += dt
            clock["deadline"] += dt  # copying isn't the program's fault

    def limits():
        if time.monotonic() > clock["deadline"]:
            raise StopTrace(f"stopped after {TIME_LIMIT:g} seconds (infinite loop?)")
        if buf.tell() > OUTPUT_LIMIT:
            raise StopTrace("stopped: the program printed too much")

    def quiet(frame, event, arg):  # keeps the safety limits working where nothing is recorded
        limits()
        return quiet

    def tracer(frame, event, arg):
        code_obj = frame.f_code
        if code_obj.co_filename != "<quiz>":
            return None
        if code_obj.co_name in ("<listcomp>", "<dictcomp>", "<setcomp>", "<genexpr>"):
            return None  # treated as part of the line that contains it
        limits()
        if is_class_body(code_obj):
            return quiet  # a `class` statement is shown as ONE step: the line that defines it
        if clock["cut"]:
            return tracer  # past the step limit: keep running, stop recording
        if event == "call":
            counter[0] += 1
            frame_ids[id(frame)] = counter[0]
            labels[id(frame)] = frame_label(frame)
        if len(events) > STEP_LIMIT:
            if quiz_depth(frame) < RECURSION_DEPTH:
                raise StopTrace(f"stopped after {STEP_LIMIT} steps (infinite loop?)")
            # Runaway recursion ends by itself (RecursionError), so let it: the real ending is
            # worth seeing. Only the recording stops here.
            clock["cut"] = True
            events.append({"kind": "cut", "line": frame.f_lineno, "func": labels.get(id(frame), ("?",))[0],
                           "fid": None, "module": False, "vars": {}, "gvars": None, "pos": buf.tell(),
                           "extra": None, "cond": None, "evals": None, "live": None, "live_g": None})
            return tracer
        if event == "line" and not 0 < frame.f_lineno <= len(lines):
            return tracer  # Python's invisible implicit "return None" (e.g. a comment-only program)
        is_module = code_obj.co_name == "<module>"
        label, cls, kind = ("<module>", None, None) if is_module else \
            labels.get(id(frame), (code_obj.co_name, None, None))
        lineno = frame.f_lineno
        while event == "call" and lineno < len(lines) and lines[lineno - 1].lstrip().startswith("@"):
            lineno += 1  # a decorated method: point at its def line, not at the @decorator
        ev = {"kind": event, "line": lineno, "func": label, "cls": cls, "role": kind,
              "fid": frame_ids.get(id(frame)), "module": is_module,
              "vars": snapshot(frame, is_module),
              "gvars": None if is_module else snapshot(frame, True),
              "pos": buf.tell(), "extra": None, "cond": None, "evals": None}
        ev["live"], ev["live_g"] = frozen(frame, is_module)
        if event == "call" and code_obj.co_argcount:
            # which main-program names point at the very object this method was called on?
            first = frame.f_locals.get(code_obj.co_varnames[0])
            if user_class(type(first)):
                ev["same_as"] = [k for k, v in list(frame.f_globals.items())
                                 if v is first and not k.startswith("__")]
        if event == "return":
            ev["extra"] = describe(arg)[0]
        elif event == "exception":
            ev["extra"] = f"{arg[0].__name__}: {arg[1]}"
        elif event == "line" and 0 < frame.f_lineno <= len(lines):
            try:
                ev["cond"] = condition_info(lines[frame.f_lineno - 1], frame, cls)
                ev["evals"] = expression_evals(lines[frame.f_lineno - 1], frame, cls=cls)
            except Exception:
                pass
        events.append(ev)
        return tracer

    fake_input = make_fake_input(inputs)
    g = {"__name__": "__main__", "__builtins__": sandbox_builtins(fake_input), "input": fake_input}
    error = None
    old = sys.gettrace()
    clock["deadline"] = time.monotonic() + TIME_LIMIT
    with contextlib.redirect_stdout(buf):
        sys.settrace(tracer)
        try:
            exec(compiled, g)
        except StopTrace as e:
            error = f"{e}"
        except (Exception, SystemExit, KeyboardInterrupt) as e:
            error = f"{type(e).__name__}: {e}"
        finally:
            sys.settrace(old)
            for name in standins:  # remove the stand-ins so they don't fool other questions
                sys.modules.pop(name, None)
    return events, buf.getvalue(), error, note


def diff_vars(before, after):
    out = []
    for k, (r, t) in after.items():
        if k not in before:
            out.append(f"{GREEN(k)} = {r}   {DIM('(new ' + t + ')')}")
        elif before[k] != (r, t):
            extra = f"   {DIM('(type ' + before[k][1] + ' -> ' + t + ')')}" if before[k][1] != t else ""
            out.append(f"{YELLOW(k)}: {before[k][0]}  ->  {r}{extra}")
    for k in before:
        if k not in after:
            out.append(f"{RED(k)} deleted")
    return out


def block_verdict(src_lines, header_line, next_event):
    """For an if/elif/while whose condition calls a function: did the block run?
    Decided by whether the next executed line is indented deeper than the header."""
    if not src_lines or header_line > len(src_lines):
        return ""
    header = src_lines[header_line - 1]
    if not (header.strip().startswith(("if ", "elif ", "while ")) and header.strip().endswith(":")):
        return ""
    if next_event["kind"] != "line" or next_event["line"] > len(src_lines):
        return ""

    def indent(s):
        return len(s) - len(s.lstrip())
    ran = indent(src_lines[next_event["line"] - 1]) > indent(header)
    return (GREEN(" -> condition was True, so the indented block runs") if ran
            else RED(" -> condition was False, so the indented block is skipped"))


# Methods Python calls by itself: name -> what the line was doing (reads after "Line N ...")
AUTO_CALLS = {
    "__str__": "needs the object as text (print, str() or an f-string)",
    "__repr__": "needs the object's repr() text",
    "__eq__": "compares objects with ==",
    "__ne__": "compares objects with !=",
    "__lt__": "compares objects with <",
    "__gt__": "compares objects with >",
    "__le__": "compares objects with <=",
    "__ge__": "compares objects with >=",
    "__add__": "adds objects with +",
    "__sub__": "subtracts objects with -",
    "__mul__": "multiplies objects with *",
    "__len__": "asks for len() of the object",
    "__bool__": "tests the object as True / False",
    "__getitem__": "uses [ ] on the object",
    "__setitem__": "assigns through [ ] on the object",
    "__contains__": "uses `in` on the object",
    "__iter__": "starts looping over the object",
    "__next__": "asks the object for its next item",
    "__call__": "calls the object like a function",
    "__enter__": "enters a with-block",
    "__exit__": "leaves a with-block",
    "__hash__": "needs the object's hash",
}


def call_title(e, nxt, src_line=""):
    """Title for a line that makes Python jump into a function / method before it can finish."""
    n = e["line"]
    if nxt["kind"] != "call" or not nxt.get("cls"):
        return f"Line {n} calls a function, so Python runs that function first..."
    label, role = nxt["func"], nxt.get("role")
    name = label.split(".")[-1]
    if role == "getter":
        return f"Line {n} reads the property .{name}, so Python runs its @property method ({label}) first..."
    if role == "setter":
        return f"Line {n} assigns to the property .{name}, so Python runs its @{name}.setter method first..."
    if name == "__init__":
        if "super()" in src_line or ".__init__(" in src_line:
            return f"Line {n} calls the parent's {label} on the SAME object, so Python runs it first..."
        first = next(iter(nxt["vars"].values()), None)
        kind = first[1] if first else nxt["cls"]
        return f"Line {n} creates a new {kind} object, so Python runs {label} on it first..."
    if name in AUTO_CALLS and f".{name}(" not in src_line:
        return f"Line {n} {AUTO_CALLS[name]}, so Python calls {label} automatically..."
    if f"super().{name}(" in src_line:
        return f"Line {n} uses super() to call the PARENT's version ({label}), so Python runs it first..."
    return f"Line {n} calls the method {label}, so Python runs it first..."


def call_note(e):
    """A plain-English note for the step that jumps into a method."""
    if not e.get("cls"):
        return None
    role, name = e.get("role"), e["func"].split(".")[-1]
    first = next(iter(e["vars"].items()), None)  # (parameter name, (text, type))
    if role == "staticmethod":
        return ("A @staticmethod gets no self and no cls: it is an ordinary function that simply "
                "lives inside the class.")
    if role == "classmethod" and first:
        return (f"{first[0]} is the CLASS itself ({first[1][0]}), not one particular object. "
                f"A @classmethod works with class-level data.")
    if role == "getter":
        return (f"This is the @property method. It runs because the code READ .{name} - written "
                f"like a plain attribute, no parentheses.")
    if role == "setter":
        return (f"This is the @{name}.setter method. It runs because the code ASSIGNED to .{name}; "
                f"the new value arrives as the second parameter, so the method can check it first.")
    if not first:
        return None
    if name == "__init__" and "no attributes yet" in first[1][0]:
        return (f"{first[0]} is the brand-new {first[1][1]} object - still empty. The job of __init__ "
                f"is to give it its attributes. Python calls __init__ for you when the object is created.")
    same = e.get("same_as") or []
    who = f" - the very same object the main program calls {' / '.join(same)}" if same else ""
    return f"{first[0]} is the object this method was called on{who}."


def define_note(src_line):
    s = src_line.strip()
    if s.startswith("class ") and s.endswith(":"):
        name = s[6:].split("(")[0].rstrip(":").strip()
        return (f": this defines the class {name}. Python stores its methods and class variables - "
                f"none of the methods runs yet")
    if s.startswith("def ") and s.endswith(":"):
        name = s[4:].split("(")[0].strip()
        return f": this defines the function {name}(). Its body does not run until something calls it"
    return ""


def build_steps(events, output, error, src=None):
    """Turn raw trace events into human-readable steps.
    Each step has "state" (variables AFTER it) and "state0" (BEFORE it) for the Try-it console."""
    src_lines = src.split("\n") if src else []
    steps, pending = [], {}
    module_vars = {}
    exc_frames = set()
    last_exc = None  # (text, event index) - to show a propagating error only once
    cut_pos = next((e["pos"] for e in events if e["kind"] == "cut"), None)
    out_end = len(output) if cut_pos is None else cut_pos  # output belonging to the recorded steps

    def where(e):
        return "main program" if e["module"] else f"{e['func']}()"

    def source(n):
        return src_lines[n - 1] if 0 < n <= len(src_lines) else ""

    def st(ev):  # the real copies of (locals, globals) recorded with an event
        return (ev.get("live"), ev.get("live_g"))

    def changes_of(e, after):
        out = diff_vars(e["vars"], after["vars"])
        if not e["module"] and e.get("gvars") is not None and after.get("gvars") is not None:
            # inside a function, changes it makes to main-program things (a class variable,
            # an object that also has a name out there) would otherwise be invisible
            out += ["(main program)  " + c for c in diff_vars(e["gvars"], after["gvars"])]
        return out

    def mk(e, after, title, changes=None, out="", cond=None, evals=None, hint=None, note=None):
        return {"line": e["line"], "func": e["func"], "title": title, "changes": changes or [],
                "out": out, "vars": after["vars"],
                "globals": None if e["module"] else (after.get("gvars") or module_vars),
                "cond": cond, "evals": evals, "hint": hint, "note": note,
                "state": st(after), "state0": st(e)}

    for i, e in enumerate(events):
        if i in pending:
            steps.append(pending.pop(i))
        if e["module"]:
            module_vars = e["vars"]
        kind = e["kind"]

        if kind == "call":
            if e["module"]:
                continue
            args = ", ".join(f"{k}={v[0]}" for k, v in e["vars"].items())
            what = "method" if e.get("cls") else "function"
            steps.append(mk(e, e, f"Calling {BOLD(e['func'] + '(' + args + ')')} - jumping INTO the {what} "
                                  + DIM("(the arrow sits on its def line)"), note=call_note(e)))

        elif kind == "line":
            exc_frames.discard(e["fid"])  # the frame kept running, so it handled any error
            j = next((k for k in range(i + 1, len(events)) if events[k]["fid"] == e["fid"]), None)
            after = events[j] if j is not None else e
            end = events[j]["pos"] if j is not None else out_end
            deeper = i + 1 < len(events) and events[i + 1]["fid"] != e["fid"]
            if deeper:
                steps.append(mk(e, e, call_title(e, events[i + 1], source(e["line"])),
                                cond=e["cond"], evals=e["evals"]))
                if j is not None:
                    start = events[j - 1]["pos"]
                    pending[j] = mk(e, after, f"Back in {where(e)}: line {e['line']} finishes"
                                              + block_verdict(src_lines, e["line"], after),
                                    changes=changes_of(e, after), out=output[start:end])
            else:
                title = (f"Running line {e['line']} ..." if after["kind"] == "exception"
                         else f"Ran line {e['line']}" + define_note(source(e["line"])))
                steps.append(mk(e, after, title, changes=changes_of(e, after),
                                out=output[e["pos"]:end], cond=e["cond"], evals=e["evals"]))

        elif kind == "exception":
            dup = (last_exc is not None and last_exc[0] == e["extra"] and
                   all(events[k]["kind"] in ("return", "exception")
                       for k in range(last_exc[1] + 1, i)))
            last_exc = (e["extra"], i)
            exc_frames.add(e["fid"])
            if not dup:
                steps.append(mk(e, e, RED(f"Line {e['line']} raised an error -> {e['extra']}"),
                                hint=hint_for(e["extra"])))

        elif kind == "return" and not e["module"]:
            note = None
            if e["fid"] in exc_frames:
                title = RED(f"{e['func']}() stops because of the error")
            else:
                title = f"{e['func']}() is done and RETURNS {BOLD(e['extra'])}"
                if e["func"].endswith(".__init__"):
                    note = ("__init__ always returns None. What the line that created the object gets "
                            "back is the object itself, now with its attributes filled in.")
            steps.append(mk(e, e, title, note=note))

        elif kind == "cut":
            ending = (RED(f"In the end the program stops with an error -> {error}") if error
                      else "In the end the program finishes normally.")
            steps.append({"line": e["line"], "func": e["func"], "changes": [], "vars": {}, "globals": None,
                          "title": f"...and it keeps going the same way. (This tool stops recording after "
                                   f"{STEP_LIMIT} steps.)  {ending}",
                          "out": output[e["pos"]:], "cond": None, "evals": None,
                          "hint": hint_for(error), "note": None, "cut": True,
                          "state": (None, None), "state0": (None, None)})
    return steps


def clip_lines(text, keep=6):
    """The lines of some printed output; a very long one keeps only its start and its end."""
    lines = text.rstrip("\n").split("\n")
    if len(lines) <= 2 * keep + 1:
        return lines
    return lines[:keep] + [f"... ({len(lines) - 2 * keep} more lines) ..."] + lines[-keep:]


def print_vars(snap, heading):
    print(BOLD(heading))
    if not snap:
        print("   " + DIM("(none)"))
    width = max((len(k) for k in snap), default=0)
    for k, (r, t) in snap.items():
        print(f"   {k:<{width}} = {r}   {DIM('(' + t + ')')}")


def print_step(src, steps, k):
    s = steps[k]
    place = "" if s["func"] == "<module>" else MAGENTA(f"   [inside {s['func']}()]")
    print("\n" + BOLD(BLUE(f"=== Step {k + 1} of {len(steps)} ===")) + place)
    show_code(src, s["line"])
    print("\n" + BOLD(">> ") + s["title"])
    if s.get("note"):
        print("   " + DIM("Note: " + s["note"]))
    c = s["cond"]
    if c:
        print(f"   Condition: {BOLD(c['expr'])}")
        for seg, val in c["parts"]:
            if val is None:
                print(f"      {seg}  ->  {DIM('skipped (short-circuit: answer already known)')}")
            else:
                print(f"      {seg}  ->  {val}")
        verdict = GREEN("True -> the indented block RUNS") if c["truth"] else RED("False -> the block is SKIPPED")
        shown = c["value"]
        note = "" if shown in ("True", "False") else DIM(f"  ({shown} counts as {c['truth']})")
        print(f"   Whole condition = {shown}{note}  ->  {verdict}")
    if s.get("evals"):
        print("   Worked out (inside first, using the values from before this line):")
        for seg, val, is_err in s["evals"]:
            print(f"      {seg}  ->  {RED(val) if is_err else val}")
    if s["changes"]:
        print("   Changed:")
        for ch in s["changes"]:
            print("      " + ch)
    if s["out"]:
        print("   Printed:")
        show_output("\n".join(clip_lines(s["out"])), indent="      ")
    if s.get("hint"):
        print("   " + DIM("What this error means: " + s["hint"]))
    print()
    if s.get("cut"):
        return  # the "recording stopped" step has no variables to show
    heading = "Variables now:" if s["func"] == "<module>" else f"Local variables in {s['func']}():"
    print_vars(s["vars"], heading)
    if s.get("globals") is not None:
        print_vars(s["globals"], "Global (main program) variables:")


def read_block(prompt_text):
    """Read lines until a line that says END."""
    print(prompt_text + " Finish with a line that says just  END")
    lines = []
    while True:
        line = ask()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip("\n")


def prompt_inputs(src, default=()):
    """Ask what the user types for input() (only if the code uses it)."""
    if "input(" not in src:
        return []
    shown = ", ".join(repr(v) for v in default) or "nothing"
    typed = ask(f"This code calls input(). What should the user type? "
                f"(Enter = {shown}; separate several with commas): ")
    return parse_inputs(typed) if typed.strip() else list(default)


def cli_console_input(prompt=""):
    """input() for code typed in the terminal Try-it console (the real terminal, not the capture buffer)."""
    out = sys.__stdout__ or sys.stdout
    out.write(str(prompt))
    out.flush()
    return sys.stdin.readline().rstrip("\n")


def cli_try(step):
    """Terminal version of the Try-it console for one step."""
    print("\n" + BOLD("TRY IT YOURSELF") + " - run Python using this step's variables. "
          "Nothing you do here changes the real program.")
    print(DIM("   Type an expression (x + 1, len(name), type(x)) or a statement (x = 5). A line ending in ':'\n"
              "   starts a block (finish it with a blank line).\n"
              "   :vars = list the variables   :before / :after = which values to use\n"
              "   :reset = start over          blank line = back to the steps"))
    which = "after"

    def fresh():
        state = step["state0"] if which == "before" else step["state"]
        if not state or state[0] is None:
            print(DIM("   (no variable data was recorded for this step - starting empty)"))
        else:
            print(DIM(f"   Using the variables from {which.upper()} line {step['line']} ran."))
        return build_namespace(state)

    ns = fresh()
    while True:
        src = ask(CYAN(">>> "))
        if not src.strip():
            return
        cmd = src.strip().lower()
        if cmd in (":before", ":after"):
            which = cmd[1:]
            ns = fresh()
            continue
        if cmd == ":reset":
            ns = fresh()
            continue
        if cmd == ":vars":
            print_vars({k: describe(v) for k, v in ns.items() if not k.startswith("__")},
                       "Variables in this console:")
            continue
        block = [src]
        if src.rstrip().endswith(":"):
            while True:
                more = ask(CYAN("... "))
                if not more.strip():
                    break
                block.append(more)
        res = console_eval("\n".join(block), ns, cli_console_input)
        for text, tag in console_report(res):
            shown = (RED(text) if tag == "err" else DIM(text) if tag == "dim"
                     else BOLD(text) if tag == "head" else text)
            print("   " + shown)


def cli_edit(src, inputs):
    """Terminal version of 'edit the code & re-run'."""
    print("\n" + BOLD("EDIT & RE-RUN") + " - here is the current code:\n")
    show_code(src)
    print("\nPaste a changed copy of the WHOLE thing below (an empty paste cancels).")
    new_src = read_block("")
    if not new_src.strip():
        print("Cancelled.")
        return
    walk_through(new_src, prompt_inputs(new_src, inputs), intro=BOLD("\nStepping through YOUR version:"))


def walk_through(src, inputs, intro=None):
    """Interactive step-by-step view of some code."""
    events, output, error, note = trace_run(src, inputs)
    steps = build_steps(events, output, error, src)
    if intro:
        print(intro)
    if note:
        print(DIM(note))
    if not steps:
        print("\nThere are no steps: no line of this code actually runs" +
              (" (it's all comments)." if not error else "."))
    else:
        print(DIM("\nControls: [Enter] next step   b = back   a = show all remaining\n"
                  "          t = TRY your own Python at this step   e = edit the code & re-run   q = stop"))
        k = 0
        while k < len(steps):
            print_step(src, steps, k)
            cmd = ask(DIM("\n[Enter]/b/a/t/e/q > ")).strip().lower()
            if cmd == "q":
                break
            if cmd == "b":
                k = max(0, k - 1)
            elif cmd == "a":
                for j in range(k + 1, len(steps)):
                    print_step(src, steps, j)
                break
            elif cmd == "t":
                cli_try(steps[k])
            elif cmd == "e":
                cli_edit(src, inputs)
            else:
                k += 1
    print("\n" + BOLD("=== Finished ==="))
    print(BOLD("Full output:"))
    show_output(output)
    if error:
        print(RED(f"   Program crashed with  {error}"))


# ===========================================================================
# Dev mode for one question
# ===========================================================================
def dev_question(q):
    print("\n" + "=" * 70)
    print(BOLD(f"DEV MODE - {label(q)}: ") + q["prompt"])
    if q["demo"]:
        print(DIM("(This is a concept question, so the code below is a demo that shows the idea.)"))
    print()
    show_code(q["code"])
    inputs = list(q["inputs"])
    uses_input = "input(" in q["code"]
    while True:
        if uses_input:
            shown = ", ".join(repr(v) for v in inputs) if inputs else "nothing"
            typed = ask(f"\nThis code calls input(). The quiz's value is {shown}.\n"
                        f"Press Enter to use it, or type your own (separate several with commas): ")
            if typed.strip():
                inputs = parse_inputs(typed)
        walk_through(q["code"], inputs)
        print("\n" + BOLD("Correct answer: ") + GREEN(" / ".join(a.replace("\n", " | ") for a in q["answer"])))
        print(BOLD("Why: ") + q["why"])
        again = ask(DIM("\n[Enter] continue" + ("   r = run again with different input" if uses_input else "")
                        + " > ")).strip().lower()
        if again == "r" and uses_input:
            inputs = list(q["inputs"])
            continue
        break


# ===========================================================================
# Quiz mode
# ===========================================================================
LETTERS = "ABCDEFGH"


# --- remembering missed questions between sessions ----------------------------
# The one file this tool writes: the names of the questions you missed, so you can come back
# to them another day. Midterm and Final each have their own list.
try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _HERE = os.getcwd()
PROGRESS_FILE = os.path.join(_HERE, "IS_4485_study_progress.json")


class Progress:
    def __init__(self, path=None):
        self.path = path or PROGRESS_FILE
        self.data = {key: {} for key in COURSES}
        self.problem = None  # why the last save failed (None = saving works)
        self.load()

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, ValueError):
            return  # no file yet, or it is unreadable: start with empty lists
        missed = raw.get("missed") if isinstance(raw, dict) else None
        for key in COURSES:
            entries = missed.get(key) if isinstance(missed, dict) else None
            if isinstance(entries, dict):
                self.data[key] = {str(k): int(v) for k, v in entries.items()
                                  if isinstance(v, int) and not isinstance(v, bool)}

    def save(self):
        body = {"about": "IS 4485 Python Study Tool - questions you missed, and how many times. "
                         "Safe to delete: the lists just start empty again.",
                "missed": self.data}
        tmp = self.path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(body, f, indent=2)
            os.replace(tmp, self.path)
            self.problem = None
        except OSError as e:
            self.problem = str(e)  # e.g. a read-only folder: the list still works until you close

    def record(self, course, q, correct):
        """Call after every answered or skipped question. Missed -> remembered;
        answered correctly -> it comes off the list."""
        d, name = self.data[course["key"]], label(q)
        if correct:
            if name not in d:
                return
            del d[name]
        else:
            d[name] = d.get(name, 0) + 1
        self.save()

    def missed(self, course):
        """The remembered questions of one course, in exam order."""
        d = self.data[course["key"]]
        return [q for q in course_questions(course) if label(q) in d]

    def count(self, course):
        return len(self.missed(course))

    def times(self, course, q):
        return self.data[course["key"]].get(label(q), 0)

    def clear(self, course):
        self.data[course["key"]] = {}
        self.save()


_PROGRESS = [None]


def progress():
    if _PROGRESS[0] is None or _PROGRESS[0].path != PROGRESS_FILE:
        _PROGRESS[0] = Progress(PROGRESS_FILE)
    return _PROGRESS[0]


def fmt_choice(text, indent=6):
    return text.replace("\n", "\n" + " " * indent)


def yes(prompt, default=True):
    a = ask(prompt + (" [Y/n] " if default else " [y/N] ")).strip().lower()
    return default if not a else a.startswith("y")


def run_quiz(pool, title, course):
    if not pool:
        return
    shuffle_q = yes("Shuffle the question order?")
    shuffle_c = yes("Shuffle the answer letters too (so you can't memorize 'it was C')?")
    order = pool[:]
    if shuffle_q:
        random.shuffle(order)

    score, answered, missed = 0, 0, []
    for idx, q in enumerate(order, 1):
        choices = q["choices"][:]
        if shuffle_c:
            random.shuffle(choices)
        print("\n" + "=" * 70)
        print(BOLD(f"[{idx}/{len(order)}]  {course['name'].upper()}  |  {title}  -  {label(q)}"))
        print(BOLD(q["prompt"]))
        if q["code"] and not q["demo"]:
            print()
            show_code(q["code"])
        if q["inputs"] and not q["demo"]:
            print(DIM("   (the user types: " + ", ".join(repr(v) for v in q["inputs"]) + ")"))
        print()
        for letter, ch in zip(LETTERS, choices):
            print(f"  {letter}) {fmt_choice(ch)}")
        correct_letters = [LETTERS[i] for i, ch in enumerate(choices) if ch in q["answer"]]

        while True:
            guess = ask("\nYour answer (letter, Enter = skip, q = quit): ").strip().upper()
            if guess in ("", "Q") or (len(guess) == 1 and guess in LETTERS[:len(choices)]):
                break
            print("Type one of: " + ", ".join(LETTERS[:len(choices)]))
        if guess == "Q":
            break
        was_saved = progress().times(course, q) > 0
        if guess:
            answered += 1
            if guess in correct_letters:
                score += 1
                print(GREEN("Correct!"))
                if was_saved:
                    print(DIM("(It was on your saved list of missed questions - it has been taken off.)"))
            else:
                missed.append(q)
                print(RED(f"Not quite. The answer is {'/'.join(correct_letters)}."))
        else:
            missed.append(q)
            print(f"Answer: {'/'.join(correct_letters)}")
        progress().record(course, q, bool(guess) and guess in correct_letters)

        if q["code"]:
            events, output, error, note = trace_run(q["code"], q["inputs"], live=False)
            print(BOLD("\nWhen you actually run " + ("the demo code" if q["demo"] else "it") + ":"))
            if q["demo"]:
                show_code(q["code"])
                print()
            show_output(output)
            if error:
                print(RED(f"   -> crashes with {error}"))
        print(BOLD("\nWhy: ") + q["why"])

        cmd = ask(DIM("\n[Enter] next   d = step through it in DEV MODE   q = quit > ")).strip().lower()
        if cmd == "d":
            dev_question(q)
        elif cmd == "q":
            break

    print("\n" + "=" * 70)
    if answered:
        pct = round(100 * score / answered)
        print(BOLD(f"Score: {score} / {answered} answered  ({pct}%)"))
    if missed:
        print("Missed or skipped: " + ", ".join(label(q) for q in missed))
        saved = progress()
        if saved.problem:
            print(DIM(f"(They could not be saved for next time: {saved.problem})"))
        else:
            print(DIM(f"They are saved for later: REVIEW MISSED on the {course['name']} menu "
                      f"now holds {saved.count(course)} question(s)."))
        if yes("Step through the ones you missed in dev mode now?", default=False):
            for q in missed:
                dev_question(q)
                if not yes("Next missed question?"):
                    break


def pick_bonus(course):
    bonus = course["bonus"]
    a = ask(f"Mix in how many bonus questions? (0-{len(bonus)}, Enter = 0): ").strip()
    try:
        n = max(0, min(len(bonus), int(a)))
    except ValueError:
        n = 0
    return random.sample(bonus, n)


def review_missed(course):
    saved = progress()
    pool = saved.missed(course)
    if not pool:
        print(f"\nNo missed {course['name']} questions are saved. Any question you miss or skip in a quiz "
              f"lands here, and leaves again once you answer it correctly.")
        return
    print(f"\n{BOLD('REVIEW MISSED')} - {len(pool)} saved {course['name']} question(s):")
    for q in pool:
        n = saved.times(course, q)
        print(f"   {label(q):<16} {q['prompt'].splitlines()[0][:50]:<52} {DIM('missed ' + str(n) + 'x')}")
    c = ask("\n[Enter] quiz me on these   c = clear this list   b = back > ").strip().lower()
    if c == "c":
        if yes(f"Forget all {len(pool)} saved {course['name']} questions?", default=False):
            saved.clear(course)
            print("Cleared.")
    elif c != "b":
        run_quiz(pool, "REVIEW MISSED", course)


# ===========================================================================
# Menus
# ===========================================================================
def dev_menu(course):
    sets = {str(i): pair for i, pair in enumerate(course["exams"] + [("Bonus", course["bonus"])], 1)}
    print(f"\nDEV MODE ({course['name']}) - which set?")
    for k, (name, qs) in sets.items():
        print(f"  {k}) {name} ({len(qs)})")
    s = ask("> ").strip()
    if s not in sets:
        return
    name, qs = sets[s]
    while True:
        print(f"\n{BOLD(name)}")
        for q in qs:
            first = q["prompt"].split("\n")[0][:48]
            snippet = q["code"].split("\n")[0][:30] if q["code"] and not q["demo"] else "(concept)"
            print(f"  {q['num']:>2}) {first:<50} {DIM(snippet)}")
        pick = ask("\nQuestion number (q = back): ").strip().lower()
        if pick == "q" or not pick:
            return
        try:
            i = int(pick)
            q = next(x for x in qs if x["num"] == i)
        except (ValueError, StopIteration):
            continue
        while True:
            dev_question(q)
            nxt = ask(DIM("n = next question   l = back to list > ")).strip().lower()
            if nxt == "n":
                later = [x for x in qs if x["num"] > q["num"]]
                if not later:
                    break
                q = later[0]
            else:
                break


def playground():
    print("\nPLAYGROUND - paste or type any Python code.")
    src = read_block("")
    if not src:
        return
    walk_through(src, prompt_inputs(src))
    ask(DIM("\n[Enter] back to menu > "))


def course_menu(course):
    """The menu for ONE exam (midterm or final). Returns False when the user quits the program."""
    (name1, quiz1), (name2, quiz2) = course["exams"]
    bonus = course["bonus"]
    while True:
        print("\n" + "=" * 70)
        print(BOLD(f"   IS 4485  -  PYTHON {course['name'].upper()} STUDY"))
        print("=" * 70)
        print(f"  1) {name1:<22} ({len(quiz1)} questions)")
        print(f"  2) {name2:<22} ({len(quiz2)} questions)")
        print(f"  3) {'Bonus questions':<22} ({len(bonus)} harder ones)")
        print(f"  4) {'SUPER TEST':<22} (every {course['name']} question, mixed)")
        print(f"  5) {'REVIEW MISSED':<22} ({progress().count(course)} saved from earlier sessions)")
        print(f"  6) {'DEV MODE':<22} step through any question, and try your own Python in it")
        print(f"  7) {'PLAYGROUND':<22} step through your own code")
        print(f"  b) Back: switch between Midterm and Final")
        print(f"  q) Quit")
        c = ask("> ").strip().lower()
        if c == "1":
            run_quiz(quiz1 + pick_bonus(course), name1, course)
        elif c == "2":
            run_quiz(quiz2 + pick_bonus(course), name2, course)
        elif c == "3":
            run_quiz(list(bonus), "Bonus", course)
        elif c == "4":
            pool = course_questions(course, bonus=yes(f"Include the {len(bonus)} bonus questions?"))
            a = ask(f"How many questions? (Enter = all {len(pool)}): ").strip()
            random.shuffle(pool)
            if a.isdigit() and 0 < int(a) < len(pool):
                pool = pool[:int(a)]
            run_quiz(pool, "SUPER TEST", course)
        elif c == "5":
            review_missed(course)
        elif c == "6":
            dev_menu(course)
        elif c == "7":
            playground()
        elif c == "b":
            return True
        elif c == "q":
            print(course["bye"])
            return False


def main():
    random.seed()
    keys = list(COURSES)
    while True:
        print("\n" + "=" * 70)
        print(BOLD("   IS 4485  -  PYTHON STUDY TOOL"))
        print("=" * 70)
        print("Which exam are you studying for? (They are kept completely separate.)")
        for i, key in enumerate(keys, 1):
            course = COURSES[key]
            n = progress().count(course)
            saved = f"  -  {n} missed question{'' if n == 1 else 's'} saved" if n else ""
            print(f"  {i}) {course['name'].upper():<8} {course_summary(course)}{saved}")
        print(f"  q) Quit")
        c = ask("> ").strip().lower()
        if c == "q":
            print("Good luck!")
            return
        if c.isdigit() and 0 < int(c) <= len(keys):
            if not course_menu(COURSES[keys[int(c) - 1]]):
                return


# ===========================================================================
# GUI (tkinter ships with Python; if it is missing the terminal version is used)
# ===========================================================================
try:
    import tkinter as tk
    from tkinter import font as tkfont
    from tkinter import messagebox, simpledialog, ttk
    HAVE_TK = True
except Exception:  # ImportError, or a broken Tcl install
    HAVE_TK = False

if HAVE_TK:
    t = sys.modules[__name__]  # the GUI code below refers to the engine as `t`
    # palette
    # Every value inside one palette must be unique: switching themes remaps old colors to new ones.
    # (That is why text on colored buttons is "#fefefe", never "#ffffff" - white is LIGHT's CARD color.)
    LIGHT = dict(
        BG="#f4f5f7", CARD="#ffffff", LINE="#d0d5dd", TEXT="#101828", MUTED="#667085", HEAD="#1e3a8a",
        ACCENT="#2563eb", ACCENT_DK="#1d4ed8", GOOD="#15803d", GOOD_BG="#dcfce7", BAD="#b91c1c",
        BAD_BG="#fee2e2", SEL_BG="#dbeafe", CUR_BG="#fff3b0", CHG_BG="#e6f4ea",
        # code colors (modelled on the Colab / Jupyter look of the practice exam)
        SYN_KW="#008000", SYN_KWOP="#aa22ff", SYN_BUILTIN="#2e8b2e", SYN_STR="#ba2121",
        SYN_NUM="#2255dd", SYN_COMMENT="#408080", SYN_DEF="#0000ff",
        B1="#2f6fed", B2="#0d9488", B3="#ea7a12", B4="#7c3aed", B5="#16a34a", B6="#db2777",
        B7="#475569",
    )
    DARK = dict(
        BG="#0d1117", CARD="#161b22", LINE="#30363d", TEXT="#e6edf3", MUTED="#8b949e", HEAD="#79b8ff",
        ACCENT="#388bfd", ACCENT_DK="#1f6feb", GOOD="#3fb950", GOOD_BG="#14301f", BAD="#f85149",
        BAD_BG="#3d1418", SEL_BG="#1c3358", CUR_BG="#4a4210", CHG_BG="#173824",
        SYN_KW="#7ee787", SYN_KWOP="#d2a8ff", SYN_BUILTIN="#56d364", SYN_STR="#ffa198",
        SYN_NUM="#79c0ff", SYN_COMMENT="#7d8590", SYN_DEF="#a5d6ff",
        B1="#2d6cdf", B2="#14a39a", B3="#d9730d", B4="#8957e5", B5="#2ea043", B6="#d12f7d",
        B7="#57606a",
    )
    PALETTES = {"light": LIGHT, "dark": DARK}
    CURRENT = {"name": "light"}


    def apply_palette(name):
        CURRENT["name"] = name
        globals().update(PALETTES[name])  # BG, CARD, TEXT, ... become module-level names


    def system_theme():
        """'dark' if Windows is set to dark app mode, else 'light'."""
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
                return "light" if winreg.QueryValueEx(k, "AppsUseLightTheme")[0] else "dark"
        except Exception:
            return "light"


    apply_palette("light")

    F = {}  # shared fonts (resizing them resizes the whole app)


    def make_fonts(root):
        F["ui"] = tkfont.Font(root=root, family="Segoe UI", size=11)
        F["bold"] = tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold")
        F["h1"] = tkfont.Font(root=root, family="Segoe UI", size=20, weight="bold")
        F["h2"] = tkfont.Font(root=root, family="Segoe UI", size=13, weight="bold")
        F["code"] = tkfont.Font(root=root, family="Consolas", size=12)
        F["codeb"] = tkfont.Font(root=root, family="Consolas", size=12, weight="bold")
        F["codei"] = tkfont.Font(root=root, family="Consolas", size=12, slant="italic")




    def shade(color, factor):
        h = color.lstrip("#")
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * factor))) for c in rgb)


    APP = {"root": None}


    def fit_geometry(win, w, h, min_w=0, min_h=0, x=20, y=20):
        """Size a window in 'logical' pixels: scaled up on high-DPI screens (where the fonts are
        already bigger), and never larger than the screen."""
        s = max(1.0, win.winfo_fpixels("1i") / 96.0)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        # leave room for the title bar and the taskbar (both grow with the display scale)
        width, height = int(min(w * s, sw - 60)), int(min(h * s, sh - 95 * s - y - 20))
        win.geometry(f"{width}x{height}+{x}+{y}")
        if min_w and min_h:
            win.minsize(int(min(min_w * s, width)), int(min(min_h * s, height)))
        return s


    def dpx(widget, n):
        """n logical pixels -> real pixels on this screen (for table column widths)."""
        return int(n * max(1.0, widget.winfo_fpixels("1i") / 96.0))


    def row_height():
        return F["ui"].metrics("linespace") + 10


    def scale_trees(widget, ratio):
        """Keep table columns proportional when the text size changes."""
        if isinstance(widget, ttk.Treeview):
            for col in widget["columns"]:
                c = widget.column(col)
                widget.column(col, width=int(c["width"] * ratio), minwidth=int(c["minwidth"] * ratio))
        for child in widget.winfo_children():
            scale_trees(child, ratio)


    def resize_fonts(delta):
        old = abs(F["ui"].cget("size"))
        for f in F.values():
            f.configure(size=max(8, min(26, abs(f.cget("size")) + delta)))
        new = abs(F["ui"].cget("size"))
        root = APP["root"]
        if root is not None and new != old:
            ttk.Style(root).configure("Treeview", rowheight=row_height())  # taller rows for bigger text
            scale_trees(root, new / old)


    def make_tile(parent, title, subtitle, color_key, command, big=False):
        """A big colored button whose text WRAPS instead of being cut off at large text sizes."""
        col = globals()[color_key]
        tile = tk.Frame(parent, bg=col, cursor="hand2", padx=22 if big else 16, pady=18 if big else 12)
        top = tk.Label(tile, text=title, font=F["h1" if big else "h2"], bg=col, fg="#fefefe",
                       anchor="w", justify="left")
        sub = tk.Label(tile, text=subtitle, font=F["bold"], bg=col, fg="#fefefe", anchor="w", justify="left")
        top.pack(fill="x")
        sub.pack(fill="x")
        parts = (tile, top, sub)

        def paint(factor):
            c = globals()[color_key]
            c = c if factor == 1 else shade(c, factor)
            for w in parts:
                w.configure(bg=c)
        hover = lambda: 0.88 if CURRENT["name"] == "light" else 1.2  # noqa: E731
        for w in parts:
            w.bind("<Button-1>", lambda e: command())
            w.bind("<Enter>", lambda e: paint(hover()))
            w.bind("<Leave>", lambda e: paint(1))
        tile.bind("<Configure>", lambda e: (top.configure(wraplength=max(120, e.width - 40)),
                                            sub.configure(wraplength=max(120, e.width - 40))))
        return tile



    def style_app(root):
        st = ttk.Style(root)
        st.theme_use("clam")
        root.configure(bg=BG)
        hover = 0.86 if CURRENT["name"] == "light" else 1.18
        st.configure(".", background=BG, foreground=TEXT, font=F["ui"], bordercolor=LINE,
                     lightcolor=BG, darkcolor=BG, troughcolor=LINE, focuscolor=BG)
        st.configure("TFrame", background=BG)
        st.configure("Card.TFrame", background=CARD)
        st.configure("TLabel", background=BG, foreground=TEXT, font=F["ui"])
        st.configure("TButton", background=CARD, foreground=TEXT, font=F["ui"], padding=(12, 6),
                     bordercolor=LINE, lightcolor=CARD, darkcolor=CARD)
        st.map("TButton", background=[("active", SEL_BG), ("disabled", BG)],
               foreground=[("disabled", MUTED)])
        st.configure("Accent.TButton", background=ACCENT, foreground="#ffffff", font=F["bold"],
                     padding=(14, 8), bordercolor=ACCENT_DK, lightcolor=ACCENT, darkcolor=ACCENT)
        st.map("Accent.TButton", background=[("active", ACCENT_DK), ("disabled", MUTED)],
               foreground=[("disabled", "#ffffff")])
        for i in range(1, 8):
            col = globals()[f"B{i}"]
            st.configure(f"Big{i}.TButton", background=col, foreground="#ffffff", font=F["h2"],
                         padding=(18, 16), bordercolor=col, lightcolor=col, darkcolor=col)
            st.map(f"Big{i}.TButton", background=[("active", shade(col, hover))])
        st.configure("Treeview", font=F["ui"], rowheight=row_height(), background=CARD, fieldbackground=CARD,
                     foreground=TEXT, bordercolor=LINE)
        st.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
        st.configure("Treeview.Heading", font=F["bold"], background=LINE, foreground=TEXT, relief="flat")
        st.map("Treeview.Heading", background=[("active", SEL_BG)])
        st.configure("TLabelframe", background=BG, bordercolor=LINE)
        st.configure("TLabelframe.Label", background=BG, font=F["bold"], foreground=MUTED)
        for name in ("TEntry", "TSpinbox"):
            st.configure(name, fieldbackground=CARD, foreground=TEXT, insertcolor=TEXT,
                         bordercolor=LINE, arrowcolor=TEXT, background=CARD)
        st.configure("TCheckbutton", background=BG, foreground=TEXT, indicatorbackground=CARD,
                     indicatorforeground=TEXT)
        st.map("TCheckbutton", background=[("active", BG)],
               indicatorbackground=[("selected", ACCENT), ("!selected", CARD)])
        st.configure("TRadiobutton", background=BG, foreground=TEXT, indicatorbackground=CARD,
                     indicatorforeground=TEXT)
        st.map("TRadiobutton", background=[("active", BG)],
               indicatorbackground=[("selected", ACCENT), ("!selected", CARD)])
        st.configure("TMenubutton", background=CARD, foreground=TEXT, bordercolor=LINE,
                     arrowcolor=TEXT, padding=(10, 6))
        st.map("TMenubutton", background=[("active", SEL_BG), ("disabled", BG)],
               foreground=[("disabled", MUTED)])
        st.configure("TScrollbar", background=LINE, troughcolor=BG, bordercolor=BG, arrowcolor=TEXT)
        st.map("TScrollbar", background=[("active", MUTED)])
        st.configure("TScale", background=ACCENT, troughcolor=LINE)
        st.configure("TSeparator", background=LINE)
        st.configure("TPanedwindow", background=BG)
        st.configure("Sash", background=LINE)


    # --- coloring code (tokenize-based, so it matches Python's own idea of a keyword/string) ---
    BUILTIN_NAMES = {n for n in dir(builtins) if n[0].islower() and not keyword.iskeyword(n)}
    WORD_OPS = {"and", "or", "not", "in", "is"}
    STRING_TOKENS = {"STRING", "FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END"}
    SYNTAX_TAGS = ("kw", "kwop", "builtin", "string", "number", "comment", "defname", "gutter")


    def code_tags(txt):
        txt.tag_configure("kw", foreground=SYN_KW, font=F["codeb"])
        txt.tag_configure("kwop", foreground=SYN_KWOP, font=F["codeb"])
        txt.tag_configure("builtin", foreground=SYN_BUILTIN)
        txt.tag_configure("string", foreground=SYN_STR)
        txt.tag_configure("number", foreground=SYN_NUM)
        txt.tag_configure("comment", foreground=SYN_COMMENT, font=F["codei"])
        txt.tag_configure("defname", foreground=SYN_DEF, font=F["codeb"])
        txt.tag_configure("gutter", foreground=MUTED)


    def highlight(txt, src, offset=0):
        """Color the code in `txt`. Line n of src is row n; `offset` = characters before the code
        on each row (the line-number gutter). Works on incomplete code too (colors what it can)."""
        for tag in SYNTAX_TAGS:
            txt.tag_remove(tag, "1.0", "end")
        if offset:
            for row in range(1, src.count("\n") + 2):
                txt.tag_add("gutter", f"{row}.0", f"{row}.{offset}")
        tokens = []
        try:
            for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                tokens.append(tok)
        except (tokenize.TokenError, SyntaxError):
            pass  # unfinished code: keep what was read so far
        prev = ""
        for tok in tokens:
            text, (srow, scol), (erow, ecol) = tok.string, tok.start, tok.end
            kind = tokenize.tok_name.get(tok.type, "")
            tag = None
            if kind == "NAME":
                if prev in ("def", "class"):
                    tag = "defname"
                elif text in WORD_OPS:
                    tag = "kwop"
                elif keyword.iskeyword(text):
                    tag = "kw"
                elif text in BUILTIN_NAMES:
                    tag = "builtin"
                prev = text
            else:
                if kind in ("NL", "NEWLINE", "INDENT", "DEDENT", "COMMENT"):
                    pass
                else:
                    prev = ""
                if kind == "NUMBER":
                    tag = "number"
                elif kind in STRING_TOKENS:
                    tag = "string"
                elif kind == "COMMENT":
                    tag = "comment"
            if not tag:
                continue
            for row in range(srow, erow + 1):
                a = (scol if row == srow else 0) + offset
                if row == erow:
                    txt.tag_add(tag, f"{row}.{a}", f"{row}.{ecol + offset}")
                else:
                    txt.tag_add(tag, f"{row}.{a}", f"{row}.end")


    # --- switching theme: restyle ttk, then remap every color already painted on a widget ---
    COLOR_OPTIONS = ("bg", "fg", "background", "foreground", "highlightbackground", "highlightcolor",
                     "insertbackground", "selectbackground", "selectforeground", "activebackground",
                     "activeforeground", "troughcolor", "disabledforeground")


    def recolor(widget, mapping):
        try:
            keys = widget.keys()
        except Exception:
            keys = []
        for opt in COLOR_OPTIONS:
            if opt in keys:
                try:
                    cur = str(widget.cget(opt)).lower()
                    if cur in mapping:
                        widget.configure(**{opt: mapping[cur]})
                except tk.TclError:
                    pass
        if isinstance(widget, tk.Text):
            for tag in widget.tag_names():
                for opt in ("background", "foreground"):
                    try:
                        cur = str(widget.tag_cget(tag, opt)).lower()
                        if cur in mapping:
                            widget.tag_configure(tag, **{opt: mapping[cur]})
                    except tk.TclError:
                        pass
        if isinstance(widget, ttk.Treeview):
            try:
                cur = str(widget.tag_configure("chg", "background")).lower()
                if cur in mapping:
                    widget.tag_configure("chg", background=mapping[cur])
            except tk.TclError:
                pass
        if getattr(widget, "_theme_btn", False):
            widget.configure(text=theme_button_text())
        for child in widget.winfo_children():
            recolor(child, mapping)


    def theme_button_text():
        return "Light mode" if CURRENT["name"] == "dark" else "Dark mode"


    def set_theme(root, name):
        old, new = PALETTES[CURRENT["name"]], PALETTES[name]
        mapping = {old[k].lower(): new[k] for k in old}
        apply_palette(name)
        style_app(root)
        recolor(root, mapping)


    def ro_text(parent, height, font=None, bg=None, **kw):
        """Read-only Text widget with a scrollbar."""
        box = ttk.Frame(parent)
        kw.setdefault("wrap", "word")
        txt = tk.Text(box, height=height, font=font or F["ui"], bg=bg or CARD, fg=TEXT,
                      insertbackground=TEXT, relief="solid", bd=1, highlightthickness=0,
                      padx=8, pady=6, **kw)
        sb = ttk.Scrollbar(box, command=txt.yview)
        txt.configure(yscrollcommand=sb.set, state="disabled")
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        return box, txt


    def set_text(txt, content, tag=None):
        txt.configure(state="normal")
        txt.delete("1.0", "end")
        txt.insert("end", content, tag or ())
        txt.configure(state="disabled")


    def make_editor(parent, text="", height=None):
        """A code editor: colored as you type, Tab = 4 spaces, Enter keeps the indentation.
        Returns (frame, text_widget). text_widget.schedule() / .recolor() refresh the colors."""
        box = ttk.Frame(parent)
        opts = {"height": height} if height else {}
        ed = tk.Text(box, font=F["code"], bg=CARD, fg=TEXT, insertbackground=TEXT, relief="solid", bd=1,
                     undo=True, padx=8, pady=6, wrap="none", highlightthickness=0, **opts)
        code_tags(ed)
        sb = ttk.Scrollbar(box, command=ed.yview)
        ed.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        ed.pack(side="left", fill="both", expand=True)
        pending = []

        def recolor_editor(_=None):
            pending.clear()
            try:
                highlight(ed, ed.get("1.0", "end-1c"), 0)
            except tk.TclError:  # the window was closed before the timer fired
                pass

        def schedule(_=None):
            if not pending:
                pending.append(ed.after(120, recolor_editor))

        def on_tab(_):
            ed.insert("insert", "    ")
            return "break"

        def on_return(_):  # keep the indentation of the previous line (+4 after a colon)
            line = ed.get("insert linestart", "insert")
            indent = line[:len(line) - len(line.lstrip())]
            if line.rstrip().endswith(":"):
                indent += "    "
            ed.insert("insert", "\n" + indent)
            ed.see("insert")
            schedule()
            return "break"
        ed.bind("<KeyRelease>", schedule)
        ed.bind("<<Paste>>", lambda e: ed.after(20, schedule))
        ed.bind("<Tab>", on_tab)
        ed.bind("<Return>", on_return)
        ed.insert("1.0", text)
        recolor_editor()
        ed.schedule, ed.recolor = schedule, recolor_editor
        return box, ed


    # ===========================================================================
    # TRY IT YOURSELF  (the console inside Dev Mode)
    # ===========================================================================
    class TryPanel(ttk.LabelFrame):
        """A small Python console that runs against the variables of the step being viewed."""

        GREETING = ("Try:  type(x)   len(name)   x + 1   total = 99   or pick something from 'Ideas to try'.\n"
                    "Double-click a variable in the tables to paste its name here.\n"
                    "Enter = run   Shift+Enter = new line   Up = previous command\n\n")

        def __init__(self, parent, win):
            super().__init__(parent, text="TRY IT YOURSELF  -  run your own Python at this step", padding=6)
            self.win = win
            self.step, self.step_no = None, 0
            self.ns, self.have_state, self.dirty = None, False, False
            self.mode = tk.StringVar(value="after")
            self.history, self.hpos = [], 0

            top = ttk.Frame(self)
            top.pack(fill="x")
            ttk.Label(top, text="Values from:").pack(side="left")
            ttk.Radiobutton(top, text="after the line", value="after", variable=self.mode,
                            command=self.on_mode).pack(side="left", padx=(8, 0))
            ttk.Radiobutton(top, text="before it", value="before", variable=self.mode,
                            command=self.on_mode).pack(side="left", padx=8)

            self.note = tk.Label(self, text="", bg=BG, fg=MUTED, font=F["ui"], anchor="w", justify="left")
            self.note.pack(fill="x", pady=(4, 2))
            self.bind("<Configure>", lambda e: self.note.configure(wraplength=max(240, e.width - 24)))

            box, self.log = ro_text(self, 4, font=F["code"])
            box.pack(fill="both", expand=True)
            lg = self.log
            lg.tag_configure("cmd", font=F["codeb"])
            lg.tag_configure("dim", foreground=MUTED)
            lg.tag_configure("head", font=F["bold"], spacing1=3)
            lg.tag_configure("val", font=F["code"])
            lg.tag_configure("out", font=F["code"])
            lg.tag_configure("err", foreground=BAD, font=F["bold"])
            lg.tag_configure("chg", foreground=GOOD)

            row = ttk.Frame(self)
            row.pack(fill="x", pady=(6, 0))
            ttk.Label(row, text=">>>", font=F["codeb"], foreground=ACCENT).pack(side="left", padx=(0, 6), anchor="n")
            ibox, self.input = make_editor(row, "", height=3)
            ibox.pack(side="left", fill="x", expand=True)
            ttk.Button(row, text="Run", style="Accent.TButton", command=self.run).pack(side="left", padx=(8, 0), anchor="n")
            tools = ttk.Frame(self)
            tools.pack(fill="x", pady=(6, 0))
            self.ideas_btn = ttk.Menubutton(tools, text="Ideas to try  v")
            self.menu = tk.Menu(self.ideas_btn, tearoff=0, font=F["code"], bg=CARD, fg=TEXT,
                                activebackground=ACCENT, activeforeground="#fefefe", bd=1, relief="solid")
            self.ideas_btn.configure(menu=self.menu)
            self.ideas_btn.pack(side="left")
            ttk.Button(tools, text="Reset variables", command=lambda: self.reset(note=True)).pack(side="left", padx=8)
            ttk.Button(tools, text="Clear log", command=self.clear).pack(side="left")
            self.input.bind("<Return>", self._on_return)
            self.input.bind("<Shift-Return>", lambda e: (self._newline(), "break")[1])
            self.input.bind("<Up>", lambda e: self._hist(-1))
            self.input.bind("<Down>", lambda e: self._hist(1))

            self.clear()
            self.reset(note=False)

        # --- state -------------------------------------------------------------
        def set_step(self, step, k):
            moved = self.dirty
            self.step, self.step_no = step, k + 1
            self.reset(note=False)
            if moved:
                self._say(f"-- moved to step {self.step_no}: the console now uses THAT step's variables; "
                        f"anything you defined here is gone --\n\n", "dim")
            self._build_ideas()

        def note_rerun(self):
            if self.dirty:
                self._say("-- the program was re-run (new input), so the steps may differ --\n\n", "dim")
                self.dirty = False

        def on_mode(self):
            self.reset(note=True)

        def reset(self, note=True):
            state = None
            if self.step is not None:
                state = self.step["state0"] if self.mode.get() == "before" else self.step["state"]
            self.have_state = bool(state and state[0] is not None)
            self.ns = t.build_namespace(state)
            self.dirty = False
            self._update_note()
            if note:
                self._say("-- variables reset to this step's values --\n\n", "dim")

        def _update_note(self):
            if self.step is None:
                text = "There are no program steps to inspect, but you can still try any Python here."
            elif not self.have_state:
                text = ("No variable data was recorded for this step (the program was too big), "
                        "so the console starts empty.")
            else:
                when = "BEFORE" if self.mode.get() == "before" else "AFTER"
                same = (self.mode.get() == "after")
                text = (f"Step {self.step_no}: using the variables from {when} line {self.step['line']} ran"
                        + (" (the same values as the tables)" if same else " (the values Python had when it started that line)")
                        + ". Your experiments never change the real program.")
            self.note.configure(text=text)

        def clear(self):
            set_text(self.log, "")
            self._say(self.GREETING, "dim")

        def _say(self, text, tag=None):  # (not _w: tkinter uses that name internally)
            self.log.configure(state="normal")
            self.log.insert("end", text, (tag,) if tag else ())
            self.log.configure(state="disabled")
            self.log.see("end")

        # --- ideas menu --------------------------------------------------------
        def _build_ideas(self):
            self.menu.delete(0, "end")
            line_ideas, var_ideas = [], []
            s = self.step
            if s:
                c = s.get("cond")
                if c:
                    line_ideas.append(c["expr"])
                    line_ideas += [seg for seg, v in c["parts"]]
                line_ideas += [seg for seg, v, e in (s.get("evals") or [])]
                for name, (r, tp) in s["vars"].items():
                    if tp in ("function", "module", "class"):
                        continue
                    var_ideas.append(f"type({name})")
                    if tp in ("str", "list", "tuple", "dict", "set"):
                        var_ideas.append(f"len({name})")
                    elif r.startswith(f"<{tp}:"):  # an object of one of the program's own classes
                        var_ideas.append(f"vars({name})")
            seen = set()

            def add(group, header, mode):
                items = [x for x in dict.fromkeys(group) if x not in seen][:10]
                if not items:
                    return
                self.menu.add_command(label=header, state="disabled")
                for text in items:
                    seen.add(text)
                    self.menu.add_command(label="   " + text.replace("\n", " "),
                                          command=lambda tx=text, m=mode: self.try_idea(tx, m))
            add(line_ideas, "From this line (uses the BEFORE values):", "before")
            add(var_ideas, "About the variables:", "after")
            self.ideas_btn.state(["!disabled"] if self.menu.index("end") is not None else ["disabled"])

        def try_idea(self, text, mode):
            s = self.step
            if s and self.mode.get() != mode and s["state"][0] is not s["state0"][0]:
                self.mode.set(mode)
                self.reset(note=False)
            self.input.delete("1.0", "end")
            self.input.insert("1.0", text)
            self.input.recolor()
            self.run()

        def insert_text(self, text):
            self.input.insert("insert", text)
            self.input.recolor()
            self.input.focus_set()

        # --- typing ------------------------------------------------------------
        def _newline(self):
            ed = self.input
            line = ed.get("insert linestart", "insert")
            indent = line[:len(line) - len(line.lstrip())]
            if line.rstrip().endswith(":"):
                indent += "    "
            ed.insert("insert", "\n" + indent)
            ed.see("insert")
            ed.schedule()

        def _on_return(self, event):
            ed = self.input
            src = ed.get("1.0", "end-1c")
            if not src.strip():
                return "break"
            cur = ed.get("insert linestart", "insert lineend")
            incomplete = False
            try:
                incomplete = codeop.compile_command(src, "<console>", "exec") is None
            except (SyntaxError, ValueError, OverflowError):
                pass
            if cur.strip() and (incomplete or cur.rstrip().endswith(":") or cur[:1] in (" ", "\t")):
                self._newline()  # still typing a block / bracket: keep going
            else:
                self.run()
            return "break"

        def _hist(self, step):
            ed = self.input
            if "\n" in ed.get("1.0", "end-1c").strip("\n"):
                return None  # several lines: the arrow keys just move the cursor
            if not self.history:
                return "break"
            self.hpos = max(0, min(len(self.history), self.hpos + step))
            ed.delete("1.0", "end")
            if self.hpos < len(self.history):
                ed.insert("1.0", self.history[self.hpos])
            ed.schedule()
            return "break"

        # --- running -----------------------------------------------------------
        def run(self):
            src = self.input.get("1.0", "end-1c")
            if not src.strip():
                return
            if not self.history or self.history[-1] != src:
                self.history.append(src)
            self.hpos = len(self.history)
            res = t.console_eval(src, self.ns, self.win.ask_input)
            if res["changes"]:
                self.dirty = True
            self.show(src, res)
            self.input.delete("1.0", "end")
            self.input.schedule()
            self.input.focus_set()

        def show(self, src, res):
            lines = src.strip("\n").split("\n")
            where = ""
            if self.step is not None and self.have_state:
                where = f"      [step {self.step_no}, {self.mode.get()} line {self.step['line']}]"
            self._say(">>> " + lines[0], "cmd")
            self._say(where + "\n", "dim")
            for extra in lines[1:]:
                self._say("... " + extra + "\n", "cmd")
            for text, tag in t.console_report(res):
                self._say("   " + text + "\n", tag)
            self._say("\n")


    # ===========================================================================
    # EDIT THE CODE & RE-RUN
    # ===========================================================================
    class EditDialog(tk.Toplevel):
        """Change a question's code and step through your own version."""

        def __init__(self, win):
            super().__init__(win)
            self.win = win
            self.title("Edit the code  -  what if...?")
            fit_geometry(self, 780, 600, 520, 420, x=60, y=60)
            self.configure(bg=BG)
            f = ttk.Frame(self, padding=14)
            f.pack(fill="both", expand=True)
            ttk.Label(f, text="Edit the code", font=F["h2"], foreground=HEAD).pack(anchor="w")
            msg = tk.Label(f, text="Change anything, then step through YOUR version in a new Dev Mode window "
                                   "(this one stays open so you can compare). Try a different value, swap an "
                                   "operator, or break it on purpose - the error messages teach a lot.",
                           bg=BG, fg=MUTED, font=F["ui"], anchor="w", justify="left", wraplength=720)
            msg.pack(fill="x", pady=(2, 8))
            f.bind("<Configure>", lambda e: msg.configure(wraplength=max(300, e.width - 30)))
            box, self.ed = make_editor(f, win.src)
            box.pack(fill="both", expand=True)
            row = ttk.Frame(f)
            row.pack(fill="x", pady=(10, 0))
            ttk.Label(row, text="If it uses input(), the user types:").pack(side="left")
            self.entry = ttk.Entry(row, width=26, font=F["code"])
            self.entry.insert(0, ", ".join(win.inputs))
            self.entry.pack(side="left", padx=8)
            btns = ttk.Frame(f)
            btns.pack(fill="x", pady=(10, 0))
            ttk.Button(btns, text="Step through my version  (Ctrl+Enter)", style="Accent.TButton",
                       command=self.go).pack(side="left")
            ttk.Button(btns, text="Reset to original", command=self.reset).pack(side="left", padx=8)
            ttk.Button(btns, text="Close", command=self.destroy).pack(side="right")
            self.bind("<Escape>", lambda e: self.destroy())
            self.bind("<Control-Return>", lambda e: self.go())
            self.ed.focus_set()

        def reset(self):
            self.ed.delete("1.0", "end")
            self.ed.insert("1.0", self.win.src)
            self.ed.recolor()

        def go(self):
            src = self.ed.get("1.0", "end-1c").strip("\n")
            if not src.strip():
                return
            base = self.win.heading
            if not base.startswith("My version"):
                base = "My version  -  " + base
            DevWindow(self.win.app, base, src, parse_inputs(self.entry.get()))


    # ===========================================================================
    # DEV MODE WINDOW
    # ===========================================================================
    class DevWindow(tk.Toplevel):
        def __init__(self, app, heading, src, inputs, q=None):
            super().__init__(app.root)
            self.app, self.src, self.q, self.heading = app, src, q, heading
            self.inputs = list(inputs)
            self.uses_input = "input(" in src
            self.k = 0
            self.steps, self.output, self.error = [], "", None
            self._scale_lock = False
            self.playing = False
            self.title("Dev Mode  -  " + heading)
            fit_geometry(self, 1320, 900, 900, 600)
            self.configure(bg=BG)
            self._build(heading)
            self.bind("<Right>", lambda e: self._key(self.next))
            self.bind("<space>", lambda e: self._key(self.next))
            self.bind("<Return>", lambda e: self._key(self.next))
            self.bind("<Left>", lambda e: self._key(self.prev))
            self.bind("<BackSpace>", lambda e: self._key(self.prev))
            self.bind("<Home>", lambda e: self._key(lambda: self.go(0)))
            self.bind("<End>", lambda e: self._key(lambda: self.go(len(self.steps) - 1)))
            self.bind("<Escape>", lambda e: self.destroy())
            self.bind("<Control-equal>", lambda e: resize_fonts(1))
            self.bind("<Control-minus>", lambda e: resize_fonts(-1))
            self.rerun()
            self.lift()
            self.focus_force()

        # --- layout ------------------------------------------------------------
        def _build(self, heading):
            top = ttk.Frame(self, padding=(14, 10, 14, 4))
            top.pack(fill="x")
            self.app.theme_button(top).pack(side="right", padx=(8, 0))
            ttk.Button(top, text="A+", width=3, command=lambda: resize_fonts(1)).pack(side="right", padx=2)
            ttk.Button(top, text="A-", width=3, command=lambda: resize_fonts(-1)).pack(side="right", padx=2)
            ttk.Button(top, text="Edit the code & re-run", command=self.open_editor).pack(side="right", padx=8)
            if self.q:
                ttk.Button(top, text="Show answer", command=self.show_answer).pack(side="right")
            head = tk.Label(top, text=heading, font=F["h2"], bg=BG, fg=HEAD, anchor="w", justify="left",
                            wraplength=560)
            head.pack(side="left", fill="x", expand=True)
            top.bind("<Configure>", lambda e: head.configure(wraplength=max(260, e.width - 560)))

            ttk.Label(self, text="Keys:  Right / Space = next step    Left = back    Esc = close        "
                                 "Use the TRY IT YOURSELF box (bottom right) to test your own Python at any step.",
                      foreground=MUTED).pack(anchor="w", padx=14)
            if self.uses_input:
                row = ttk.Frame(self, padding=(14, 2, 14, 6))
                row.pack(fill="x")
                ttk.Label(row, text="This code calls input().  The user types:").pack(side="left")
                self.entry = ttk.Entry(row, width=30, font=F["code"])
                self.entry.insert(0, ", ".join(self.inputs))
                self.entry.pack(side="left", padx=8)
                self.entry.bind("<Return>", lambda e: self.rerun_with_entry())
                ttk.Button(row, text="Run with this value", style="Accent.TButton",
                           command=self.rerun_with_entry).pack(side="left")
                ttk.Label(row, text="(several input() calls? separate with commas)",
                          foreground=MUTED).pack(side="left", padx=10)

            # bottom controls first so they never get squeezed out
            bar = ttk.Frame(self, padding=(14, 8))
            bar.pack(side="bottom", fill="x")
            self.btn_first = ttk.Button(bar, text="|<", width=4, command=lambda: self.go(0))
            self.btn_prev = ttk.Button(bar, text="<  Back", command=self.prev)
            self.btn_next = ttk.Button(bar, text="Next step  >", style="Accent.TButton", command=self.next)
            self.btn_last = ttk.Button(bar, text=">|", width=4, command=lambda: self.go(len(self.steps) - 1))
            self.btn_play = ttk.Button(bar, text="Auto-play", command=self.toggle_play)
            for b in (self.btn_first, self.btn_prev, self.btn_next, self.btn_last, self.btn_play):
                b.pack(side="left", padx=3)
            self.scale = ttk.Scale(bar, from_=0, to=1, orient="horizontal", command=self._on_scale)
            self.scale.pack(side="left", fill="x", expand=True, padx=14)
            self.counter = ttk.Label(bar, text="", font=F["bold"])
            self.counter.pack(side="left")

            main = ttk.PanedWindow(self, orient="horizontal")
            main.pack(fill="both", expand=True, padx=14, pady=4)

            left = ttk.Frame(main)
            main.add(left, weight=2)
            ttk.Label(left, text="CODE", foreground=MUTED, font=F["bold"]).pack(anchor="w")
            box, self.code = ro_text(left, 8, font=F["code"], wrap="none", width=36)
            self.code.configure(wrap="none")
            self.code.tag_configure("cur", background=CUR_BG)
            code_tags(self.code)
            box.pack(fill="both", expand=True)
            ttk.Label(left, text="PROGRAM OUTPUT SO FAR", foreground=MUTED, font=F["bold"]).pack(anchor="w", pady=(8, 0))
            obox, self.out = ro_text(left, 5, font=F["code"], width=36)
            self.out.tag_configure("err", foreground=BAD)
            obox.pack(fill="x")

            # right side: explanation / variables / console, stacked in a draggable column
            right = ttk.PanedWindow(main, orient="vertical")
            main.add(right, weight=3)

            top_r = ttk.Frame(right)
            right.add(top_r, weight=2)  # (weights: extra height goes mostly to the console)
            self.title_lbl = tk.Label(top_r, text="", font=F["h2"], bg=BG, fg=TEXT, anchor="w", justify="left", wraplength=640)
            self.title_lbl.pack(fill="x", pady=(0, 6))
            top_r.bind("<Configure>", lambda e: self.title_lbl.configure(wraplength=max(300, e.width - 20)))
            ebox, self.explain = ro_text(top_r, 4, width=40)
            self.explain.tag_configure("h", font=F["bold"], spacing1=6)
            self.explain.tag_configure("code", font=F["code"])
            self.explain.tag_configure("ok", foreground=GOOD, font=F["bold"])
            self.explain.tag_configure("bad", foreground=BAD, font=F["bold"])
            self.explain.tag_configure("dim", foreground=MUTED)
            ebox.pack(fill="both", expand=True)

            mid_r = ttk.Frame(right)
            right.add(mid_r, weight=1)
            self.vars_frame = ttk.LabelFrame(mid_r, text="Variables now", padding=4)
            self.vars_frame.pack(fill="both", expand=True, pady=(6, 0))
            self.tree = self._make_tree(self.vars_frame, height=3)
            self.glob_frame = ttk.LabelFrame(mid_r, text="Global (main program) variables", padding=4)
            self.glob_tree = self._make_tree(self.glob_frame, height=2)

            bot_r = ttk.Frame(right)
            right.add(bot_r, weight=5)
            self.try_panel = TryPanel(bot_r, self)
            self.try_panel.pack(fill="both", expand=True, pady=(6, 0))

        def _make_tree(self, parent, height=4):
            tree = ttk.Treeview(parent, columns=("name", "value", "type"), show="headings", height=height)
            for col, w, txt, stretch in (("name", 90, "Name", False), ("value", 200, "Value", True),
                                         ("type", 95, "Type", False)):
                w = dpx(tree, w)
                tree.heading(col, text=txt, anchor="w")
                tree.column(col, width=w, minwidth=w if not stretch else dpx(tree, 60), anchor="w", stretch=stretch)
            tree.tag_configure("chg", background=CHG_BG)
            tree.pack(fill="both", expand=True)
            tree.bind("<Double-1>", lambda e, tr=tree: self._paste_var(tr, e))
            return tree

        def _paste_var(self, tree, event):
            row = tree.identify_row(event.y)
            if row:
                self.try_panel.insert_text(tree.item(row, "values")[0])

        # --- running -----------------------------------------------------------
        def rerun_with_entry(self):
            self.inputs = parse_inputs(self.entry.get())
            self.rerun()

        def rerun(self):
            self.playing = False
            self.btn_play.configure(text="Auto-play")
            events, self.output, self.error, note = t.trace_run(self.src, self.inputs)
            self.steps = t.build_steps(events, self.output, self.error, self.src)
            self.cum = []
            acc = ""
            for s in self.steps:
                acc += s["out"]
                self.cum.append(acc)
            self.code.configure(state="normal")
            self.code.delete("1.0", "end")
            for n, line in enumerate(self.src.split("\n"), 1):
                self.code.insert("end", f"{n:>3} | {line}\n")
            highlight(self.code, self.src, 6)
            self.code.configure(state="disabled")
            n = len(self.steps)
            self.scale.configure(to=max(1, n - 1))
            self.k = 0
            self.try_panel.note_rerun()
            if n == 0:
                self._render_empty()
            else:
                self.render()

        def _render_empty(self):
            self.title_lbl.configure(text="No steps - no line of this code actually runs", fg=MUTED)
            msg = self.error or "(it is all comments, so Python does nothing)"
            set_text(self.explain, msg, "bad" if self.error else "dim")
            set_text(self.out, self.output or "(nothing printed)")
            self.counter.configure(text="0 / 0")
            for tr in (self.tree, self.glob_tree):
                tr.delete(*tr.get_children())
            self.try_panel.set_step(None, -1)

        # --- navigation --------------------------------------------------------
        def _typing(self):
            try:
                w = self.focus_get()
            except KeyError:
                return False
            return isinstance(w, tk.Entry) or w is self.try_panel.input

        def _key(self, fn):
            if self._typing():
                return
            fn()

        def go(self, k):
            if not self.steps:
                return
            self.k = max(0, min(len(self.steps) - 1, k))
            self.render()

        def next(self):
            if self.steps and self.k < len(self.steps) - 1:
                self.go(self.k + 1)
            else:
                self.playing = False
                self.btn_play.configure(text="Auto-play")

        def prev(self):
            self.go(self.k - 1)

        def _on_scale(self, v):
            if not self._scale_lock and self.steps:
                self.go(int(round(float(v))))

        def toggle_play(self):
            self.playing = not self.playing
            self.btn_play.configure(text="Pause" if self.playing else "Auto-play")
            if self.playing:
                if self.k >= len(self.steps) - 1:
                    self.go(0)
                self._tick()

        def _tick(self):
            if self.playing and self.winfo_exists():
                self.next()
                if self.playing:
                    self.after(900, self._tick)

        # --- helpers used by the Try-it panel ----------------------------------
        def ask_input(self, prompt=""):
            """What input() does inside the Try-it console: ask in a small dialog."""
            value = simpledialog.askstring("input() wants a value", str(prompt) or "Type a value:", parent=self)
            value = "" if value is None else value
            print(f"{prompt}{value}")  # shows up in the console's "Printed" lines
            return value

        def open_editor(self):
            EditDialog(self)

        # --- drawing -----------------------------------------------------------
        def render(self):
            s, k, n = self.steps[self.k], self.k, len(self.steps)
            self._scale_lock = True
            self.scale.set(k)
            self._scale_lock = False
            self.counter.configure(text=f"Step {k + 1} / {n}")
            self.btn_prev.state(["!disabled"] if k > 0 else ["disabled"])
            self.btn_first.state(["!disabled"] if k > 0 else ["disabled"])
            self.btn_next.state(["!disabled"] if k < n - 1 else ["disabled"])
            self.btn_last.state(["!disabled"] if k < n - 1 else ["disabled"])

            self.code.configure(state="normal")
            self.code.tag_remove("cur", "1.0", "end")
            self.code.tag_add("cur", f"{s['line']}.0", f"{s['line']}.0 lineend+1c")
            self.code.configure(state="disabled")
            self.code.see(f"{s['line']}.0")

            place = "" if s["func"] == "<module>" else f"   [inside {s['func']}()]"
            bad = "error" in s["title"] or "because of the error" in s["title"]
            self.title_lbl.configure(text=s["title"] + place, fg=BAD if bad else TEXT)

            ex = self.explain
            ex.configure(state="normal")
            ex.delete("1.0", "end")
            c = s["cond"]
            if c:
                ex.insert("end", "Condition:  ", "h")
                ex.insert("end", c["expr"] + "\n", "code")
                for seg, val in c["parts"]:
                    if val is None:
                        ex.insert("end", f"    {seg}  ->  skipped (short-circuit: the answer was already known)\n", "dim")
                    else:
                        ex.insert("end", f"    {seg}  ->  {val}\n", "code")
                ok = c["truth"]
                shown = c["value"]
                extra = "" if shown in ("True", "False") else f"   ({shown} counts as {ok})"
                ex.insert("end", f"  Whole condition = {shown}{extra}  ->  ", "code")
                ex.insert("end", "True: the indented block RUNS\n" if ok else "False: the block is SKIPPED\n",
                          "ok" if ok else "bad")
            if s.get("note"):
                ex.insert("end", s["note"] + "\n")
            if s.get("evals"):
                ex.insert("end", "Worked out (inside first, using the values from before this line):\n", "h")
                for seg, val, is_err in s["evals"]:
                    ex.insert("end", f"    {seg}  ->  {val}\n", "bad" if is_err else "code")
            if s["changes"]:
                ex.insert("end", "Changed:\n", "h")
                for ch in s["changes"]:
                    ex.insert("end", "    " + ch + "\n", "code")
            if s["out"]:
                ex.insert("end", "This step printed:\n", "h")
                for ln in t.clip_lines(s["out"]):
                    ex.insert("end", "    | " + ln + "\n", "code")
            if s.get("hint"):
                ex.insert("end", "What this error means:\n", "h")
                ex.insert("end", "    " + s["hint"] + "\n")
            if not (c or s.get("evals") or s["changes"] or s["out"] or s.get("hint") or s.get("note")):
                ex.insert("end", "Nothing changes on this step.", "dim")
            ex.configure(state="disabled")

            prev = {}
            if k > 0 and self.steps[k - 1]["func"] == s["func"]:
                prev = self.steps[k - 1]["vars"]
            self._fill(self.tree, s["vars"], prev)
            self.vars_frame.configure(text="Variables now" if s["func"] == "<module>"
                                      else f"Local variables in {s['func']}()")
            if s.get("globals") is not None:
                self.glob_frame.pack(fill="both", expand=True, pady=(8, 0))
                self._fill(self.glob_tree, s["globals"], None)
            else:
                self.glob_frame.pack_forget()

            out = self.cum[k]
            self.out.configure(state="normal")
            self.out.delete("1.0", "end")
            self.out.insert("end", out if out else "(nothing printed yet)")
            if k == n - 1 and self.error:
                self.out.insert("end", f"\n[program crashed: {self.error}]", "err")
            self.out.configure(state="disabled")
            self.out.see("end")

            self.try_panel.set_step(s, k)

        @staticmethod
        def _fill(tree, snap, prev):
            tree.delete(*tree.get_children())
            for name, (r, tp) in snap.items():
                changed = prev is not None and prev.get(name) != (r, tp)
                tree.insert("", "end", values=(name, r, tp), tags=("chg",) if changed else ())

        def show_answer(self):
            q = self.q
            ans = "  /  ".join(a.replace("\n", " | ") for a in q["answer"])
            messagebox.showinfo("Answer", f"Correct answer:\n{ans}\n\nWhy:\n{q['why']}", parent=self)


    # ===========================================================================
    # MAIN APP
    # ===========================================================================
    class App:
        def __init__(self):
            try:
                import ctypes
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                pass
            self.root = tk.Tk()
            self.root.title("IS 4485 - Python Study Tool")
            self.course = None  # the exam being studied: t.COURSES["midterm"] or ["final"]
            fit_geometry(self.root, 1080, 820, 820, 640, x=40, y=30)
            self.root.report_callback_exception = self._report
            APP["root"] = self.root
            apply_palette(system_theme())  # start in whatever Windows is set to
            make_fonts(self.root)
            style_app(self.root)
            self.mode = "home"
            self.frame = None
            self.wrap_labels = []
            self.shuffle_q = tk.BooleanVar(value=True)
            self.shuffle_c = tk.BooleanVar(value=True)
            self.bonus_n = tk.IntVar(value=0)
            self.super_bonus = tk.BooleanVar(value=True)
            self.super_n = tk.IntVar(value=0)
            self.root.bind("<Key>", self._on_key)
            self.root.bind("<F2>", lambda e: self.open_dev())
            self.root.bind("<Control-equal>", lambda e: resize_fonts(1))
            self.root.bind("<Control-minus>", lambda e: resize_fonts(-1))
            self.root.bind("<Configure>", self._on_resize)
            self.show_start()

        # --- helpers -----------------------------------------------------------
        def _report(self, exc, val, tb):
            """Show an unexpected error in a dialog instead of dying silently."""
            import traceback
            detail = "".join(traceback.format_exception(exc, val, tb))
            try:
                messagebox.showerror("Something went wrong",
                                     "The app hit an unexpected error but is still running.\n\n" + detail[-1500:])
            except Exception:
                pass

        def theme_button(self, parent):
            btn = ttk.Button(parent, text=theme_button_text(), command=self.toggle_theme)
            btn._theme_btn = True  # recolor() keeps its label ("Dark mode"/"Light mode") up to date
            return btn

        def toggle_theme(self):
            set_theme(self.root, "light" if CURRENT["name"] == "dark" else "dark")

        def clear(self):
            if self.frame is not None:
                self.frame.destroy()
            self.frame = ttk.Frame(self.root, padding=(24, 16))
            self.frame.pack(fill="both", expand=True)
            self.wrap_labels = []

        def wlabel(self, parent, text, font=None, fg=None, bg=None, **kw):
            lbl = tk.Label(parent, text=text, font=font or F["ui"], fg=fg or TEXT, bg=bg or BG,
                           justify="left", anchor="w", **kw)
            self.wrap_labels.append(lbl)
            lbl.configure(wraplength=max(300, self.root.winfo_width() - 90))
            return lbl

        def _on_resize(self, e):
            if e.widget is self.root:
                for lbl in self.wrap_labels:
                    try:
                        lbl.configure(wraplength=max(300, e.width - 90))
                    except tk.TclError:
                        pass

        def _typing(self):
            return isinstance(self.root.focus_get(), (tk.Text, tk.Entry, ttk.Entry, tk.Spinbox, ttk.Spinbox))

        def _on_key(self, e):
            if self.mode != "quiz" or self._typing():
                return
            ch = e.char.upper()
            if not self.answered and ch and ch in t.LETTERS[:len(self.cur_choices)]:
                self.select(t.LETTERS.index(ch))
            elif e.keysym in ("Return", "KP_Enter"):
                (self.next_q if self.answered else self.submit)()

        # --- start: which exam? --------------------------------------------------
        def show_start(self):
            self.mode = "start"
            self.course = None
            self.root.title("IS 4485 - Python Study Tool")
            self.clear()
            f = self.frame
            head = ttk.Frame(f)
            head.pack(fill="x")
            ttk.Label(head, text="IS 4485  -  Python Study Tool", font=F["h1"],
                      foreground=HEAD).pack(side="left")
            self.theme_button(head).pack(side="right")
            ttk.Label(f, text="Which exam are you studying for?", font=F["h2"]).pack(anchor="w", pady=(22, 4))
            self.wlabel(f, "The two are kept completely separate. Each has its own practice exams, bonus "
                           "questions, Super Test, Dev Mode browser and saved list of missed questions - "
                           "nothing from one ever shows up in the other.", fg=MUTED).pack(fill="x", pady=(0, 14))
            grid = ttk.Frame(f)
            grid.pack(fill="x")
            for c in range(2):
                grid.columnconfigure(c, weight=1, uniform="a")
            saved = t.progress()
            for i, (key, color) in enumerate((("midterm", "B1"), ("final", "B4"))):
                course = t.COURSES[key]
                n = saved.count(course)
                lines = [f"{name}  -  {len(qs)} questions" for name, qs in course["exams"]]
                lines.append(f"{len(course['bonus'])} bonus questions")
                lines.append("")
                lines.append(f"{n} missed question{'' if n == 1 else 's'} saved for review" if n
                             else "No missed questions saved yet")
                make_tile(grid, course["name"].upper(), "\n".join(lines), color,
                          lambda k=key: self.open_course(k), big=True).grid(row=0, column=i, sticky="nsew",
                                                                           padx=6, pady=6)
            ttk.Label(f, text="You can switch between them at any time with the \"Switch exam\" button.",
                      foreground=MUTED).pack(anchor="w", pady=(14, 0))

        def open_course(self, key):
            self.course = t.COURSES[key]
            self.bonus_n.set(0)
            self.super_n.set(0)
            self.show_home()

        # --- home (of ONE exam) ------------------------------------------------
        def show_home(self):
            if self.course is None:
                return self.show_start()
            self.mode = "home"
            self.clear()
            course = self.course
            (name1, quiz1), (name2, quiz2) = course["exams"]
            bonus = course["bonus"]
            self.root.title(f"IS 4485 - Python Study Tool - {course['name']}")
            f = self.frame
            head = ttk.Frame(f)
            head.pack(fill="x")
            ttk.Label(head, text=f"IS 4485  -  Python {course['name']} Study", font=F["h1"],
                      foreground=HEAD).pack(side="left")
            self.theme_button(head).pack(side="right")
            other = next(c["name"] for c in t.COURSES.values() if c is not course)
            ttk.Button(head, text=f"Switch exam  ({other})", command=self.show_start).pack(side="right", padx=8)
            ttk.Label(f, text="Take the exams, and press F2 on any question to step through its code in Dev Mode "
                              "- then run your own Python inside it.",
                      foreground=MUTED).pack(anchor="w", pady=(2, 12))

            opts = ttk.LabelFrame(f, text="Quiz options", padding=10)
            opts.pack(fill="x")
            ttk.Checkbutton(opts, text="Shuffle question order", variable=self.shuffle_q).grid(row=0, column=0, sticky="w", padx=6)
            ttk.Checkbutton(opts, text="Shuffle answer letters", variable=self.shuffle_c).grid(row=0, column=1, sticky="w", padx=6)
            ttk.Label(opts, text="Mix bonus questions into the practice exams:").grid(row=0, column=2, padx=(20, 4))
            ttk.Spinbox(opts, from_=0, to=len(bonus), width=4, textvariable=self.bonus_n).grid(row=0, column=3)
            ttk.Checkbutton(opts, text="Super Test includes bonus", variable=self.super_bonus).grid(row=1, column=0, sticky="w", padx=6, pady=(6, 0))
            ttk.Label(opts, text="Super Test: number of questions (0 = all):").grid(row=1, column=2, padx=(20, 4), pady=(6, 0))
            ttk.Spinbox(opts, from_=0, to=len(t.course_questions(course)), width=4,
                        textvariable=self.super_n).grid(row=1, column=3, pady=(6, 0))

            grid = ttk.Frame(f)
            grid.pack(fill="x", pady=12)
            for c in range(2):
                grid.columnconfigure(c, weight=1, uniform="a")
            saved = t.progress().count(course)
            items = [
                (name1, f"{len(quiz1)} questions", lambda: self.start_exam(0)),
                (name2, f"{len(quiz2)} questions", lambda: self.start_exam(1)),
                ("Bonus questions", f"{len(bonus)} harder ones", self.start_bonus),
                ("SUPER TEST", f"every {course['name']} question, mixed", self.start_super),
                ("Review missed questions",
                 f"{saved} saved from earlier sessions" if saved else "none saved yet - miss one and it lands here",
                 self.start_review),
                ("Dev Mode browser", "step through any question + try your own Python", self.show_browser),
                ("Playground", "step through your own code", self.show_playground),
            ]
            for i, (title, sub, cmd) in enumerate(items):
                last_alone = i == len(items) - 1 and i % 2 == 0
                make_tile(grid, title, sub, f"B{i % 7 + 1}", cmd).grid(
                    row=i // 2, column=i % 2, columnspan=2 if last_alone else 1, sticky="nsew", padx=6, pady=5)
            foot = ttk.Frame(f)
            foot.pack(fill="x")
            if saved:
                ttk.Button(foot, text="Forget saved missed questions", command=self.forget_missed).pack(side="right")
            ttk.Label(foot, text="Tips:  F2 = Dev Mode on the current question   |   A-F = pick an answer   |   "
                                 "Enter = submit / next   |   Ctrl +/- = text size",
                      foreground=MUTED).pack(side="left")

        def _bonus_sample(self):
            bonus = self.course["bonus"]
            try:
                n = max(0, min(len(bonus), int(self.bonus_n.get())))
            except (tk.TclError, ValueError):
                n = 0
            return random.sample(bonus, n)

        def start_exam(self, which):
            name, quiz = self.course["exams"][which]
            self.start_quiz(quiz + self._bonus_sample(), name)

        def start_bonus(self):
            self.start_quiz(list(self.course["bonus"]), "Bonus")

        def start_super(self):
            pool = t.course_questions(self.course, bonus=self.super_bonus.get())
            random.shuffle(pool)
            try:
                n = int(self.super_n.get())
            except (tk.TclError, ValueError):
                n = 0
            if 0 < n < len(pool):
                pool = pool[:n]
            self.start_quiz(pool, "SUPER TEST")

        def start_review(self):
            pool = t.progress().missed(self.course)
            if not pool:
                messagebox.showinfo("Nothing saved yet",
                                    f"No missed {self.course['name']} questions are saved.\n\n"
                                    "Any question you miss or skip in a quiz is remembered here - even after "
                                    "you close the program - and it leaves the list once you answer it correctly.")
                return
            self.start_quiz(pool, "Review missed")

        def forget_missed(self):
            n = t.progress().count(self.course)
            if n and messagebox.askyesno("Forget saved questions?",
                                         f"Remove all {n} saved {self.course['name']} question(s) from the "
                                         f"review list? This can't be undone."):
                t.progress().clear(self.course)
                self.show_home()

        # --- quiz --------------------------------------------------------------
        def start_quiz(self, pool, title, shuffle_q=None):
            self.title_text = title
            self.order = pool[:]
            if self.shuffle_q.get() if shuffle_q is None else shuffle_q:
                random.shuffle(self.order)
            self.i, self.score, self.answered_count, self.missed = 0, 0, 0, []
            self.show_question()

        def current_q(self):
            return self.order[self.i]

        def show_question(self):
            self.mode = "quiz"
            self.clear()
            q = self.current_q()
            self.answered = False
            self.selected = None
            choices = q["choices"][:]
            if self.shuffle_c.get():
                random.shuffle(choices)
            self.cur_choices = choices
            self.correct_idx = [i for i, c in enumerate(choices) if c in q["answer"]]
            f = self.frame

            info = ttk.Frame(f)
            info.pack(fill="x")
            ttk.Label(info, text=f"{self.course['name'].upper()}   |   {self.title_text}   |   "
                                 f"Question {self.i + 1} of {len(self.order)}   |   {t.label(q)}",
                      font=F["bold"], foreground=HEAD).pack(side="left")
            self.score_lbl = ttk.Label(info, text=self._score_text(), foreground=MUTED, font=F["bold"])
            self.score_lbl.pack(side="right")
            bar = ttk.Frame(f)  # buttons get their own row so big text never squeezes them
            bar.pack(fill="x", pady=(6, 0))
            ttk.Button(bar, text="Dev Mode  (F2)", style="Accent.TButton", command=self.open_dev).pack(side="right")
            ttk.Button(bar, text="Home", command=self.confirm_home).pack(side="right", padx=8)
            self.theme_button(bar).pack(side="right")

            ttk.Separator(f).pack(fill="x", pady=8)
            self.wlabel(f, q["prompt"], font=F["h2"]).pack(fill="x", pady=(0, 8))

            self.code_holder = ttk.Frame(f)
            self.code_holder.pack(fill="x")
            if q["code"] and not q["demo"]:
                self._show_code("Code")
            elif q["demo"]:
                self.wlabel(self.code_holder, "(Concept question. A demo of the idea appears after you answer, "
                            "and Dev Mode can step through it any time.)", fg=MUTED).pack(fill="x")
            if q["inputs"] and not q["demo"]:
                self.wlabel(self.code_holder, "The user types: " + ", ".join(repr(v) for v in q["inputs"]),
                            fg=MUTED).pack(fill="x", pady=(4, 0))

            self.cards = []
            cf = ttk.Frame(f)
            cf.pack(fill="x", pady=10)
            for i, ch in enumerate(choices):
                card = tk.Frame(cf, bg=CARD, bd=1, relief="solid", cursor="hand2")
                card.pack(fill="x", pady=3)
                letter = tk.Label(card, text=t.LETTERS[i], font=F["h2"], bg=CARD, width=3, fg=ACCENT)
                letter.pack(side="left")
                body = tk.Label(card, text=ch, font=F["code"] if q["code"] else F["ui"], bg=CARD, fg=TEXT,
                                justify="left", anchor="w", wraplength=800)
                body.pack(side="left", fill="x", expand=True, pady=6)
                for w in (card, letter, body):
                    w.bind("<Button-1>", lambda e, i=i: self.select(i))
                self.cards.append((card, letter, body))

            self.btn_row = ttk.Frame(f)
            self.btn_row.pack(fill="x", pady=4)
            self.submit_btn = ttk.Button(self.btn_row, text="Submit answer", style="Accent.TButton",
                                         command=self.submit, state="disabled")
            self.submit_btn.pack(side="left")
            ttk.Button(self.btn_row, text="Skip", command=self.skip).pack(side="left", padx=8)
            self.result_holder = ttk.Frame(f)
            self.result_holder.pack(fill="both", expand=True)

        def _score_text(self):
            return f"Score {self.score} / {self.answered_count}"

        def _show_code(self, heading):
            q = self.current_q()
            ttk.Label(self.code_holder, text=heading.upper(), foreground=MUTED, font=F["bold"]).pack(anchor="w")
            lines = q["code"].split("\n")
            txt = tk.Text(self.code_holder, height=min(len(lines), 14), font=F["code"], bg=CARD, fg=TEXT,
                          insertbackground=TEXT, relief="solid", bd=1, highlightthickness=0,
                          padx=8, pady=6, wrap="none")
            code_tags(txt)
            for n, line in enumerate(lines, 1):
                txt.insert("end", f"{n:>3} | {line}\n")
            highlight(txt, q["code"], 6)
            txt.configure(state="disabled")
            txt.pack(fill="x")

        def select(self, i):
            if self.answered:
                return
            self.selected = i
            for j, (card, letter, body) in enumerate(self.cards):
                col = SEL_BG if j == i else CARD
                for w in (card, letter, body):
                    w.configure(bg=col)
            self.submit_btn.configure(state="normal")

        def _color_cards(self):
            for j, (card, letter, body) in enumerate(self.cards):
                if j in self.correct_idx:
                    col = GOOD_BG
                elif j == self.selected:
                    col = BAD_BG
                else:
                    col = CARD
                for w in (card, letter, body):
                    w.configure(bg=col)
                    w.configure(cursor="arrow")

        def submit(self):
            if self.answered or self.selected is None:
                return
            self._finish_question(guess=self.selected)

        def skip(self):
            if not self.answered:
                self._finish_question(guess=None)

        def _finish_question(self, guess):
            q = self.current_q()
            self.answered = True
            self.submit_btn.destroy()
            for w in self.btn_row.winfo_children():
                w.destroy()
            letters = "/".join(t.LETTERS[i] for i in self.correct_idx)
            saved = t.progress()
            was_saved = saved.times(self.course, q) > 0
            if guess is None:
                self.missed.append(q)
                msg, col = f"Skipped. The answer is {letters}.", MUTED
            else:
                self.answered_count += 1
                if guess in self.correct_idx:
                    self.score += 1
                    msg, col = "Correct!" + ("  (taken off your saved missed list)" if was_saved else ""), GOOD
                else:
                    self.missed.append(q)
                    msg, col = f"Not quite. The answer is {letters}.", BAD
            # remembered between sessions: missed/skipped goes on this exam's list, correct takes it off
            saved.record(self.course, q, guess is not None and guess in self.correct_idx)
            self.score_lbl.configure(text=self._score_text())
            self.selected = guess
            self._color_cards()

            last = self.i == len(self.order) - 1
            tk.Label(self.btn_row, text=msg, font=F["h2"], fg=col, bg=BG).pack(side="left", padx=(0, 16))
            ttk.Button(self.btn_row, text="See results" if last else "Next question  >",
                       style="Accent.TButton", command=self.next_q).pack(side="left")
            ttk.Button(self.btn_row, text="Step through it in Dev Mode", command=self.open_dev).pack(side="left", padx=8)

            rf = self.result_holder
            if q["code"]:
                if q["demo"]:
                    self._show_code("Demo code")
                events, output, error, note = t.trace_run(q["code"], q["inputs"], live=False)
                ttk.Label(rf, text="WHEN YOU ACTUALLY RUN " + ("THE DEMO" if q["demo"] else "IT"),
                          foreground=MUTED, font=F["bold"]).pack(anchor="w", pady=(6, 0))
                box, txt = ro_text(rf, min(8, max(2, output.count("\n") + 1 + bool(error))), font=F["code"])
                txt.tag_configure("err", foreground=BAD)
                txt.configure(state="normal")
                txt.insert("end", output if output else "(nothing printed)")
                if error:
                    txt.insert("end", f"\n-> crashes with {error}", "err")
                txt.configure(state="disabled")
                box.pack(fill="x")
            ttk.Label(rf, text="WHY", foreground=MUTED, font=F["bold"]).pack(anchor="w", pady=(8, 0))
            self.wlabel(rf, q["why"]).pack(fill="x")

        def next_q(self):
            if not self.answered:
                return
            if self.i >= len(self.order) - 1:
                self.show_results()
            else:
                self.i += 1
                self.show_question()

        def confirm_home(self):
            if messagebox.askyesno("Leave quiz?", "Go back to the home screen? Your progress in this quiz will be lost."):
                self.show_home()

        def show_results(self):
            self.mode = "results"
            self.clear()
            f = self.frame
            ttk.Label(f, text=f"Results  -  {self.course['name']}: {self.title_text}", font=F["h1"],
                      foreground=HEAD).pack(anchor="w")
            if self.answered_count:
                pct = round(100 * self.score / self.answered_count)
                ttk.Label(f, text=f"{self.score} / {self.answered_count} answered correctly  ({pct}%)",
                          font=F["h2"]).pack(anchor="w", pady=6)
            saved = t.progress()
            n_saved = saved.count(self.course)
            if saved.problem:
                note = f"Missed questions could not be saved for next time ({saved.problem})."
            elif n_saved:
                note = (f"Saved for later: your {self.course['name']} review list now holds {n_saved} "
                        f"question{'' if n_saved == 1 else 's'}. Find them under \"Review missed questions\" "
                        f"on the home screen - even after closing the program.")
            else:
                note = f"Your {self.course['name']} review list is empty - nothing left to go back to."
            self.wlabel(f, note, fg=MUTED).pack(fill="x")
            ttk.Label(f, text="Questions you missed or skipped (double-click or select + Dev Mode to step through):",
                      foreground=MUTED).pack(anchor="w", pady=(10, 4))
            tree = ttk.Treeview(f, columns=("q", "prompt"), show="headings", height=10)
            tree.heading("q", text="Question")
            tree.heading("prompt", text="Prompt")
            tree.column("q", width=dpx(tree, 120), stretch=False)
            tree.column("prompt", width=dpx(tree, 700))
            for idx, q in enumerate(self.missed):
                tree.insert("", "end", iid=str(idx), values=(t.label(q), q["prompt"].split("\n")[0]))
            tree.pack(fill="both", expand=True)

            def dev_selected(_=None):
                sel = tree.selection()
                if sel:
                    self.open_dev_for(self.missed[int(sel[0])])
            tree.bind("<Double-1>", dev_selected)
            row = ttk.Frame(f)
            row.pack(fill="x", pady=12)
            ttk.Button(row, text="Dev Mode on selected", style="Accent.TButton", command=dev_selected).pack(side="left")
            if self.missed:
                ttk.Button(row, text="Retry missed questions",
                           command=lambda: self.start_quiz(self.missed[:], "Retry", shuffle_q=True)).pack(side="left", padx=8)
            ttk.Button(row, text="Home", command=self.show_home).pack(side="right")

        # --- dev mode entry points ---------------------------------------------
        def open_dev(self):
            if self.mode == "quiz":
                self.open_dev_for(self.current_q())

        def open_dev_for(self, q):
            DevWindow(self, f"{t.label(q)}:  {q['prompt'].splitlines()[0]}", q["code"], q["inputs"], q)

        # --- dev mode browser --------------------------------------------------
        def show_browser(self):
            self.mode = "browser"
            self.clear()
            f = self.frame
            top = ttk.Frame(f)
            top.pack(fill="x")
            ttk.Label(top, text=f"Dev Mode browser  -  {self.course['name']}", font=F["h1"],
                      foreground=HEAD).pack(side="left")
            ttk.Button(top, text="Home", command=self.show_home).pack(side="right")
            ttk.Label(f, text=f"Double-click any {self.course['name']} question to step through its code line "
                              f"by line - and test your own Python at every step.",
                      foreground=MUTED).pack(anchor="w", pady=(2, 8))
            srow = ttk.Frame(f)
            srow.pack(fill="x")
            ttk.Label(srow, text="Filter:").pack(side="left")
            flt = tk.StringVar()
            ttk.Entry(srow, textvariable=flt, width=32, font=F["ui"]).pack(side="left", padx=6)
            tree = ttk.Treeview(f, columns=("q", "prompt", "code"), show="headings")
            for col, w, txt in (("q", 110, "Question"), ("prompt", 420, "Prompt"), ("code", 330, "First line of code")):
                tree.heading(col, text=txt)
                tree.column(col, width=dpx(tree, w))
            sb = ttk.Scrollbar(f, command=tree.yview)
            tree.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y", pady=8)
            tree.pack(fill="both", expand=True, pady=8)
            allq = t.course_questions(self.course)  # this exam's questions only

            def fill(*_):
                tree.delete(*tree.get_children())
                needle = flt.get().lower()
                for idx, q in enumerate(allq):
                    first = q["code"].split("\n")[0] if q["code"] and not q["demo"] else "(concept - demo)"
                    row = (t.label(q), q["prompt"].split("\n")[0], first)
                    if needle in " ".join(row).lower() or needle in (q["code"] or "").lower():
                        tree.insert("", "end", iid=str(idx), values=row)
            flt.trace_add("write", fill)
            fill()

            def go(_=None):
                sel = tree.selection()
                if sel:
                    self.open_dev_for(allq[int(sel[0])])
            tree.bind("<Double-1>", go)
            tree.bind("<Return>", go)
            ttk.Button(f, text="Step through selected", style="Accent.TButton", command=go).pack(anchor="w")

        # --- playground --------------------------------------------------------
        def show_playground(self):
            self.mode = "playground"
            self.clear()
            f = self.frame
            top = ttk.Frame(f)
            top.pack(fill="x")
            ttk.Label(top, text="Playground", font=F["h1"], foreground=HEAD).pack(side="left")
            ttk.Button(top, text="Home", command=self.show_home).pack(side="right")
            ttk.Label(f, text="Paste or type any Python code, then step through it.", foreground=MUTED).pack(anchor="w", pady=(2, 8))
            box, ed = make_editor(f, 'def is_even(n):\n    return n % 2 == 0\n\ntotal = 0\n'
                                     'for i in range(1, 6):\n    if is_even(i) or i == 5:\n        total += i\n'
                                     'print(f"total = {total}")\n')
            box.pack(fill="both", expand=True)
            row = ttk.Frame(f)
            row.pack(fill="x", pady=10)
            ttk.Label(row, text="If it uses input(), the user types:").pack(side="left")
            ent = ttk.Entry(row, width=24, font=F["code"])
            ent.pack(side="left", padx=8)

            def run():
                src = ed.get("1.0", "end").strip("\n")
                if not src.strip():
                    return
                DevWindow(self, "Playground", src, parse_inputs(ent.get()))
            ttk.Button(row, text="Step through this code", style="Accent.TButton", command=run).pack(side="left", padx=8)

        def run(self):
            self.root.mainloop()


# ===========================================================================
# Entry point
# ===========================================================================
def entry():
    if sys.version_info < (3, 8):
        print("This tool needs Python 3.8 or newer. You have " + sys.version.split()[0] + ".")
        return
    global USE_COLOR
    if "--cli" not in sys.argv and HAVE_TK:
        USE_COLOR = False  # the window doesn't want terminal color codes
        try:
            App().run()
            return
        except tk.TclError as e:
            USE_COLOR = bool(sys.stdout) and sys.stdout.isatty() and "NO_COLOR" not in os.environ
            print(f"The window could not open ({e}). Using the terminal version instead.")
    elif "--cli" not in sys.argv:
        print("tkinter isn't available in this Python, so the window can't open. "
              "Using the terminal version instead.")
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")


if __name__ == "__main__":
    entry()

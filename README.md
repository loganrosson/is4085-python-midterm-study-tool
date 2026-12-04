# IS 4485 – Python Study Tool (Midterm + Final)

An interactive desktop study app for the IS 4485 Python midterm and final. It doesn't just tell you the right answer: it **runs the code**, shows what really happened, and lets you step through it line by line. One self-contained file, Python 3.8+, no installs.

![Home screen](docs/home.png)

## Features
- **Two exams, kept completely separate.** Pick **Midterm** or **Final** when it starts; each has its own practice exams, bonus questions, Super Test, cheat sheets, skill drills and list of missed questions
  - Midterm: Practice Exam 1 (27 q), Practice Exam 2 (35 q), 25 harder bonus questions
  - Final: Final Practice 1 (26 q), Final Practice 2 (35 q), 25 harder bonus questions (classes, inheritance, properties, exceptions & files, stacks / queues / linked lists, recursion, searching & sorting, hashing)
- **Review missed questions:** anything you miss or skip is remembered between sessions, and leaves the list once you answer it correctly
- **Explains every miss:** what the code actually printed, why the right answer is right, why *your* answer isn't, and a plain-English narration of the program
- **Dev Mode (F2):** a line-by-line debugger showing which value goes into which parameter, the call stack, how each expression was evaluated, every variable's history, and an optional *predict first* mode. For classes it shows objects by their attributes and explains the calls Python makes on its own (`__init__`, `__str__`, properties, `super()`)
- **Try it yourself (inside Dev Mode):** a Python console that uses the exact variables of the step you are looking at, plus *Edit the code & re-run* to step through your own "what if" version
- **Cheat sheets (F3):** one set per exam (types, truthiness, `%` and `//`, formatting, strings & lists for the Midterm; classes, inheritance, properties, exceptions, stacks & queues, recursion & sorting, hashing for the Final), all computed live, with a "Try it" box
- **Practice by concept:** every question is tagged with the skills it tests; the results screen shows weak spots with a one-click drill
- Playground for stepping through your own code, light/dark mode, GUI or `--cli` terminal mode

## Screenshots
**Feedback on a wrong answer:** the real output, why the right answer is right, and why yours isn't
![Feedback](docs/feedback.png)

**Dev Mode:** stepping through the code line by line, with every variable's value
![Dev Mode](docs/devmode.png)

## How it works
```mermaid
flowchart TD
    Q[Question bank<br/>code + choices + tags] --> R[Run the code in a sandbox<br/>restricted builtins, fake input]
    R --> T[sys.settrace records<br/>every line + variable state]
    T --> F[Feedback screen<br/>real output + narration]
    T --> D[Dev Mode<br/>step forward / back]
    Q --> S[Skill tags] --> W[Weak-spot drills]
```

## Run it
```bash
python IS_4485_python_study_tool.py        # GUI
python IS_4485_python_study_tool.py --cli  # terminal
```
Runs entirely locally, with no network access. The only file it writes is its own progress file (`IS_4485_study_progress.json`, next to the program), which holds the names of the questions you missed. Delete it any time to start fresh.

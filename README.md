# DevInsight AI Lite - Week 01

## Students
Add your real student names and GitHub usernames here.

## Project
A Python command-line utility that reads fictional software issues from JSON, validates them, searches by ID, sorts by priority, and prints a summary. It uses only the Python standard library.

## Setup (Windows PowerShell)
Install Python 3.9+ and Git. Open the project root in VS Code, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Select `.venv` as the Python interpreter in VS Code. No external packages are required.

## Run
From the project root:

```powershell
python -m src.main
python -m src.main sample_data/issues.json --search 1
python -m src.main sample_data/issues.json --search 99
python -m src.main sample_data/empty.json --search 1
python -m unittest discover -s tests
```

`src/main.py` handles input and output. `src/issue_processor.py` contains the `IssueProcessor` class, validation, lookup, sorting and summary logic.

Required fields: positive integer ID, non-empty title, priority (`High`, `Medium`, `Low`) and status (`Open`, `In Progress`, `Closed`). The first occurrence of an ID reserves it, even if that record is otherwise invalid. Invalid records are reported and excluded from processing. Sorting uses priority then ID. The sample file includes five valid records and three invalid records (missing title, duplicate ID, invalid priority). The empty file tests the boundary case. An unknown ID returns a friendly message. File errors, malformed JSON and a non-list JSON root produce an input error.

## Complexity
Searching by ID with a dictionary has average time complexity **O(1)**. Sorting `n` valid records has worst-case time complexity O(n log n). The summary scans valid records in O(n).

## Evidence and repository
- Sample input: `sample_data/issues.json` and `sample_data/empty.json`
- Sample output: `docs/sample_output.txt`
- Repository URL: add your GitHub repository URL here.
- Week 01 commit URL: add your commit link after pushing.

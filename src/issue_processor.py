"""Validation, searching, sorting and summarizing software issues."""
import json
from pathlib import Path
from collections import Counter

PRIORITIES = {"High": 0, "Medium": 1, "Low": 2}
STATUSES = ("Open", "In Progress", "Closed")


def read_issues(path):
    """Read a JSON list; file and JSON errors are handled by the caller."""
    with Path(path).open(encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("The JSON root must be a list of issues.")
    return records


class IssueProcessor:
    """Keep valid issues indexed by ID and explain rejected records."""

    def __init__(self, records):
        self.issues = {}
        self.errors = []
        self.total = 0
        seen = set()
        for position, record in enumerate(records, 1):
            self.total += 1
            problems = []
            if not isinstance(record, dict):
                self.errors.append(f"Record {position}: expected an object")
                continue
            issue_id = record.get("id")
            if type(issue_id) is not int or issue_id <= 0:
                problems.append("ID must be a positive integer")
            elif issue_id in seen:
                problems.append(f"duplicate ID {issue_id}")
            else:
                seen.add(issue_id)
            title = record.get("title")
            if not isinstance(title, str) or not title.strip():
                problems.append("missing or empty title")
            if record.get("priority") not in PRIORITIES:
                problems.append("invalid priority")
            if record.get("status") not in STATUSES:
                problems.append("invalid status")
            if problems:
                self.errors.append(f"Record {position}: {', '.join(problems)}")
            else:
                self.issues[issue_id] = dict(record)

    def search(self, issue_id):
        return self.issues.get(issue_id)

    def sorted_issues(self):
        return sorted(self.issues.values(),
                      key=lambda issue: (PRIORITIES[issue['priority']], issue['id']))

    def summary(self):
        counts = Counter(issue['status'] for issue in self.issues.values())
        return {"total": self.total, "valid": len(self.issues),
                "invalid": self.total - len(self.issues),
                "by_status": {status: counts[status] for status in STATUSES}}

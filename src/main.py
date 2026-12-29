"""Command-line entry point. Run from the project root."""
import argparse
import json
from .issue_processor import IssueProcessor, read_issues


def main():
    parser = argparse.ArgumentParser(description="Process software issues")
    parser.add_argument("file", nargs="?", default="sample_data/issues.json")
    parser.add_argument("--search", type=int, default=2, metavar="ID")
    args = parser.parse_args()
    try:
        processor = IssueProcessor(read_issues(args.file))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Input error: {error}\n")

    print("VALIDATION")
    if processor.errors:
        for error in processor.errors:
            print("-", error)
    else:
        print("All records are valid.")
    print(f"\nSEARCH ID {args.search}")
    issue = processor.search(args.search)
    print(json.dumps(issue, ensure_ascii=False) if issue else "Issue not found.")
    print("\nSORTED BY PRIORITY (High to Low)")
    for issue in processor.sorted_issues():
        print(f"{issue['id']}: {issue['title']} ({issue['priority']}, {issue['status']})")
    if not processor.issues:
        print("No valid issues.")
    summary = processor.summary()
    print("\nSUMMARY")
    print(f"Total: {summary['total']} | Valid: {summary['valid']} | Invalid: {summary['invalid']}")
    for status, count in summary['by_status'].items():
        print(f"{status}: {count}")


if __name__ == "__main__":
    main()

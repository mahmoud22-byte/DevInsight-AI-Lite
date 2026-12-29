import unittest
from src.issue_processor import IssueProcessor


def record(issue_id, **changes):
    return dict({"id": issue_id, "title": "Test", "priority": "High", "status": "Open"}, **changes)


class ProcessorTests(unittest.TestCase):
    def test_empty(self):
        p = IssueProcessor([])
        self.assertEqual(p.summary()['total'], 0)
        self.assertEqual(p.sorted_issues(), [])
        self.assertIsNone(p.search(1))

    def test_valid_and_invalid(self):
        p = IssueProcessor([record(1), record(2, title=""), record(1), record(3, priority="Urgent"), record(4, status="Unknown")])
        self.assertEqual(p.summary()['valid'], 1)
        self.assertEqual(p.summary()['invalid'], 4)
        self.assertEqual(p.search(1)['title'], 'Test')
        self.assertIsNone(p.search(2))
        self.assertEqual(len(p.errors), 4)

    def test_sort(self):
        p = IssueProcessor([record(2, priority='Low'), record(3, priority='Medium'), record(1)])
        self.assertEqual([i['id'] for i in p.sorted_issues()], [1, 3, 2])


if __name__ == '__main__':
    unittest.main()

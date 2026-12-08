"""Verify photo-frame-retake through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('one new attempt', {'frames': [{'id': 'front', 'approved': True, 'exposure': 2}, {'id': 'detail', 'approved': False, 'exposure': 1}, {'id': 'side', 'approved': True, 'exposure': 3}], 'retake': {'id': 'detail', 'exposure': 4}}, {'approved': ['front', 'side'], 'jobs': [{'id': 'detail', 'attempt': 2, 'exposure': 4}], 'history': [{'attempt': 1, 'exposure': 1, 'status': 'rejected'}, {'attempt': 2, 'exposure': 4, 'status': 'queued'}]}, None), ('accepted frame', {'frames': [{'id': 'front', 'approved': True, 'exposure': 2}, {'id': 'detail', 'approved': False, 'exposure': 1}, {'id': 'side', 'approved': True, 'exposure': 3}], 'retake': {'id': 'front', 'exposure': 4}}, None, 'requires a rejected frame'), ('unchanged exposure', {'frames': [{'id': 'front', 'approved': True, 'exposure': 2}, {'id': 'detail', 'approved': False, 'exposure': 1}, {'id': 'side', 'approved': True, 'exposure': 3}], 'retake': {'id': 'detail', 'exposure': 1}}, None, 'different positive exposure')]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["photo-frame-retake", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)

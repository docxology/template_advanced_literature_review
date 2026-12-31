"""Installed-distribution replay checks for the bundled deep-research fixture.

This module uses only the standard library and the imported ``deep_research``
package. Pytest collects it in the checkout, and the offline gate copies it to
an empty directory outside the checkout to run it under a clean wheel-installed
environment with ``python -m unittest``.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


class InstalledDeepResearchReplayTests(unittest.TestCase):
    def test_default_fixture_is_imported_package_data(self) -> None:
        import deep_research
        from deep_research.dispatch import default_fixture_path

        package_file = getattr(deep_research, "__file__", None)
        self.assertIsInstance(package_file, str)
        package_dir = Path(str(package_file)).resolve().parent
        fixture = default_fixture_path().resolve()

        self.assertEqual(fixture, package_dir / "fixtures" / "recorded_report.json")
        self.assertTrue(fixture.is_file(), f"missing packaged fixture: {fixture}")
        payload = json.loads(fixture.read_text(encoding="utf-8"))
        self.assertEqual(payload["provider"], "curated-fixture")
        self.assertGreater(len(payload["citations"]), 0)

    def test_default_replay_runs_without_the_checkout(self) -> None:
        from deep_research.dispatch import dispatch_offline_replay

        with tempfile.TemporaryDirectory(prefix="deep-research-installed-") as temp:
            output_dir = Path(temp) / "out"
            replay = dispatch_offline_replay("installed distribution replay", output_dir)

            self.assertEqual(replay.request.query, "installed distribution replay")
            self.assertEqual(replay.result.provider, "curated-fixture")
            self.assertEqual(replay.result.status, "completed")
            self.assertTrue(replay.output_path.is_file())
            payload = json.loads(replay.output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["mode"], "fixture-replay")
            self.assertEqual(payload["report"]["provider"], "curated-fixture")
            self.assertGreater(payload["report"]["citation_count"], 0)


if __name__ == "__main__":
    unittest.main()

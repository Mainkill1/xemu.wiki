import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys

spec = importlib.util.spec_from_file_location('checker', Path(__file__).with_name('check_wiki.py'))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PublicationChecks(unittest.TestCase):
    def check(self, pages, manifest=None, changes=None):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, text in pages.items():
                (root / name).write_text(text)
            if manifest is not None or changes is not None:
                (root / '.wiki').mkdir()
            if manifest is not None:
                (root / '.wiki/current-pages.json').write_text(json.dumps(manifest))
            if changes is not None:
                (root / '.wiki/current-changes.json').write_text(json.dumps(changes))
            return checker.check_wiki(root)

    def test_original_pipe_link_is_rejected(self):
        errors = self.check({'Home.md': '# Home\n| Link | Result |\n| --- | --- |\n| [[Label|Other]] | Value |\n', 'Other.md': '# Other\n'})
        self.assertTrue(any('pipe-containing wiki link' in e for e in errors), errors)

    def test_repaired_row_keeps_columns_and_target(self):
        self.assertEqual(self.check({'Home.md': '# Home\n| Link | Result |\n| --- | --- |\n| [Label](Other) | Value |\n', 'Other.md': '# Other\n'}), [])

    def test_missing_table_cell_is_rejected(self):
        errors = self.check({'Home.md': '# Home\n| A | B |\n| --- | --- |\n| only one |\n'})
        self.assertTrue(any('table columns' in e for e in errors), errors)

    def test_missing_page_is_rejected(self):
        errors = self.check({'Home.md': '# Home\n[Missing](Absent)\n'})
        self.assertTrue(any('missing wiki page' in e for e in errors), errors)

    def test_slash_anchor_retains_both_spaces(self):
        self.assertEqual(self.check({'Home.md': '# Home\n[Jump](#pfifo--mmio)\n## PFIFO / MMIO\n'}), [])

    def test_original_collapsed_anchor_is_rejected(self):
        errors = self.check({'Home.md': '# Home\n[Jump](#pfifo-mmio)\n## PFIFO / MMIO\n'})
        self.assertTrue(any('missing fragment' in e for e in errors), errors)

    def test_duplicate_headings_have_github_suffix(self):
        self.assertEqual(self.check({'Home.md': '# Home\n[Jump](#same-1)\n## Same\n## Same\n'}), [])

    def test_code_examples_do_not_create_phantom_links(self):
        self.assertEqual(self.check({'Home.md': '# Home\n```text\n[Example](Absent)\n| [[X|Absent]] |\n```\n'}), [])

    def test_maintained_page_requires_review_identity(self):
        errors = self.check({'Home.md': '# Home\n'}, {'source_sha': 'a'*40, 'reviewed': '2026-11-01', 'pages': ['Home']})
        self.assertTrue(any('review metadata' in e for e in errors), errors)

    def test_escaped_table_pipe_does_not_add_column(self):
        self.assertEqual(self.check({'Home.md': '# Home\n| A | B |\n| --- | --- |\n| x\\|y | z |\n'}), [])

    def test_register_cannot_omit_default_apply_platform_or_limits(self):
        c = {k: k for k in ['name', 'problem', 'mechanism', 'source_sha', 'presence', 'availability', 'default', 'apply_behavior', 'platform', 'evidence_type', 'measured_outcome', 'adverse_or_unknown', 'owner', 'reviewed']}
        c.update(id='pr-1', pr=1, page='Home', source_paths=[])
        pages = {'Home.md': '# Home\n', 'Current-Change-Register.md': '# Register\n| [#1 — name](Home) | availability | mechanism | measured_outcome |\n'}
        errors = self.check(pages, changes={'source_sha': 'a'*40, 'changes': [c]})
        self.assertTrue(any('operating/evidence fields' in e for e in errors), errors)

    def test_publication_cli_rejects_missing_manifests(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'Home.md').write_text('# Home\n')
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('check_wiki.py')), d], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn('required publication manifest', result.stdout)


if __name__ == '__main__':
    unittest.main()

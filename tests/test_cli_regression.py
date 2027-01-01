from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent_trace.cli import main

class LoopTests(unittest.TestCase):
    def test_falsey_inputs_are_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "trace.jsonl")
            p.write_text("\n".join(json.dumps({"tool":"write", "arguments":v})
                                   for v in [None, False, [], {}]))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["analyze", str(p), "--fail-on", "loops"]), 0)

import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent_trace.core import analyze, detect_repeated_calls, load_events

class TraceTests(unittest.TestCase):
    def test_load_jsonl_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "trace.jsonl")
            path.write_text(json.dumps({"tool":"shell","message":"error failed"}) + "\n", encoding="utf-8")
            report = analyze(load_events(str(path)))
            self.assertEqual(report["error_count"], 1)
            self.assertEqual(report["tool_calls"], 1)

    def test_loop_detection(self):
        events = [{"tool":"shell","arguments":{"cmd":"pytest"}}] * 3
        loops = detect_repeated_calls(events)
        self.assertEqual(loops[0]["count"], 3)

    def test_plain_text(self):
        report = analyze([{"line": 1, "type": "text", "message": "Traceback"}])
        self.assertFalse(report["ok"])

if __name__ == "__main__":
    unittest.main()

import json
import re
from collections import Counter, defaultdict

ERROR_RE = re.compile(r"\b(error|failed|failure|exception|traceback|timeout|denied)\b", re.I)
TOOL_KEYS = ("tool", "tool_name", "name", "action")


def load_events(path):
    events = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            raw = line.rstrip("\n")
            if not raw.strip():
                continue
            try:
                obj = json.loads(raw)
                if isinstance(obj, dict):
                    obj.setdefault("line", number)
                    events.append(obj)
                    continue
            except json.JSONDecodeError:
                pass
            events.append({"line": number, "type": "text", "message": raw})
    return events


def event_tool(event):
    for key in TOOL_KEYS:
        value = event.get(key)
        if isinstance(value, str) and value:
            return value
    nested = event.get("tool")
    if isinstance(nested, dict):
        return str(nested.get("name", "tool"))
    return None


def event_text(event):
    pieces = []
    for key in ("message", "error", "stderr", "output", "content", "type"):
        value = event.get(key)
        if isinstance(value, str):
            pieces.append(value)
    return "\n".join(pieces)


def detect_repeated_calls(events, threshold=3):
    counts = Counter()
    for event in events:
        tool = event_tool(event)
        if tool:
            args = json.dumps(event.get("arguments") or event.get("input") or {}, sort_keys=True)
            counts[(tool, args)] += 1
    return [{"tool": tool, "arguments": args, "count": count} for (tool, args), count in sorted(counts.items()) if count >= threshold]


def analyze(events):
    errors = []
    tool_counts = Counter()
    token_total = 0
    for event in events:
        tool = event_tool(event)
        if tool:
            tool_counts[tool] += 1
        text = event_text(event)
        if ERROR_RE.search(text) or event.get("is_error") is True:
            errors.append({"line": event.get("line"), "tool": tool, "excerpt": text[:240]})
        usage = event.get("usage") or {}
        if isinstance(usage, dict):
            token_total += int(usage.get("total_tokens") or 0)
    loops = detect_repeated_calls(events)
    return {
        "events": len(events),
        "tool_calls": sum(tool_counts.values()),
        "tools": dict(tool_counts.most_common()),
        "errors": errors,
        "error_count": len(errors),
        "loops": loops,
        "loop_count": len(loops),
        "total_tokens": token_total,
        "ok": not errors and not loops,
    }


def render_text(report):
    lines = ["events: {}".format(report["events"]), "tool calls: {}".format(report["tool_calls"]), "errors: {}".format(report["error_count"]), "loops: {}".format(report["loop_count"])]
    if report["tools"]:
        lines.append("top tools: " + ", ".join("{}={}".format(k, v) for k, v in list(report["tools"].items())[:5]))
    for error in report["errors"][:5]:
        lines.append("error line {}: {}".format(error.get("line"), error.get("excerpt")))
    return "\n".join(lines)

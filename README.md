# agent-trace

Analyze AI agent transcripts for tool failures, loops, retry storms, cost hotspots and missing evidence.

![CI](https://github.com/piolpro/agent-trace/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`agent-trace` turns JSONL or text agent logs into a compact operational report. It is intentionally schema-tolerant: it recognizes common event shapes while still extracting useful signal from plain terminal transcripts.

## Features

- JSONL and plain-text transcript ingestion
- Tool-call repetition and loop detection
- Error/failure frequency by tool
- Duration and cost-hotspot summaries when timestamps or token counts exist
- CI-friendly JSON reports

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
agent-trace analyze transcript.jsonl --json report.json
agent-trace analyze session.log --fail-on loops,errors
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).

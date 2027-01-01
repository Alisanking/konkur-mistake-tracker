# Contributing

Thanks for helping improve Konkur Mistake Tracker.

## Before you start

- Search existing issues before opening a new one.
- For a bug report, include your operating system, Python version, the steps that reproduce the problem, and what you expected to happen.
- For a feature idea, explain the study problem it solves.

## Development

```bash
python -m venv .venv
pip install -r requirements.txt pytest
pytest
python app.py
```

Please keep changes focused, add or update tests when behavior changes, and make sure `pytest` passes before opening a pull request.

# Konkur Mistake Tracker

A small, local-first web app for students preparing for the Iranian university entrance exam (Konkur). It helps you log exam mistakes, identify why they happened, spot patterns by subject and reason, and schedule reviews before the same mistake costs you points again.

Built with Python, Flask, and SQLite. No account, no cloud database, and no tracking: your study data stays on your own computer.

## Features

- Log mistakes by subject, topic, question/source, and reason
- Record the correct idea you want to remember next time
- Schedule a review date for every mistake
- See total, open, and due-for-review counts at a glance
- Spot patterns with breakdowns by subject and mistake reason
- Filter the review queue by subject or reason
- Mark mistakes as reviewed or reopen them
- Export all records to CSV for backup or further analysis
- Dark black-and-blue interface

## Quick start

Requirements: Python 3.11 or newer.

```bash
git clone https://github.com/Alisanking/konkur-mistake-tracker.git
cd konkur-mistake-tracker
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install dependencies and run the app:

```bash
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000> in your browser.

The SQLite database is created automatically as `mistakes.db` in the project folder. To store it somewhere else, set the `DATABASE_PATH` environment variable.

## How to use it

1. After a mock exam, add every meaningful mistake instead of only checking the answer key.
2. Choose the real reason: missing concept, carelessness, time pressure, misreading, calculation error, or a forgotten fact.
3. Write the correct idea in one sentence, in your own words.
4. Pick a review date a few days later.
5. Before the next test, clear the review queue and look at the pattern breakdowns. If one reason keeps repeating, fix that process first.

## Run the tests

```bash
pip install pytest
pytest
```

## Project structure

```text
.
├── app.py
├── requirements.txt
├── static/
│   └── style.css
├── templates/
│   └── index.html
└── tests/
    └── test_app.py
```

## Roadmap

- [ ] Persian interface and Jalali dates
- [ ] Spaced-repetition review intervals
- [ ] Charts for progress over time
- [ ] Import mistakes from CSV
- [ ] Optional Telegram reminders

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

Released under the [MIT License](LICENSE).

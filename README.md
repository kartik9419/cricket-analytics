# Cricket Analytics

A menu-driven, command-line cricket statistics application written in Python. It provides individual batting and bowling analysis, player comparison, team analysis, player and match databases, live ball-by-ball scoring, and scorecards across Test, ODI, T20, and T10 formats.

## Requirements

- Python 3
- No third-party packages are required; the application uses Python's standard library, including SQLite.

## Run

From the project directory, start the application with:

```sh
python3 app.py
```

Choose an item from the menu and follow the prompts. The SQLite database is created locally as `cricket.db` when database tables are initialized. Keep this file backed up if it contains data you need; it is intentionally excluded from Git so match/player data is not accidentally published.

## Project files

- `app.py` — main application menu
- `batting.py` — individual batting analysis
- `bowling.py` — bowling analysis and career statistics
- `comparison.py` — compare two players' batting statistics
- `team_analysis.py` — team and innings analysis
- `database.py` — SQLite schema and database operations
- `scoring.py` — live ball-by-ball scoring
- `scorecard.py` — match scorecards

Backup copies and generated Python cache files are local-only and are not part of the published source.

## Data and privacy

The app stores user-entered records in a local SQLite database. Do not commit `cricket.db` if it contains personal, private, or otherwise unpublished information. The repository ignore rules exclude the database and backup copies by default.

## License

No license has been selected yet. Add a license before publishing if you want to grant others specific rights to use, modify, or redistribute this project.

# crates-data

This repo provides a daily release of crates.io's DB dump, formatted
as a SQLite database.

At the moment, only a subset of the `crates.csv` dump is included.

[Get the latest dump here](https://github.com/woodruffw/crates-data/releases/latest/download/crates.db).

## Why?

This is useful for quickly correlating package names on crates.io to basic
metadata (like homepage and repository URLs) without needing to round-trip
through the crates.io API or index.


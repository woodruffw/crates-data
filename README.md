# crates-data

This repo provides a daily release of crates.io's DB dump, formatted
as a SQLite database.

At the moment, only a subset of the `crates.csv` dump is included.

[Get the latest dump here](https://github.com/woodruffw/crates-data/releases/latest/download/crates.db).

## Schema

The `crates` table contains one row per crate:

| Column | Type | Notes |
|---|---|---|
| `id` | `INTEGER` | Primary key |
| `name` | `TEXT NOT NULL` | Indexed |
| `description` | `TEXT` | |
| `documentation` | `TEXT` | |
| `homepage` | `TEXT` | |
| `repository` | `TEXT` | |
| `max_upload_size` | `INTEGER` | |
| `max_features` | `INTEGER` | |
| `created_at` | `TEXT` | |
| `updated_at` | `TEXT` | |
| `trustpub_only` | `TEXT` | |

The `readme` column from the upstream dump is intentionally excluded.

## Why?

This is useful for quickly correlating package names on crates.io to basic
metadata (like homepage and repository URLs) without needing to round-trip
through the crates.io API or index.


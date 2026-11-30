# Simple Key-Value Database

**CSCE 4350 — Build a Database**

## Overview

A lightweight, persistent key-value database implemented in Python. The project uses a custom list-based in-memory index and append-only storage rather than an existing database engine.

## Features

- Basic key-value operations: SET, GET, DEL, EXISTS
- Multiple-key operations: MSET, MGET
- Key expiration: EXPIRE, TTL
- Lexicographical range queries
- Transactions: BEGIN, COMMIT, ABORT
- Hashes: HSET, HGET, HGETALL
- Lists: LPUSH, RPUSH, LRANGE
- Numeric counters: INCR, DECR
- Database reset: FLUSHDB
- Persistent storage using `data.db`

## Requirements

Python 3.9 or newer.

## Running the Database

From the project directory:

```bash
python3 main.py
```

Example commands:

```text
SET name Andres
GET name
SET school UNT
GET school
EXIT
```

## Persistence

Database writes are recorded in an append-only file named `data.db`. On startup, the program replays saved operations to reconstruct the database state.

## Testing

Run automated tests with:

```bash
python3 -m unittest discover -s tests -v
```

## Project Structure

- `main.py` — Database functionality and CLI
- `storage.py` — File persistence and log recovery
- `tests/` — Automated tests
- `.github/workflows/ci.yml` — Continuous integration configuration

## Course

University of North Texas — CSCE 4350
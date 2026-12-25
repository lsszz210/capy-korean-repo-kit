# TaskNote — a small to-do memo CLI

This repository is a tiny example program that records to-dos and marks them done from the command line.

## Install

1. Clone the repository and check that Python 3.10 or later is installed.
2. No setup step is needed; run the commands below directly.

```bash
python3 -m src.tasknote.cli add "Polish the README"
python3 -m src.tasknote.cli list
```

## Usage

- `add` stores a task in `data/tasks.json`.
- `done 1` marks task number 1 as finished.
- `clear` removes all tasks.

## Support

- File bugs in the issue tracker.
- Releases are cut by creating a tag.

## License

MIT

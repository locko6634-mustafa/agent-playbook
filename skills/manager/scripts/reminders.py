#!/usr/bin/env python3
"""Dated reminders for the manager skill.

reminders.py                                   list everything by date
reminders.py add "2026-01-15 14:30" "task"     without a time, 09:00 is used
reminders.py done <number>
reminders.py move <number> "2026-01-16 10:00"
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

FORMAT = "%Y-%m-%d %H:%M"


def state_dir():
    base = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return Path(os.environ.get("MANAGER_DIR") or Path(base) / "manager")


def load():
    path = state_dir() / "reminders.json"
    if not path.exists():
        return []
    try:
        items = json.loads(path.read_text(encoding="utf-8"))
        return [{"id": int(i["id"]), "when": datetime.strptime(i["when"], FORMAT).strftime(FORMAT),
                 "task": str(i["task"])} for i in items]
    except (ValueError, TypeError, KeyError):
        sys.exit(f"{path} is damaged. Repair or rename it; nothing was changed.")


def save(items):
    path = state_dir() / "reminders.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    temp.replace(path)


def parse_when(text):
    text = text.strip()
    if len(text) == 10:
        text += " 09:00"
    try:
        return datetime.strptime(text, FORMAT).strftime(FORMAT)
    except ValueError:
        sys.exit(f'Invalid date "{text}". Use "YYYY-MM-DD HH:MM".')


def line(item, now):
    left = datetime.strptime(item["when"], FORMAT) - now
    label = "DUE" if left <= timedelta(0) else "next 24 h" if left <= timedelta(days=1) else "later"
    return f"{item['id']}. [{label}] {item['when']}: {item['task']}"


def upcoming(now=None):
    """Due items and those within 24 hours. status.py prints them first."""
    now = now or datetime.now()
    limit = (now + timedelta(days=1)).strftime(FORMAT)
    return [line(i, now) for i in sorted(load(), key=lambda i: i["when"]) if i["when"] <= limit]


def main(args):
    items = load()
    command = args[0] if args else "list"
    if command == "add" and len(args) == 3:
        number = max((i["id"] for i in items), default=0) + 1
        items.append({"id": number, "when": parse_when(args[1]), "task": args[2]})
        save(items)
        print(f"Added: {number}")
    elif command in ("done", "move") and len(args) == (2 if command == "done" else 3):
        item = next((i for i in items if str(i["id"]) == args[1]), None)
        if item is None:
            sys.exit(f"There is no reminder number {args[1]}.")
        if command == "done":
            items.remove(item)
        else:
            item["when"] = parse_when(args[2])
        save(items)
        print(f"{command}: {item['task']}")
    elif command == "list" and len(args) <= 1:
        now = datetime.now()
        print("\n".join(line(i, now) for i in sorted(items, key=lambda i: i["when"])) or "No reminders.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main(sys.argv[1:])

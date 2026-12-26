#!/usr/bin/env python3
"""Short status of your Claude Code sessions. Local files only; transcripts are never modified.

status.py [part of name] [--hours N]
status.py --waiting          sessions whose last message waits for you (last 72 hours)
status.py --skip <id>        hide that question; a new one from the session shows up again

With a name, the five newest matches are shown in detail, whatever their age.

Claude Code does not document its transcript format, so an update can break this
script. It skips what it cannot read instead of guessing.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import reminders

TAIL_BYTES = (600_000, 8_000_000)  # the second is used when the first holds no text
QUIET_SECONDS = 3 * 3600
AGENT_FRESH_SECONDS = 90
WAITING_PHRASES = re.compile(
    r"waiting for you|need your (?:decision|approval|answer)|let me know (?:which|if|whether)"
    r"|senden bekle|senin karar|onayını bekl", re.I)


def config_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def tail(path, size):
    """Yield the records at the end of a transcript, newest first."""
    with open(path, "rb") as file:
        file.seek(0, os.SEEK_END)
        file.seek(max(0, file.tell() - size))
        lines = file.read().decode("utf-8", "ignore").splitlines()
    for text in reversed(lines):
        try:
            record = json.loads(text)
        except ValueError:
            continue
        if isinstance(record, dict):
            yield record


def last_messages(path):
    """The assistant's last text and the user's last prompt."""
    answer = prompt = None
    for size in TAIL_BYTES:
        answer = prompt = None
        for record in tail(path, size):
            kind = record.get("type")
            if kind == "last-prompt" and prompt is None:
                prompt = record.get("lastPrompt")
            elif kind == "assistant" and answer is None and not record.get("isSidechain"):
                content = (record.get("message") or {}).get("content")
                for block in reversed(content if isinstance(content, list) else []):
                    if isinstance(block, dict) and block.get("type") == "text" and block.get("text", "").strip():
                        answer = block["text"]
                        break
            if answer and prompt:
                break
        if answer:
            break
    return answer, prompt


def describe(path):
    """Title, folder and time of the last real message (file times change on app exit)."""
    title = folder = last = None
    for record in tail(path, TAIL_BYTES[0]):
        title = title or record.get("customTitle")
        folder = folder or record.get("cwd")
        if last is None and record.get("type") in ("user", "assistant") and record.get("timestamp"):
            try:
                last = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00")).timestamp()
            except ValueError:
                pass
        if title and folder and last:
            break
    return {"name": title, "cwd": folder or path.parent.name, "status": "closed"}, last


def find_question(text):
    """The part of the last message that asks for something. Code blocks are ignored."""
    text = re.sub(r"```.*?(```|$)", " ", text or "", flags=re.S)
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if parts and "?" in parts[-1]:
        return parts[-1]
    waiting = [p for p in parts if WAITING_PHRASES.search(p)]
    return waiting[-1] if waiting else None


def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def shorten(text, limit):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def folder_name(session):
    return re.split(r"[\\/]", (session.get("cwd") or "").rstrip("\\/"))[-1]


def collect(name, hours):
    now = time.time()
    own = os.environ.get("CLAUDE_CODE_SESSION_ID")
    live = {}
    for path in (config_dir() / "sessions").glob("*.json"):
        data = read_json(path)
        if isinstance(data, dict) and data.get("sessionId"):
            live[data["sessionId"]] = data
    found = []
    for path in (config_dir() / "projects").glob("*/*.jsonl"):
        try:
            age = now - path.stat().st_mtime
            if path.stem == own or (not name and age > hours * 3600):
                continue
            info, last = describe(path)
            agents = sum(now - a.stat().st_mtime < AGENT_FRESH_SECONDS
                         for a in (path.with_suffix("") / "subagents").glob("*.jsonl"))
        except OSError:
            continue
        info.update({k: v for k, v in live.get(path.stem, {}).items() if k in ("name", "status") and v})
        age = now - last if last else age
        title = info.get("name") or "(untitled)"
        if (not name and age > hours * 3600) or name.casefold() not in title.casefold():
            continue
        found.append((age, title, info, path, agents))
    return sorted(found, key=lambda item: item[0])


def show_waiting(sessions):
    skipped = read_json(reminders.state_dir() / "skipped.json") or {}
    count = 0
    for age, title, info, path, agents in sessions:
        status = info.get("status")
        if status == "busy" or agents:
            continue
        answer, _ = last_messages(path)
        question = find_question(answer)
        if status not in ("idle", "closed"):
            question = f"Waiting on screen for an answer or approval ({status}). " + (question or "")
        if not question or skipped.get(path.stem) == fingerprint(question):
            continue
        count += 1
        print(f"## {title} [{path.stem[:8]}; {age / 3600:.0f} h ago; {folder_name(info)}]")
        print(f"Question: {shorten(question, 500)}")
        print(f"Context: {shorten(answer, 300)}\n")
    if not count:
        print("No session is waiting for an answer.")


def skip(sessions, ident):
    match = [s for s in sessions if s[3].stem.startswith(ident)]
    if len(match) != 1:
        raise SystemExit(f"{ident}: {len(match)} sessions match.")
    _, title, _, path, _ = match[0]
    question = find_question(last_messages(path)[0])
    if not question:
        raise SystemExit("That session has no open question.")
    store = reminders.state_dir() / "skipped.json"
    skipped = read_json(store) or {}
    skipped[path.stem] = fingerprint(question)
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(skipped, indent=1), encoding="utf-8")
    print(f"Skipped: {title}")


def show_status(sessions, name):
    if not name and (soon := reminders.upcoming()):
        print("## Reminders\n" + "\n".join(soon) + "\n")
    if not sessions:
        print("No matching session.")
        return
    for age, title, info, path, agents in sessions[: 5 if name else None]:
        status = {"busy": "working"}.get(info.get("status"), info.get("status"))
        if agents:
            status += f", {agents} sub-agent(s) working"
        print(f"## {title} [{status}; last activity {age / 60:.0f} min ago; {folder_name(info)}]")
        if not name and age > QUIET_SECONDS and not agents and info.get("status") in ("idle", "closed"):
            continue
        answer, prompt = last_messages(path)
        print(f"Last request: {shorten(prompt, 160)}")
        print(f"Last message: {shorten(answer, 2500 if name else 350)}\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", nargs="?", default="")
    parser.add_argument("--hours", type=float)
    parser.add_argument("--waiting", action="store_true")
    parser.add_argument("--skip", metavar="ID")
    args = parser.parse_args(argv)
    hours = args.hours or (72 if args.waiting or args.skip else 12)
    sessions = collect(args.name, hours)
    if args.skip:
        skip(sessions, args.skip)
    elif args.waiting:
        show_waiting(sessions)
    else:
        show_status(sessions, args.name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()

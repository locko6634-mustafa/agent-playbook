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
import glob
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
MARK = re.compile(r"[?？؟]")
WAITING_PHRASES = re.compile(
    r"waiting for you|need your (?:decision|approval|answer)|(?:let me know|please tell me) (?:which|what|if|whether)"
    r"|reply with|(?:senden|sizden) (?:cevap |onay |karar )?bekl"
    r"|senin karar|sizin karar|onay[ıi]n\w* bekl|cevab\w* bekl", re.I)
NOT_NEEDED_BEFORE = re.compile(r"(?:\bnothing|\bno one|\bno longer|\bnot|n't)(?: \w+)?\s*$", re.I)
NOT_NEEDED_AFTER = re.compile(r"[^.,;!\n]*\b(?:yok|değil|kalmadı)\b", re.I)

LIST_ITEM = re.compile(  # "- x", "1. x", "A) x", "**A)** x", "**Option A:** x", "### A", "| x"
    r"(?:\*\*|__)?(?:[-*•]\s|\d+[.)]|[A-Za-z][.):](?:\*\*|__)?\s|(?:option|seçenek) \w+\b|\|)"
    r"|#{1,6} (?:(?:option|seçenek) )?\w{1,2}\b(?=[.):\s]|$)", re.I)
CODE_BLOCK = re.compile(r"^[ \t]*(```|~~~).*?(?:^[ \t]*\1|\Z)", re.S | re.M)
NOT_PROSE = re.compile(r"`[^`]*`|\]\([^)]*\)|https?://\S+")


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
        lines = file.read().decode("utf-8", "ignore").split("\n")  # splitlines() also cuts at U+2028
    for text in reversed(lines):
        try:
            record = json.loads(text)
        except ValueError:
            continue
        if isinstance(record, dict):
            yield record


def text_of(record):
    """The last text in an assistant record, or None."""
    message = record.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    for block in reversed(content if isinstance(content, list) else []):
        if isinstance(block, dict) and block.get("type") == "text":
            if isinstance(block.get("text"), str) and block["text"].strip():
                return block["text"]
    return None


def last_messages(path):
    """The assistant's last text, the user's last prompt, and the assistant's newest record."""
    for size in TAIL_BYTES:
        answer = prompt = newest = None
        for record in tail(path, size):
            kind = record.get("type")
            if kind == "last-prompt" and prompt is None and isinstance(record.get("lastPrompt"), str):
                prompt = record["lastPrompt"]
            elif kind == "assistant" and not record.get("isSidechain"):
                newest = newest or record
                answer = answer or text_of(record)
            if answer and prompt:
                break
        if answer:
            break
    return answer, prompt, newest


def describe(path):
    """Title, folder and time of the last real message (file times change on app exit)."""
    title = generated = folder = last = None
    for record in tail(path, TAIL_BYTES[0]):
        record = {k: v for k, v in record.items() if isinstance(v, str)}
        title = title or record.get("customTitle")
        generated = generated or record.get("aiTitle")
        folder = folder or record.get("cwd")
        if last is None and record.get("type") in ("user", "assistant") and record.get("timestamp"):
            try:
                last = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00")).timestamp()
            except (ValueError, OverflowError, OSError):
                pass
        if title and folder and last:
            break
    return {"name": title or generated, "cwd": folder or path.parent.name, "status": "closed"}, last


def asks(text):
    return bool(MARK.search(NOT_PROSE.sub(" ", text)))


def phrase_in(text):
    """The first phrase such as "need your approval", unless the sentence says the opposite."""
    for match in WAITING_PHRASES.finditer(text):
        if not NOT_NEEDED_BEFORE.search(text[:match.start()]) and not NOT_NEEDED_AFTER.match(text, match.end()):
            return match
    return None


def split_question(text):
    """(what stands before it, the question with its options), or ("", None).

    This is a guess from the layout, so it can miss a question or show a harmless one.
    """
    text = CODE_BLOCK.sub("\n\n", text or "")
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    is_list = [bool(LIST_ITEM.match(p)) for p in parts]
    start = None
    for i in reversed(range(len(parts))):
        closing = is_list[i + 1:].count(False)  # with more said after it, it was probably answered
        if asks(parts[i]) and closing <= (2 if any(is_list[i + 1:i + 2]) else 1):
            start = i
            break
    if start is None:
        start = next((i for i in reversed(range(len(parts))) if phrase_in(parts[i])), None)
        if start is None:
            return "", None
        return "\n".join(parts[:start]), parts[start]
    if is_list[start]:  # show the whole list and the line that introduces it
        while start and is_list[start]:
            start -= 1
        if not is_list[start] and not (asks(parts[start]) or parts[start].endswith(":")):
            start += 1
    while start and not is_list[start - 1] and asks(parts[start - 1]):
        start -= 1
    return "\n".join(parts[:start]), "\n".join(parts[start:])


def find_question(text):
    return split_question(text)[1]


def shorten(text, limit):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def shorten_question(text, limit=300):
    """Like shorten, but what is cut is never the question itself."""
    text = " ".join(text.split())
    marks = list(MARK.finditer(NOT_PROSE.sub(lambda m: "x" * len(m.group()), text)))
    point = marks[-1] if marks else phrase_in(text)
    end = point.end() if point else 0
    if len(text) <= limit or end <= limit:
        return shorten(text, limit)
    return "…" + text[end - limit:end].lstrip() + ("…" if end < len(text) else "")


def folder_name(session):
    return re.split(r"[\\/]", (session.get("cwd") or "").rstrip("\\/"))[-1]


def collect(name, hours, ident=""):
    now = time.time()
    own = os.environ.get("CLAUDE_CODE_SESSION_ID")
    live = {}
    for path in (config_dir() / "sessions").glob("*.json"):
        data = read_json(path)
        if isinstance(data, dict) and isinstance(data.get("sessionId"), str):
            live[data["sessionId"]] = {k: data[k] for k in ("name", "status") if data.get(k) and isinstance(data[k], str)}
    found = []
    for path in (config_dir() / "projects").glob(f"*/{glob.escape(ident)}*.jsonl"):
        try:
            age = now - path.stat().st_mtime
            if path.stem == own or (not name and age > hours * 3600):
                continue
            info, last = describe(path)
            agents = sum(now - a.stat().st_mtime < AGENT_FRESH_SECONDS
                         for a in (path.with_suffix("") / "subagents").glob("*.jsonl"))
        except OSError:
            continue
        info.update(live.get(path.stem, {}))
        age = now - last if last else age
        title = info.get("name") or "(untitled)"
        if (not name and age > hours * 3600) or name.casefold() not in title.casefold():
            continue
        found.append((age, title, info, path, agents))
    return sorted(found, key=lambda item: item[0])


def open_question(info, messages):
    """(note, question, text before it, key), or None. The key changes with every new request."""
    answer, _, newest = messages
    before, question = split_question(answer)
    note = ""
    if info.get("status") not in ("idle", "busy", "closed"):
        note = f"Waiting on screen for an answer or approval ({info.get('status')}). "
    if not question and not note:
        return None
    key = hashlib.sha256(json.dumps(newest, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    return note, question or "", before, key


def look_at(info, path):
    """(last messages, open question). One session with a surprise in it must not stop the report."""
    try:
        messages = last_messages(path)
        return messages, open_question(info, messages)
    except Exception as error:  # the transcript format is undocumented
        return (f"(could not be read: {type(error).__name__})", "", None), None


def load_skipped():
    data = read_json(reminders.state_dir() / "skipped.json")
    return data if isinstance(data, dict) else {}


def show_waiting(sessions):
    skipped = load_skipped()
    count = 0
    for age, title, info, path, agents in sessions:
        if info.get("status") == "busy" or agents:
            continue
        (answer, _, newest), found = look_at(info, path)
        if newest is None and answer:
            print(f"## {title} [{path.stem[:8]}] {answer}\n")
        if not found or skipped.get(path.stem) == found[3]:
            continue
        note, question, before, _ = found
        count += 1
        rows = question.splitlines()
        print(f"## {title} [{path.stem[:8]}; {age / 3600:.0f} h ago; {info.get('cwd')}]")
        print("Question: " + note + "\n".join(map(shorten_question, rows[:40])) + ("\n…" if len(rows) > 40 else ""))
        print(f"Before it: {shorten(before, 300)}\n" if before else "")
    if not count:
        print("No session is waiting for an answer.")


def skip(sessions, ident):
    if len(sessions) != 1:
        raise SystemExit(f"{ident}: {len(sessions)} sessions match.")
    _, title, info, path, _ = sessions[0]
    found = open_question(info, last_messages(path))
    if not found:
        raise SystemExit("That session has no open question.")
    store = reminders.state_dir() / "skipped.json"
    skipped = load_skipped()
    skipped[path.stem] = found[3]
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(skipped, indent=1), encoding="utf-8")
    print(f"Skipped: {title}")


def show_status(sessions, name):
    try:
        soon = [] if name else reminders.upcoming()
    except SystemExit as damaged:
        soon = [str(damaged)]
    if not name:
        print(f"Now: {datetime.now():%Y-%m-%d %H:%M, %A}\n")
    if soon:
        print("## Reminders\n" + "\n".join(soon) + "\n")
    if not sessions:
        print("No matching session.")
        return
    skipped = load_skipped()
    for age, title, info, path, agents in sessions[: 5 if name else None]:
        status = {"busy": "working"}.get(info.get("status"), info.get("status"))
        if agents:
            status += f", {agents} sub-agent(s) working"
        print(f"## {title} [{status}; last activity {age / 60:.0f} min ago; {folder_name(info)}]")
        (answer, prompt, _), found = look_at(info, path)
        if agents or info.get("status") == "busy":
            found = None
        if found and skipped.get(path.stem) != found[3]:
            print(f"Waits for you: {found[0]}{shorten_question(found[1])}")
        if not name and age > QUIET_SECONDS and not agents and info.get("status") in ("idle", "closed"):
            continue
        print(f"Last request: {shorten(prompt, 160)}")
        print(f"Last message: {shorten(answer, 2500 if name else 350)}\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", nargs="?", default="")
    parser.add_argument("--hours", type=float)
    parser.add_argument("--waiting", action="store_true")
    parser.add_argument("--skip", metavar="ID")
    args = parser.parse_args(argv)
    if args.skip:
        skip(collect("", float("inf"), args.skip), args.skip)
    elif args.waiting:
        show_waiting(collect(args.name, args.hours or 72))
    else:
        show_status(collect(args.name, args.hours or 12), args.name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()

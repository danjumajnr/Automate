#!/usr/bin/env python3
"""Simple TPM automation script.

Reads a CSV task export and generates:
1) A daily status summary grouped by owner.
2) Follow-up reminder messages for overdue and due-soon tasks.

Expected CSV columns:
- task_id
- title
- owner
- due_date (YYYY-MM-DD)
- status
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path


@dataclass
class Task:
    task_id: str
    title: str
    owner: str
    due_date: date
    status: str

    @property
    def is_done(self) -> bool:
        return self.status.strip().lower() in {"done", "closed", "complete", "completed"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automate TPM daily reporting and reminders")
    parser.add_argument("--input", required=True, help="Input CSV file of tasks")
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where report and reminders will be written",
    )
    parser.add_argument(
        "--due-soon-days",
        type=int,
        default=3,
        help="Number of days to consider a task due soon (default: 3)",
    )
    return parser.parse_args()


def parse_date(raw: str) -> date:
    return datetime.strptime(raw.strip(), "%Y-%m-%d").date()


def load_tasks(csv_path: Path) -> list[Task]:
    tasks: list[Task] = []
    with csv_path.open(newline="", encoding="utf-8") as fp:
        reader = csv.DictReader(fp)
        required = {"task_id", "title", "owner", "due_date", "status"}
        if not required.issubset(set(reader.fieldnames or [])):
            missing = ", ".join(sorted(required - set(reader.fieldnames or [])))
            raise ValueError(f"Missing required columns: {missing}")

        for row in reader:
            tasks.append(
                Task(
                    task_id=row["task_id"].strip(),
                    title=row["title"].strip(),
                    owner=row["owner"].strip(),
                    due_date=parse_date(row["due_date"]),
                    status=row["status"].strip(),
                )
            )
    return tasks


def build_status_summary(tasks: list[Task], today: date) -> str:
    lines = [f"TPM Daily Summary ({today.isoformat()})", "=" * 40, ""]

    owners = sorted({task.owner for task in tasks})
    for owner in owners:
        owned = [t for t in tasks if t.owner == owner]
        done = sum(t.is_done for t in owned)
        open_tasks = [t for t in owned if not t.is_done]

        lines.append(f"Owner: {owner}")
        lines.append(f"  Total tasks: {len(owned)}")
        lines.append(f"  Completed: {done}")
        lines.append(f"  Open: {len(open_tasks)}")

        if open_tasks:
            lines.append("  Next priorities:")
            for task in sorted(open_tasks, key=lambda t: t.due_date)[:5]:
                lines.append(
                    f"    - [{task.task_id}] {task.title} (due {task.due_date.isoformat()}, status: {task.status})"
                )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_reminders(tasks: list[Task], today: date, due_soon_days: int) -> str:
    due_soon_cutoff = today + timedelta(days=due_soon_days)
    pending = [t for t in tasks if not t.is_done]

    overdue = sorted([t for t in pending if t.due_date < today], key=lambda t: t.due_date)
    due_soon = sorted([t for t in pending if today <= t.due_date <= due_soon_cutoff], key=lambda t: t.due_date)

    lines = [f"TPM Follow-up Reminders ({today.isoformat()})", "=" * 40, ""]

    if overdue:
        lines.append("Overdue tasks:")
        for t in overdue:
            lines.append(
                f"- {t.owner}: Please update [{t.task_id}] {t.title} (was due {t.due_date.isoformat()})."
            )
        lines.append("")

    if due_soon:
        lines.append(f"Due within {due_soon_days} day(s):")
        for t in due_soon:
            lines.append(
                f"- {t.owner}: Reminder for [{t.task_id}] {t.title} (due {t.due_date.isoformat()})."
            )
        lines.append("")

    if not overdue and not due_soon:
        lines.append("No overdue or due-soon open tasks. Great progress!")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    args = parse_args()
    today = date.today()

    tasks = load_tasks(Path(args.input))
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    summary = build_status_summary(tasks, today)
    reminders = build_reminders(tasks, today, args.due_soon_days)

    summary_path = output_dir / "daily_summary.txt"
    reminders_path = output_dir / "follow_up_reminders.txt"

    summary_path.write_text(summary, encoding="utf-8")
    reminders_path.write_text(reminders, encoding="utf-8")

    print(f"Wrote: {summary_path}")
    print(f"Wrote: {reminders_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

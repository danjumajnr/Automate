# TPM Repetitive Task Automation

This repository contains a simple Python script that helps a technical project manager automate two repetitive activities from a task export:

1. Build a daily status summary grouped by owner.
2. Generate follow-up reminder messages for overdue and due-soon tasks.

## Script

- `scripts/tpm_automation.py`

## Input format

Provide a CSV with the following headers:

- `task_id`
- `title`
- `owner`
- `due_date` (format: `YYYY-MM-DD`)
- `status`

## Run

```bash
python3 scripts/tpm_automation.py --input tasks.csv --output-dir output --due-soon-days 3
```

## Output

The script writes:

- `output/daily_summary.txt`
- `output/follow_up_reminders.txt`

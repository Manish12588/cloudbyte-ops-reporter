# CloudByte Ops Reporter

CloudByte is a made-up company: the access log and staff roster in this repo are invented sample data, and this reporter is a course project from a cloud bootcamp.

The reporter reads a web access log and a staff roster, and prints a plain-text summary of who did what and what went wrong: the busiest users, hours and actions, activity by department, the most requested paths, and the failed requests (status 404 or 500) by department and by path. It's meant for an operations team that wants a quick daily picture without reading the raw log.

## Running it

I ran it on Python 3.12.2. There is nothing to install: `requirements.txt` names no package, and the reporter uses only Python's standard library.

Run it from the repo folder. Its default input files, `cloudbyte_access.log` and `users.csv`, are looked up relative to the folder you run it in, so from anywhere else it stops with `FileNotFoundError`.


Print the full report for the sample log:

```bash
python3 cloudbyte_report.py
```

Add a breakdown of one person's actions:

```bash
python3 cloudbyte_report.py --user alice
```

Name the log file explicitly, and show progress messages on stderr while the report itself still goes to stdout:

```bash
python3 cloudbyte_report.py --log cloudbyte_access.log -v
```

For every option, run `python3 cloudbyte_report.py --help`.

## What the output looks like

These are the first lines of a report from a scheduled run on a server:

```
CloudByte Access Report
45 events from 2026-06-15 08:42:13 to 2026-06-15 17:58:02 

2026-06-15 08:42:13 alice login
2026-06-15 08:45:01 bob login
2026-06-15 08:51:30 carol login
2026-06-15 09:03:22 dave login
2026-06-15 09:10:45 emma login
2026-06-15 09:12:08 alice upload
```

## Where it ran

The reporter ran unattended on an AWS EC2 server, once a day from cron. The server has since been deleted. [docs/deploy-notes.md](docs/deploy-notes.md) records how it was set up.

## The files you need

- `cloudbyte_report.py` is the reporter itself.
- `cloudbyte_access.log` is the sample access log it reads by default, one request per line.
- `users.csv` maps each username to a department. Every user in the log must appear in it, or the report stops with a `KeyError`.

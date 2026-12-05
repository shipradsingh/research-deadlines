# Research Deadlines

Personal conference tracker for quantum error correction, quantum computing, architecture, FPGA/hardware, AI, and systems/HPC. Based on the MIT-licensed KAIST CASYS fork of AI Deadlines; the original license is retained.

Site: https://shipradsingh.github.io/research-deadlines/

## Run locally

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/build.py
.venv/bin/python -m http.server 8765 --directory dist
```

`tracker/` contains the new static interface. Original CASYS/Jekyll files are preserved for attribution and upstream comparisons, but only `dist/` is deployed. No Jekyll dependency is required.

## Data policy

`_data/conferences/` and `tracker/ai-upstream.yml` are upstream snapshots, imported as unverified or estimated. `tracker/verified.json` is the reviewed database and takes precedence. Every verified entry needs an official source, check date, track-specific identifier, deadline type, local datetime, and timezone. Unannounced deadlines stay unknown. Do not use conference dates as submission dates. Do not infer midnight when a CFP omits the time. Add independently announced workshop deadlines as separate entries, rather than copying the parent conference deadline.

The first version includes the requested conference catalog and verified QEC, QIP, ICML, ISCA, FCCM, FPGA, MLSys, AISTATS, and OSDI editions/tracks. Other dates await verification. USENIX ATC is historical and is not treated as an upcoming conference. New editions, workshop calls, and CFP URLs require reviewer additions; automated monitoring cannot discover every new conference site.

The daily workflow checks linked official sources and CASYS/AI Deadlines upstream data. Changed pages and failed requests are recorded in `monitor-report.json` and the workflow's `source-review-report` artifact. Reviewers must inspect these and edit `tracker/verified.json`; detection does not automatically certify or overwrite deadlines. The `monitor-state` branch retains hashes and email deduplication keys. Monitoring a newly added URL establishes a baseline; changes are reported on subsequent runs. Page changes can be unrelated to deadlines.

## Calendars and watchlists

Subscribe using the calendar selector on the website. Live feeds are `deadlines.ics` (all), `quantum.ics` (quantum computing and QEC), `qec.ics`, `architecture.ics`, `hardware.ics`, `ai.ics`, and `systems.ics`. The old project-specific feed remains available for existing subscriptions. These include verified entries only, stable event IDs, UTC timestamps, and display alarms at 60/30/14/7/1 days. Subscription polling intervals and support for imported alarms differ by calendar app: verify notifications in Outlook/Apple/Google. A downloaded watchlist is a snapshot, not a live subscription. Personal watchlists stay in browser localStorage and do not sync between devices.

## Deployment

The `.github/workflows/tracker.yml` workflow runs on pushes to `gh-pages`, manual dispatch, and a daily schedule. Enable GitHub Pages with source **GitHub Actions**. Only static public conference information is published; recipient and SMTP credentials remain secrets. The workflow tests UTC/AoE/DST conversion and calendar inclusion/formatting before building. GitHub Actions free-tier quotas and platform availability apply.

Microsoft setup guide: https://support.microsoft.com/en-gb/workflows/send-messages-in-teams-using-incoming-webhooks

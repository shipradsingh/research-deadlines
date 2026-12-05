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

## Email activation

The workflow runs daily at 14:17 UTC (07:17 MST / 08:17 MDT), subject to GitHub scheduling delays. It sends reminders for all verified deadlines at 60/30/14/7/1 calendar days before the UTC deadline. Set `EMAIL_COLLECTION: tailcut` in the workflow to limit email to TailCut.

The recipient is configured using the `EMAIL_TO` GitHub Actions secret. To activate delivery, a sender with SMTP submission enabled is required. In **Settings → Secrets and variables → Actions**, add:

- `SMTP_HOST`
- `SMTP_PORT` (typically 587; this implementation requires STARTTLS)
- `SMTP_USER`
- `SMTP_PASSWORD` (an app password or SMTP service credential, never a university account password)
- `EMAIL_FROM` (a sender authorized by that service)

A university inbox can receive messages without using the university as the sender. If university SMTP disallows password authentication, use an approved transactional sender. Do not paste credentials into chat or commit them. Missing sender secrets cause an explicit “Email not activated” log entry; they do not stop publishing. No email is sent until a reminder is due. Deduplication is durable, but a failure after SMTP delivery and before state persistence could cause a duplicate. Scheduled workflows may be disabled on inactive public repositories; check Actions health periodically.

## Deployment

The `.github/workflows/tracker.yml` workflow runs on pushes to `gh-pages`, manual dispatch, and a daily schedule. Enable GitHub Pages with source **GitHub Actions**. Only static public conference information is published; recipient and SMTP credentials remain secrets. The workflow tests UTC/AoE/DST conversion and calendar inclusion/formatting before building. GitHub Actions free-tier quotas and platform availability apply.

## Teams notifications

Teams delivery is independent of email and uses the same 60/30/14/7/1-day schedule. It sends one Adaptive Card per verified deadline, with Mountain Time, official cutoff, CFP link, and track restrictions. `TEAMS_COLLECTION: all` in the workflow can be changed to `tailcut`.

Activation:

1. In Teams, open **Workflows** and create **Post to a chat when a webhook request is received** or the corresponding channel template. Select the intended destination and confirm the Teams connection.
2. For this GitHub sender, the webhook trigger must support the **Anyone** authentication option. The secret URL authorizes posting through that specific workflow; anyone who obtains it could trigger posts. Keep it confidential. If your organization disallows this option, ask IT for an approved authenticated integration instead; this sender does not implement tenant OAuth.
3. Copy the generated URL into the GitHub repository's **Settings → Secrets and variables → Actions → New repository secret**, named `TEAMS_WEBHOOK_URL`. Do not put the URL in an issue, chat message, or source file.
4. Run the tracker workflow manually or wait for the daily run. It sends only when a deadline reaches a configured reminder day. HTTP acceptance does not prove that Teams posted the card: check the Teams workflow run history and destination for end-to-end confirmation. Enable channel/chat notifications in Teams as desired; the webhook does not control personal toast or mobile notification settings.

Delivery deduplication is separate from email. Successful HTTP submissions are recorded after each card. A crash between submission and saved state can still duplicate a card. Workflows are owned by users, so keep their connection active and consider a co-owner for a shared lab channel.

Microsoft setup guide: https://support.microsoft.com/en-gb/workflows/send-messages-in-teams-using-incoming-webhooks

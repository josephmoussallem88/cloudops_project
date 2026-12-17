# AWS Certified CloudOps Engineer Diagnostic Agent v2

The original interactive 25-question diagnostic is retained. **New in v2:** official AWS source monitoring and a live-source status panel.

## Activate unattended checks (one-time setup)

1. Create a **new GitHub repository** (public repository on GitHub Free; GitHub Pages availability depends on plan). **Do not upload private Fujitsu/Udemy materials or personal reports.**
2. Place **all contents** of this package in the repository root, including `.github/workflows/update.yml` (enable viewing hidden files when extracting). Commit to the default `main` branch.
3. In the repository select **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. Open **Actions → Monitor official AWS SOA-C03 guide and publish dashboard → Run workflow** to initialize the first source snapshot and deploy the website.
5. View the published website URL on Settings → Pages after the workflow succeeds.
6. Future checks are **scheduled daily at approximately 05:23 UTC** (GitHub scheduling is best effort; can be delayed or disabled in inactive public repos). The update job commits `data/official_status.json` and republishes the website. You may run it manually as well.

## What refreshes automatically?

- The `data/official_status.json` publication time, detected exam guide version, per-source fingerprint, and domain heading outlines.
- The UI checks the status JSON when loaded and displays a *review needed* banner if official monitored sources have changed relative to the original baseline.
- If an upstream AWS fetch fails, the job fails without publishing a successful new snapshot. The displayed last-checked timestamp stays old.

## What does NOT refresh automatically?

- The **25 answer keys and practice questions** are not silently rewritten. Automatic rewriting without a verified answer source could teach incorrect information. Official changes are **flagged for human review**.
- No actual AWS exam questions are used. The app is independent and neither an official practice exam nor an AI API integration.
- This does not create a native Copilot agent; the monitoring requires GitHub Actions and the live dashboard requires hosting. Opening `index.html` from your computer still runs the existing diagnostic offline, but the live monitor will report that automatic checks require deployment.

## Clearing a review warning after inspecting AWS changes

1. Check the changed guide source URLs using the dashboard and revise impacted content/answer keys in `index.html` if needed.
2. Open `data/official_status.json` and copy each changed source's current `sha256` into its corresponding `approved_sha256`.
3. Commit the reviewed changes. On the next run, the banner clears if AWS has not changed again.

**Save your results:** The application uses browser-local storage. Export JSON/CSV reports regularly. Different devices and a different website origin do not share browser history. Avoid publishing personal exported files in your repository.

## Run monitoring locally (develop/test)

`python3 scripts/update_aws.py`

Needs Internet access, uses Python standard library, no API key. Running it without a previous snapshot establishes the baseline. For offline automated tests: `python3 scripts/test_update.py`.

## Official references

- https://docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/sysops-administrator-associate-03.html
- https://docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/soa-03-revisions.html
- https://aws.amazon.com/fr/certification/certified-cloudops-engineer-associate/

This tool is **not affiliated with AWS**. Your Fujitsu-hosted Udemy course is linked in the app; it is not mirrored or ingested.

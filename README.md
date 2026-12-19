# TrialRun | Practice kit, milestones 1 and 2

Prepared before the Singapore HackSprint. Check [the event rules](https://luma.com/daytonasgdec) with the organisers before using pre-event code. Disclose any reuse. If building must start onsite, use this only for rehearsal and implement the entry there. The scripted tests are fixtures. Autonomous agents start in milestone 3.

## Run the shop first

Open PowerShell in this folder. The shop uses only the standard library. For the full practice kit use Python 3.12. The pinned packages require Python 3.10 or newer. If .venv already exists and dependencies are installed, skip setup.

    & "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pip check
    .\.venv\Scripts\python.exe -m playwright install chromium --only-shell

In VS Code use Python > Select Interpreter and choose .venv. No activation or system PATH changes are needed. Start one shop instance.

    .\.venv\Scripts\python.exe shop.py

Open [the practice shop](http://127.0.0.1:8765/). Keep this terminal open. Ctrl+C stops it. On Windows you can also double-click Start-Windows.bat and refresh if the browser opens first. Use a second terminal in this folder for the other commands. If Windows only recognises py, replace python with py.

| Try this | Expected behaviour |
|---|---|
| [Registration wall](http://127.0.0.1:8765/?mode=wall) | A shopper who refuses registration cannot finish. Registration creates a synthetic account without personal details. |
| [Guest](http://127.0.0.1:8765/?mode=guest) | Choose Continue as guest. A completed order creates no account. |
| [Silent signup](http://127.0.0.1:8765/?mode=silent) | Choose Continue as guest. The receipt says guest but the mock store creates an account. |
| [Long path](http://127.0.0.1:8765/?mode=guest&flow=long) | Three extra screens push the purchase past a five-action budget. |

Try Arc 01 at S$45. Checkout adds S$8 delivery, exceeding a S$50 total budget. Drift 02 fits at S$47. The bag holds one product at a time. A new selection replaces the old one.

After each payment, run the following in the second terminal to inspect the latest receipt and account count. Check the receipt ID matches the one on screen. A blocked attempt has no new receipt.

    .\.venv\Scripts\python.exe verify.py

For a specific attempt, open the browser developer console on the shop tab and enter run before reloading. Copy the UUID without quotes. Use it even for blocked attempts, since the default command shows the latest completed purchase.

    .\.venv\Scripts\python.exe verify.py YOUR_RUN_ID

Compare a guest purchase with silent signup. Both receipts say guest. The verifier checks the submitted registration choice, order account link and actual SQLite account count for the run. A guest with either an account link or a new account fails. Older orders without a saved choice return UNKNOWN. NO ORDER can also mean an unknown ID. Confirm the wall in the browser.

## Local regression checks

    .\.venv\Scripts\python.exe test_store.py
    .\.venv\Scripts\python.exe smoke.py

The first command checks order validation, duplicate requests and independent account evidence. The second runs eight scripted Chromium journeys with separate browser contexts and run IDs in a temporary database. It checks the registration wall, explicit signup, both guest outcomes, the long flow and switching to Drift. It continues beyond action five to test the entire long checkout. No AI decisions are involved.

Inspect latest.png, blocked.png, guest.png, silent.png and report.json. With shop.py running, [view the catalogue screenshot](http://127.0.0.1:8765/latest.png). The temporary database is discarded after testing. Use verify.py for the persistent practice shop only.

### Live provider checks

Live requests may use sponsor credits. Copy the template once, then fill in the private .env file locally with the workshop keys and model IDs. Never share or commit it. Only cloud.py loads this file. Existing environment variables take precedence.

    if (!(Test-Path .env)) { Copy-Item .env.example .env }

Run the appropriate check from this folder.

    .venv/Scripts/python.exe cloud.py models
    .venv/Scripts/python.exe cloud.py browser

The first command checks for non-empty chat replies from both providers using the Singapore Qwen endpoint and Nosana inference. The second creates one Daytona v2 sandbox, sends only the fixture files, installs Chromium and Playwright, runs the scripted tests, downloads artifacts to daytona-results and requests deletion in a finally block. Check the dashboard after any interruption. Use a Linux image with Python 3.10+, venv, Chromium system libraries and outbound package access. If installation fails, ask for the workshop browser image. The sandbox receives only the shop, catalogue, HTML, smoke tests and verifier. Local artifacts stay separate.

### Verification and scope

Local Chromium and SQLite checks passed during practice. The Daytona SDK interface and cleanup paths were checked with mocks only. Live provisioning, remote screenshots, model responses and Alook collaboration remain unverified. Confirm sponsor requirements and practice code eligibility with the organisers. No real payments, autonomous customers or deployment are included.

### References

[Daytona quickstart](https://www.daytona.com/docs/quickstart) · [Qwen Singapore](https://docs.qwencloud.com/developer-guides/getting-started/singapore-regional-access-information) · [Nosana inference](https://learn.nosana.com/llm/)

[Inspector](https://github.com/wlu03/Inspector) inspired browser interaction. [A/B GPT](https://github.com/RogutKuba/daytona-hackathon) inspired paired runs. The practice fixture focuses on checking the customer promise against stored account changes.

# Browser Extension Permission Auditor

A command-line tool that scans your installed browser extensions (Chrome, Chromium, Brave, Edge, and Firefox) and flags which ones have risky permission combinations, something most people never check before clicking "Add extension."

## Why this matters
Browser extensions can request permissions like reading and modifying data on every website you visit, reading your cookies, or intercepting your web traffic. A malicious or poorly-secured extension with broad permissions can see your banking logins, emails, and everything you type. Most antivirus tools don't check this, and most users never read what permissions an extension actually holds.

## Features
- Scans both Chromium-based browsers and Firefox, using each browser's own extension storage format
- Reads each extension's actual declared/granted permissions
- Resolves extension names correctly even when Chrome stores them as translation placeholders
- Flags high-risk permissions (webRequest, debugger, nativeMessaging, etc.)
- Flags medium-risk permissions (cookies, scripting, tabs, clipboard access, etc.)
- Flags extensions with access to all websites, and separately highlights extensions with properly scoped, limited access
- Explains each risky permission in plain English
- Recognizes known, reputable extensions and notes when broad access is expected for their function
- Rates each extension as HIGH / MEDIUM / LOW risk
- Lets you quickly open any extension's store page (Chrome Web Store or addons.mozilla.org) to verify what it is
- Colorful terminal menu, sorted by risk level

## Install
```bash
git clone https://github.com/nikhileshk0375-hash/extension-auditor.git
cd extension-auditor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python3 menu.py
```

## How each browser is scanned
- **Chrome/Chromium**: each extension has its own folder containing a `manifest.json`, which declares its permissions directly.
- **Firefox**: all extension metadata is centralized in a single `extensions.json` file inside the Firefox profile folder. This tool reads the `userPermissions` field, which reflects permissions actually granted at runtime, since Firefox extensions often request permissions dynamically rather than declaring everything upfront.

## Important note on permission risk vs. actual risk
A permission being flagged does NOT mean an extension is malicious. It means the extension has the technical capability to do something invasive, which may be entirely legitimate (e.g. a dark mode extension needs broad page access to re-style every page you visit). This tool reports declared/granted capabilities, not actual behavior, and includes a small list of known, reputable extensions to add context where broad permissions are expected and normal.

## Limitations
- Risk scoring is based on known-risky permission names, not runtime behavior analysis
- The "known reputable" list is a small, manually maintained starting point, not a comprehensive or official registry
- Does not check the extension's actual code, only its declared/granted permissions

## Built with
Python, colorama, pyfiglet

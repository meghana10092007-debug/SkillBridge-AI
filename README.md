# SkillBridge AI — Enhanced Student Career & Learning Platform

## New features
- Camera + microphone recording for mock interview, communication and group discussion practice. Recordings can be previewed and saved to the local server.
- Learning Hub: upload MP4, WEBM, OGG or MOV lessons and let students watch them in the browser.
- Career roadmap recommendations generated from the student's latest saved assessment scores (rules-based and transparent).
- Internship board: administrator can add new releases; newest entries display first.
- Dashboard with a circular overall readiness score, colored skill bars, radar-style visual, and module shortcuts.
- Flask + SQLite; local persistence.

## Run on Windows PowerShell
Open this folder (the folder containing app.py) in VS Code:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Important limitations / next integrations
- Camera and microphone recording requires browser permission and localhost or HTTPS. Media files are stored in `uploads/`; keep them private and delete them when no longer needed.
- This build records video/audio but does not transcribe speech or automatically score facial expression/body language. A speech-to-text and AI feedback service must be integrated for that.
- Career guidance is a transparent score-based rules engine using saved assessment results, not a predictive AI model.
- Internship updates are manual: add verified opportunities in the Internship Updates page. Automatic monitoring requires a selected job-board API/feed and its credentials; no live feed is fabricated.
- The course upload page is currently an administrator-style upload interface without login/role protection. Add authentication and access controls before deploying publicly.
- Use only learning videos you own or have permission to distribute.
- This local development server is not production-hardened.

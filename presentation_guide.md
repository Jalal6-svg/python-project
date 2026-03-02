# 🎓 YT-Vantage — Presentation Guide

This document is your complete prep kit for the **5-minute Telegram Bot Design Presentation** (100 marks). Every slide maps directly to a rubric section so you hit every scoring point.

---

## 📋 Rubric Breakdown (Quick Reference)

| Section | Marks | Key Things to Show |
|---|---|---|
| Users & Problem | 10 | User group, 2 problems, 1 impact |
| Nested Conversation Flow | 30 | Diagram with entry, 3+ levels, branches, validation, end state |
| Python Technical Plan | 10 | Python ver, framework, polling/webhook, folder structure |
| Error Handling | 10 | 2 validation rules, invalid input handling, try/except + logging |
| Gantt Timeline | 30 | 4–6 weeks, tasks per week, logical order, testing last |
| Presentation Quality | 20 | Clean slides, clear delivery, 4:30–5:15 duration |

---

## 🧠 Professor Q&A Prep

### "Why Asynchronous Programming?"
"A Telegram bot serves multiple users simultaneously. If one user requests a comparison, a synchronous program would freeze while waiting for the YouTube API. Using `async`/`await` with `aiogram` lets the bot send a request for User A and immediately serve User B while waiting. This makes the bot scalable and responsive."

### "How do you manage YouTube API Limits?"
"The YouTube Data API has strict daily quotas. We implemented a caching layer using SQLite — when channel data is fetched, it's cached locally with a TTL (time-to-live). Repeated queries hit the local database instead of the API. A background task prunes stale cache every hour."

### "How do you handle API failures?"
"We implemented a retry decorator with exponential backoff. If YouTube returns a 500 or drops a connection, the bot automatically retries with increasing delays before giving up. Users only see an error if all retries fail."

### "Why Docker?"
"Docker solves the 'it works on my machine' problem. The Dockerfile packages the bot with all dependencies into an isolated container that runs identically on Mac, Linux, or cloud servers."

### "How does the Shorts/VODs button work?"
"Telegram callback buttons only carry a small string. We store 'message state' in SQLite — linking the chat ID and message ID to the requested channels. When a user clicks 'Switch to Shorts', the bot reads the database to remember the original comparison context."

---

## 🤖 Gamma AI Prompt

Copy and paste into [Gamma AI](https://gamma.app/) → "Generate" → "Text to Presentation" → **10 slides**.

```text
Create a professional, visually clean 10-slide PDF presentation for a university project called "YT-Vantage". This is a Telegram bot built in Python that compares YouTube channel performance. The presentation follows a strict academic structure.

[CRITICAL DESIGN INSTRUCTION: DO NOT generate robot/cyborg illustrations. Use Telegram smartphone UI mockups, YouTube logos, data charts, code snippets, and Gantt charts. Keep slides uncluttered and readable.]

─────────────────────────────────────
Slide 1: Title Slide (not graded)
─────────────────────────────────────
- Title: YT-Vantage
- Subtitle: Telegram Bot for YouTube Channel Comparison
- Authors: Yasna
- Visual: Clean smartphone showing Telegram chat with YouTube analytics overlay.

─────────────────────────────────────
Slide 2: Users & Problem (10 pts)
─────────────────────────────────────
TARGET USERS:
• YouTube content creators who need to benchmark their channel against competitors.
• Digital marketing professionals who manage multiple brand channels and need quick performance snapshots.

PROBLEMS:
1. Comparing YouTube channels requires manually navigating multiple pages, tabs, and third-party websites — it's slow and fragmented.
2. Existing analytics tools (Social Blade, VidIQ) require web logins, subscriptions, or desktop access — not accessible on the go from a phone.

IMPACT:
• Creators and marketers waste significant time on repetitive manual research, delaying content strategy decisions and reducing overall productivity.

─────────────────────────────────────
Slide 3: Conversation Flow — Overview (30 pts, part 1)
─────────────────────────────────────
Show a NESTED conversation flow diagram with these elements:

ENTRY POINT: User sends /start → Bot shows Welcome message with reply keyboard buttons: [🎥 VODs] [🎬 Shorts] [ℹ️ Help]

LEVEL 1 — Main Menu:
  • User taps 🎥 VODs → enter VOD comparison flow
  • User taps 🎬 Shorts → enter Shorts comparison flow
  • User taps ℹ️ Help → show help text → return to Main Menu

LEVEL 2 — Channel Input (FSM State):
  • Bot prompts: "Send me channel names to compare (VODs/Shorts)"
  • Shows [❌ Cancel] button
  • CONDITIONAL BRANCH:
    - If user taps ❌ Cancel → clear state → return to Main Menu
    - If user sends text → proceed to validation

LEVEL 3 — Input Validation:
  • Parse input using separators (vs / , / spaces)
  • CONDITIONAL BRANCH:
    - If no valid channel names parsed → send error "Please provide at least one channel name" → return to Main Menu
    - If valid → proceed to API lookup

LEVEL 4 — Channel Resolution & API Fetch:
  • Search YouTube API for each channel name
  • CONDITIONAL BRANCH:
    - If no channels found → "❌ No valid channels found" → END
    - If some not found → show results + "⚠️ Not found: ..." warning
    - If all found → fetch top 3 videos + generate chart

LEVEL 5 — Results & Mode Switch:
  • Bot sends formatted results with inline button: [Switch to Shorts/VODs]
  • If chart available → send chart image
  • User taps Switch button → re-fetch data in new mode → display updated results
  • CONFIRMATION: Results displayed = completion stage

FINAL STATE: User can start a new comparison from Main Menu buttons at any time.

─────────────────────────────────────
Slide 4: Conversation Flow — Diagram (30 pts, part 2)
─────────────────────────────────────
Show the SAME flow as a clean visual DIAGRAM (flowchart style) with:
  • /start at the top
  • Arrows connecting each level
  • Diamond shapes for conditional branches
  • Rectangles for actions
  • Rounded rectangles for states
  • Clear labels on every arrow (e.g., "valid input", "cancel", "not found")
  • No broken or missing transitions — every path leads to an end state or back to menu
  • At least 3 nesting levels clearly visible

─────────────────────────────────────
Slide 5: Python Technical Plan (10 pts)
─────────────────────────────────────
Must explicitly state ALL of:

PYTHON VERSION: Python 3.10

TELEGRAM FRAMEWORK: aiogram 3.x (fully asynchronous, supports FSM, inline keyboards, middleware)

EXECUTION MODE: Long Polling (via dp.start_polling) — chosen for simplicity; no server/domain required

PROJECT STRUCTURE:
```
vantage/
├── bot.py              # Entry point, dispatcher setup
├── handlers.py         # Message & callback handlers, FSM states
├── services.py         # Business logic (channel resolution, report generation)
├── youtube_client.py   # YouTube Data API v3 wrapper with retry logic
├── database.py         # SQLite caching & state persistence (aiosqlite)
├── middlewares.py      # Logging & throttling middleware
├── utils.py            # Parsing, formatting helpers
├── plotting.py         # Matplotlib chart generation
├── requirements.txt    # Dependencies
├── Dockerfile          # Container image definition
└── docker-compose.yml  # Service orchestration with hot-reload
```

─────────────────────────────────────
Slide 6: Error Handling (10 pts)
─────────────────────────────────────
Must explicitly describe ALL of:

INPUT VALIDATION RULES:
1. Channel name parsing: Input is validated against three separator patterns (vs / comma / space). If no valid channel names are extracted after parsing, the bot responds with a clear error message and returns to the main menu.
2. Numeric timeout: All YouTube API operations are wrapped in asyncio.wait_for() with a 30-second timeout. If the API doesn't respond within this limit, the user receives "❌ Request timed out" instead of hanging indefinitely.

INVALID INPUT HANDLING:
• If the user sends unrecognized text outside of a compare flow → bot replies: "I didn't understand that. Tap a button below or use /help" with the main menu keyboard.
• If the user is in FSM waiting state and sends empty/invalid input → bot informs and returns to main menu.
• Throttling middleware prevents spam — users are rate-limited (1 message per 0.5s).

SYSTEM-LEVEL ERROR HANDLING:
• try/except blocks around all YouTube API calls — HttpError, IncompleteRead, SSLError are caught explicitly.
• Retry decorator with exponential backoff (3 retries, doubling delay) for transient API errors (429, 500, 502, 503, 504).
• Python logging module used throughout — all errors logged with logging.error() for debugging.
• Cache read/write errors are caught to prevent bot crashes.

─────────────────────────────────────
Slide 7: Gantt-Style Timeline (30 pts, part 1)
─────────────────────────────────────
Show a VISUAL Gantt chart (horizontal bars across weeks) with:

Week 1: Planning & Design
  • Define user requirements and bot features
  • Design conversation flow diagram
  • Research YouTube Data API v3 quotas and endpoints
  • Set up project repository (GitHub)

Week 2: Core Implementation
  • Set up project structure (bot.py, handlers.py, etc.)
  • Implement /start, /help, /compare command handlers
  • Build YouTube API client (search, fetch VODs)
  • Basic error handling

Week 3: Advanced Features
  • Implement Shorts comparison
  • Add inline keyboard (Switch to Shorts/VODs)
  • Build SQLite caching system
  • Add reply keyboard buttons (VODs / Shorts / Help)
  • Implement FSM for button-driven compare flow

Week 4: Database & Integration
  • Message state persistence in SQLite
  • Integrate Matplotlib chart generation
  • Add throttling & logging middleware
  • Dockerize the application

Week 5: Testing & Polish
  • End-to-end testing of all flows
  • Edge case testing (invalid inputs, API failures, timeouts)
  • Fix bugs and polish responses
  • Performance optimization (caching TTL tuning)

Week 6: Final Demo Preparation
  • Prepare presentation slides
  • Practice 5-minute delivery
  • Rehearse Q&A responses
  • Final demonstration dry run

─────────────────────────────────────
Slide 8: Gantt Chart — Visual (30 pts, part 2)
─────────────────────────────────────
Show the same timeline as a proper VISUAL Gantt chart with:
  • Horizontal axis: Week 1 through Week 6
  • Rows: Planning | Core Dev | Advanced Features | Database/Integration | Testing | Demo Prep
  • Color-coded bars showing each phase's duration
  • Planning BEFORE coding
  • Core logic BEFORE database
  • Testing appearing LAST (Week 5)
  • Demo prep in final week (Week 6)

─────────────────────────────────────
Slide 9: Live Demo Preview
─────────────────────────────────────
- Show a screenshot or mockup of the bot in action:
  • The welcome message with reply keyboard buttons
  • A sample comparison result with channel stats
  • The inline "Switch to Shorts" button
  • A generated comparison chart image
- Caption: "Live demonstration available during Q&A"

─────────────────────────────────────
Slide 10: Conclusion & Q&A
─────────────────────────────────────
- YT-Vantage solves a real problem: fast, mobile-friendly YouTube channel comparison via Telegram.
- Built with production-grade patterns: async architecture, caching, retry logic, Dockerized deployment.
- Fully functional and testable.
- "Thank you — ready for questions."
```

---

## ⏱️ Timing Guide (Target: 4:30 – 5:15)

| Slide | Time | Notes |
|---|---|---|
| 1. Title | 10s | Just introduce yourself |
| 2. Users & Problem | 40s | Name user group, state 2 problems, 1 impact |
| 3–4. Conversation Flow | 90s | Walk through the diagram level by level |
| 5. Technical Plan | 30s | Read off: Python 3.10, aiogram 3.x, polling, folder structure |
| 6. Error Handling | 40s | 2 validation rules, invalid input, try/except + logging |
| 7–8. Gantt Timeline | 50s | Walk through each week briefly |
| 9. Demo Preview | 20s | Show screenshots, mention live demo |
| 10. Conclusion | 10s | Thank you, open Q&A |
| **Total** | **~4:50** | ✅ Within 4:30–5:15 range |

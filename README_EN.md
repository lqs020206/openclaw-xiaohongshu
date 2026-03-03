<div align="center">
  <h1>🚀 Xiaohongshu AI Auto-Publishing Matrix</h1>
  <p><b>An Autonomous OpenClaw-based AI Agent for 24/7 Tech News Scraping, Content Generation, and Auto-Drafting to Xiaohongshu.</b></p>
</div>

---

## 📖 Introduction
This repository contains a full-stack, enterprise-grade AI automation workflow designed to operate a Xiaohongshu (Little Red Book) Tech/AI News account on autopilot.

By leveraging **OpenClaw** (Agentic Framework), **Pollinations AI** (LLM Summarization & Generation), and a custom **xHS-MCP Go Plugin** (Headless Browser Automation), this system can silently scrape the web for the latest AI breakthroughs, ping you on Slack with 2-sentence bullet points, and instantly generate a 3-image Xiaohongshu post with rich emojis and SEO titles upon your approval.

### ✨ Core Features
- **🕒 Triple-Cron Auto-Trigger**: Runs silently 3 times a day (08:30, 14:00, 19:30).
- **🕷️ Surgical RSS/Arxiv Scraping**: Bypasses WAF protections to extract hot topics exclusively from premium sources (DaheiAI, Arxiv) and physically cuts out trailing GitHub junk links.
- **🧠 Localized LLM translation**: Forces 100% stable Chinese summarization over thousands of English words (even Arxiv papers) by mapping JSON POST boundaries and truncating abstracts, skipping URI limits.
- **💅 Slack "Bullet Journal" UI**: Strips out raw URLs and dumps crisp, 2-sentence localized summaries straight to your Slack channel.
- **🎨 Zhipu CogView-3 Multi-Perspective Imaging**: The `create_xhs_note.py` brain writes the copy and orders 3 distinct AI images per post (Cinematic Wide, Macro Interaction, and Data Impact).
- **🤖 Ghosted MCP Deployment**: Uses a headless Chromium matrix via `xiaohongshu-mcp` with pre-injected cookies to simulate human entry and securely save everything to the XHS "Drafts" folder, evading bot bans.

---

## 📂 Core Files to Open-Source (Upload these!)
If you are uploading this project to GitHub, you only need to upload the following core structural files (Make sure to remove your personal API keys!):

1. **`/scripts/ai_hotspot_search.py`** 
   *The Web Scraper & Slack Engine.* This hits Dahei/Arxiv, runs the fast Pollinations AI Chinese summary translations (JSON POST), formats the "Morning/Afternoon/Evening" greetings, and fires the Slack Webhook.
2. **`/scripts/create_xhs_note.py`** 
   *The Content Creator.* This is executed by OpenClaw. It takes a topic ID, runs a heavier LLM pass to write the Xiaohongshu title (strict <20 chars limit) and body (with emojis), calls CogView-3 for 3 images, and issues the final `SaveDraft` MCP command.
3. **`/scripts/xiaohongshu_daily.py`** 
   *The Timekeeper Daemon.* A lightweight eternal Python loop using the `schedule` library to trigger the search script at specific times of the day.
4. **`xiaohongshu-mcp/` (The entire Go directory)**
   *The Headless Publisher.* The Go plugin utilizing `go-rod` that accepts the MCP commands and interacts with the actual Xiaohongshu web interface using stolen/injected session cookies.
5. **`.agents/workflows/xiaohongshu_autopost.md`**
   *The Agent Brain.* This Markdown file teaches the OpenClaw LLM exactly how to respond to Slack triggers (e.g., "制作小红书 1") and which python files to physically execute.

---

## ⚙️ Installation & Architecture Path

### 1. Prerequisites
- Python 3.10+
- Go 1.21+ (For compiling the MCP plugin)
- Chromium / Google Chrome installed locally
- An active Slack Workspace & Webhook URL
- Zhipu AI API Key (For CogView-3 image generation)

### 2. Configure the MCP Headless Browser (xiaohongshu-mcp)
The system needs to act on your behalf without triggering a QR code scan every time.
1. Log into your Xiaohongshu Creator Center manually in a normal browser.
2. Hit `F12` and copy your `web_session` cookie. 
3. Place your cookies into `xiaohongshu-mcp/cookies.json` as mapped in the script.
4. Build the go plugin: `go build -o build/xiaohongshu-plugin main.go`
5. Map this plugin into OpenClaw's MCP registry file.

### 3. OpenClaw & ModelScope Integration
You need an overarching AI orchestrator listening to Slack.
1. Install **OpenClaw**.
2. Run OpenClaw using the **ModelScope** or local Ollama API (e.g. `http://127.0.0.1:11434/v1` with your chosen model).
3. Connect OpenClaw to your Slack App (Bot Token + App-Level Token) so it can receive messages.

### 4. Setting up the Python Workflow
1. Install dependencies: `pip install requests schedule`
2. Configure `ai_hotspot_config.json` with your Slack Webhook URL and Zhipu API Key.
3. Run the daemon on your server:
   ```bash
   nohup python3 /path/to/scripts/xiaohongshu_daily.py &
   ```

---

## 🕹️ How It Works in Practice

1. **08:30 AM**: The `xiaohongshu_daily.py` daemon wakes up and executes `ai_hotspot_search.py`.
2. **Scraping**: The script hits DaheiAI and Arxiv, extracts 7 highly technical articles/papers.
3. **LLM Condensation**: The script sends huge English/Chinese abstracts to Pollinations AI via robust JSON POST payloads with a harsh prompt: *"Return exactly 2 Chinese sentences."*
4. **Slack Ping**: You receive a Slack message with 7 cleanly formatted, jargon-free bullet points and the prompt: *"Which one should we draft?"*
5. **Human Approval**: You reply to the OpenClaw bot: `制作小红书 3, 7`.
6. **OpenClaw Action**: OpenClaw reads its `xiaohongshu_autopost.md` memory skill, realizes it must execute `create_xhs_note.py`, and passes the topics `[3, 7]`.
7. **Drafting**: The creation script writes the copy, downloads 3 gorgeous AI images from Zhipu, and beams the payload to the `xiaohongshu-mcp` Go plugin.
8. **Publishing**: The headless browser signs into Xiaohongshu, meticulously attaches the title, body, and images, and safely clicks **"Save to Drafts"**. 

*You then open your phone, review the draft, and hit publish!*

---
*Disclaimer: This project integrates headless browser automation. Ensure your publishing cadence aligns with platform rate limits to protect your account health.*

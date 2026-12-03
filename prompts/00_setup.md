# Step 0 — Setup 

Goal: Claude Code is running inside the project folder, and a free practice run works on your laptop.

---

## 0.1 Open a terminal
- **Mac:** press `Cmd + Space`, type **Terminal**, press Enter.
- **Windows:** press the Windows key, type **PowerShell**, press Enter.

## 0.2 Install Node.js (needed for Claude Code)
1. Go to https://nodejs.org and download the **LTS** version. Install it with the default options.
2. Close the terminal and open a new one.
3. Type `node --version` and press Enter. You should see a version number such as `v22.x`.
   If you see "command not found", restart your laptop and try again.

## 0.3 Install Claude Code
Type this and press Enter:
```
npm install -g @anthropic-ai/claude-code
```
- Mac: if you see "permission denied", run the same line with `sudo ` in front and enter your laptop password.
- Check it worked: `claude --version` prints a version number.
- Official guide if anything differs: https://docs.claude.com/en/docs/claude-code

## 0.4 Get the project folder
- **If the team uses GitHub:** `git clone <our repo link>` (the repo owner shares the link).
- **If the team uses a shared drive:** download `stop-the-bounce.zip` and unzip it (double-click it).
  Moving it to Documents is easiest.

Then move into the folder:
- Mac: `cd ~/Documents/stop-the-bounce`
- Windows: `cd $HOME\Documents\stop-the-bounce`

Tip: type `cd ` (with a space), then drag the folder into the terminal window. It fills in the path for you.

## 0.5 Save the API key once, so it's there every time
The agent calls Claude through an API key (from console.anthropic.com, separate from a Claude
subscription). Use the team's shared key.

- **Mac** (run once, then close and reopen the terminal):
  ```
  echo 'export ANTHROPIC_API_KEY="sk-ant-PASTE-KEY-HERE"' >> ~/.zshrc
  ```
- **Windows** (run once, then close and reopen PowerShell):
  ```
  setx ANTHROPIC_API_KEY "sk-ant-PASTE-KEY-HERE"
  ```
- Check: Mac `echo $ANTHROPIC_API_KEY`, Windows `echo $env:ANTHROPIC_API_KEY`. The key should print.
- Keep the key out of files, slides and chat messages.

## 0.6 Start Claude Code
Make sure you're in the project folder (step 0.4), then type `claude` and press Enter.
The first time, it asks you to sign in in your browser. It reads `CLAUDE.md` (the project rules) automatically.

## 0.7 Paste this into Claude Code
```
Read CLAUDE.md and every file in src/. Then:
1. Install the packages in requirements.txt.
2. Check that ANTHROPIC_API_KEY is set (do not print it).
3. Create fake raw data in a temporary copy of this project and run the whole pipeline with --mock
   (prepare_data, run_systems --split dev --sample 100 --mock, evaluate --split dev) to prove it
   works on my machine. Delete the temporary copy afterwards.
4. In 5 plain-English bullets, explain what each script does and the order we run them.
```
Claude Code asks permission before running commands. Read each request and choose **Yes**.

## What a normal result looks like
- A table with rows *Rules only (today)*, *Keyword rules*, *Plain AI model*, *AI agent (ours)*.
- The numbers come from fake data, so they look too good (often 100%). That's expected; this run only checks that everything connects.
- If it stops with an error, paste: *"Explain this error simply and fix the setup on my laptop."*

## Done
Post "setup done" in the team chat. Nothing to hand off yet.

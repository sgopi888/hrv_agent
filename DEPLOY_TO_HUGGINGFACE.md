# 🚀 Deploying HRV Agent to Hugging Face Spaces (Free)

This guide explains how to deploy your HRV MCP Agent to the cloud for free using Hugging Face Spaces.

## 1. Create a Space

1.  Go to [huggingface.co/spaces](https://huggingface.co/spaces) and click **"Create new Space"**.
2.  **Space Name:** `hrv-agent` (or similar).
3.  **License:** MIT (or your choice).
4.  **SDK:** Select **Docker**.
5.  **Space Hardware:** **Free** (2 vCPU, 16GB RAM) is sufficient.
6.  Click **"Create Space"**.

## 2. Upload Files

You can upload files directly via the browser or use Git.

### Option A: Browser Upload (Easiest)
1.  In your new Space, go to the **"Files"** tab.
2.  Click **"Add file"** -> **"Upload files"**.
3.  Drag and drop **ALL** files from your local `HRV_Analyser_Agent` folder.
    *   *Important:* Make sure to include:
        *   `Dockerfile`
        *   `mcp_server.py`
        *   `requirements.txt`
        *   `requirements-mcp.txt`
        *   `hrv_agent/` (folder)
        *   `run_analysis.py` (optional, but good to have)
4.  Click **"Commit changes to main"**.

### Option B: Git Push (Better for updates)
1.  Clone your Space locally (command shown on the Space page).
2.  Copy your project files into that folder.
3.  `git add .`
4.  `git commit -m "Initial deploy"`
5.  `git push`

## 3. Verify Deployment

1.  Go to the **"App"** tab in your Space.
2.  It will show "Building..." for a few minutes.
3.  Once it says "Running", your Agent is live!
4.  Your **MCP Server URL** is the direct URL of the Space.
    *   Format: `https://USERNAME-SPACE_NAME.hf.space`
    *   Example: `https://sgopi888-hrv-agent.hf.space`
    *   *Note:* You can find this URL in the "Embed this space" menu or by right-clicking the App window frame.

## 4. Connect to Claude / AI Client

To use this with an MCP client (like Claude Desktop), you configure it to point to your SSE endpoint.

**Claude Desktop Config (`claude_desktop_config.json`):**

```json
{
  "mcpServers": {
    "hrv-agent": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-sse-client",
        "https://YOUR_SPACE_URL.hf.space/sse"
      ]
    }
  }
}
```

*Note: The `/sse` endpoint is standard for MCP over HTTP.*

## Troubleshooting

-   **Build Fails?** Check the "Logs" tab in the Space.
-   **Dependencies?** Ensure `requirements.txt` has no conflicting versions.
-   **Permissions?** The Dockerfile sets `chmod 777` on the results folder to ensure the app can write files.

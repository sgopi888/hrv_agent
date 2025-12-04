import os
import sys
import uuid
import shutil
import requests
import tempfile
from pathlib import Path
from mcp.server import Server
from mcp.types import TextContent

# Ensure HRVAgent can be imported
sys.path.insert(0, str(Path(__file__).parent))
from hrv_agent.agent import HRVAgent

server = Server("HRVAgent-MCP")

@server.list_tools()
async def list_tools():
    return [
        {
            "name": "analyze_hrv",
            "description": "Analyze HRV from Apple or Fitbit export ZIP",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "file_url": {"type": "string"},
                    "device": {
                        "type": "string",
                        "default": "apple_watch"
                    }
                },
                "required": ["file_url"]
            }
        }
    ]

def download_zip(url: str) -> str:
    fd, temp_path = tempfile.mkstemp(suffix=".zip")
    os.close(fd)

    if url.startswith("file://") or os.path.exists(url):
        shutil.copy(url.replace("file://", ""), temp_path)
        return temp_path

    r = requests.get(url, stream=True)
    r.raise_for_status()
    with open(temp_path, "wb") as f:
        for chunk in r.iter_content(8192):
            f.write(chunk)
    return temp_path

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name != "analyze_hrv":
        raise ValueError("Unknown tool")

    file_url = arguments["file_url"]
    device = arguments.get("device", "apple_watch")

    # Download file
    zip_path = download_zip(file_url)

    job_id = str(uuid.uuid4())
    output_dir = f"/tmp/{job_id}"
    os.makedirs(output_dir, exist_ok=True)

    try:
        agent = HRVAgent(zip_path, output_dir, config={"device": {"type": device}})
        results = agent.run()

        stats = results["statistics"]["average_metrics"]

        text = (
            f"HRV Analysis Complete (Job {job_id})\n"
            f"RMSSD: {stats['rmssd']:.2f}\n"
            f"SDNN: {stats['sdnn']:.2f}\n"
            f"Mean HR: {stats['mean_hr']:.1f}\n"
            f"Stress (LF/HF): {stats['lf_hf_ratio']:.2f}\n"
            f"Reports available at hrv://reports/{job_id}"
        )

        return [TextContent(type="text", text=text)]

    except Exception as e:
        return [
            TextContent(
                type="text",
                text=f"Error during HRV processing: {str(e)}"
            )
        ]

    finally:
        if os.path.exists(zip_path):
            os.unlink(zip_path)

if __name__ == "__main__":
    server.run()

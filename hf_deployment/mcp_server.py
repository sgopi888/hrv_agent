"""
MCP Server for HRV Agent
Exposes HRV analysis capabilities as an MCP Tool.
"""

import os
import sys
import uuid
import json
import shutil
import requests
import tempfile
import asyncio
from pathlib import Path
from typing import List, Dict, Optional, Any
from contextlib import asynccontextmanager

# Import MCP SDK
from mcp.server.fastapi import FastAPIServer
from mcp.types import TextContent, EmbeddedResource, ImageContent

# Import existing HRV Agent
# Add current directory to path to ensure imports work
sys.path.insert(0, str(Path(__file__).parent))
from hrv_agent.agent import HRVAgent

# Initialize MCP Server
mcp = FastAPIServer("HRV Analysis Agent")

# Constants
RESULTS_DIR = Path("mcp_results")
RESULTS_DIR.mkdir(exist_ok=True)

def download_file(url: str) -> Path:
    """Download file from URL to temporary location"""
    # Create temp file
    fd, path = tempfile.mkstemp(suffix=".zip")
    os.close(fd)
    
    try:
        # If it's a local file path (for testing), just copy it
        if url.startswith("file://") or os.path.exists(url):
            local_path = url.replace("file://", "")
            shutil.copy2(local_path, path)
            return Path(path)
            
        # Download from URL
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        return Path(path)
    except Exception as e:
        if os.path.exists(path):
            os.unlink(path)
        raise RuntimeError(f"Failed to download file: {str(e)}")

@mcp.tool()
async def analyze_hrv(
    file_url: str,
    device_type: str = "apple_watch",
    date_range: dict | None = None,
    output_formats: list[str] = ["summary_text", "json_metrics"],
    include_raw: bool = False,
    job_id: str | None = None
) -> list[TextContent | EmbeddedResource | ImageContent]:
    """
    Analyze HRV from a ZIP export file.

    Inputs:
        file_url: Direct download link to Apple/Fitbit export.
        device_type: 'apple_watch' | 'fitbit'
        date_range: Optional {'start': 'YYYY-MM-DD', 'end': 'YYYY-MM-DD'}
        output_formats: List of desired output formats
        include_raw: Whether to include RR intervals as resources
        job_id: Optional identifier for resource paths

    Returns:
        List of TextContent + Resource references
    """
    # Generate job ID if not provided
    if not job_id:
        job_id = str(uuid.uuid4())
    
    # Setup output directory
    output_dir = RESULTS_DIR / job_id
    output_dir.mkdir(parents=True, exist_ok=True)
    
    temp_zip = None
    try:
        # 1. Download File
        temp_zip = download_file(file_url)
        
        # 2. Configure Agent
        config = {
            'device': {'type': device_type},
            'output_options': {
                'hrv_metrics_csv': True,
                'hourly_patterns_csv': True,
                'weekly_analysis': True,
                'chakra_analysis': True,
                'pdf_report': True
            }
        }
        
        if date_range:
            config['date_range'] = {
                'start_date': date_range.get('start'),
                'end_date': date_range.get('end')
            }
            
        # 3. Run Analysis
        agent = HRVAgent(str(temp_zip), str(output_dir), config)
        results = agent.run()
        
        # 4. Prepare Response
        response_content = []
        stats = results['statistics']
        
        # -- Summary Text --
        if "summary_text" in output_formats or "full_bundle" in output_formats:
            summary = (
                f"## HRV Analysis Complete (Job: {job_id})\n\n"
                f"**Device:** {device_type}\n"
                f"**Records:** {stats['total_records']} | **Windows:** {stats['total_windows']}\n"
                f"**Date Range:** {stats['date_range']['start']} to {stats['date_range']['end']}\n\n"
                f"### Key Metrics (Average)\n"
                f"- **RMSSD:** {stats['average_metrics']['rmssd']:.2f} ms\n"
                f"- **SDNN:** {stats['average_metrics']['sdnn']:.2f} ms\n"
                f"- **Mean HR:** {stats['average_metrics']['mean_hr']:.1f} bpm\n"
                f"- **Stress Index (LF/HF):** {stats['average_metrics']['lf_hf_ratio']:.2f}\n"
            )
            
            # Add Chakra Summary if available
            if agent.chakra_analysis:
                balance = agent.chakra_analysis['analysis']['overall_balance_score']
                summary += f"\n**Chakra Balance:** {balance:.1f}/100\n"
                
            response_content.append(TextContent(type="text", text=summary))

        # -- JSON Metrics --
        if "json_metrics" in output_formats or "full_bundle" in output_formats:
            metrics_path = output_dir / "hrv_metrics.csv"
            if metrics_path.exists():
                # For MCP, we might want to embed small JSONs or provide resource links
                # Here we'll provide a resource link pattern as requested
                response_content.append(TextContent(
                    type="text", 
                    text=f"Metrics Resource: hrv://reports/{job_id}/metrics.csv"
                ))

        # -- PDF Report --
        if "pdf_report" in output_formats or "full_bundle" in output_formats:
             response_content.append(TextContent(
                type="text",
                text=f"PDF Report Resource: hrv://reports/{job_id}/report.pdf"
            ))

        return response_content

    except Exception as e:
        return [TextContent(type="text", text=f"Error during analysis: {str(e)}")]
        
    finally:
        # Cleanup temp zip
        if temp_zip and temp_zip.exists():
            temp_zip.unlink()

# Resource Endpoint (Optional - for reading the generated files)
@mcp.resource("hrv://reports/{job_id}/{filename}")
async def get_report(job_id: str, filename: str) -> str | bytes:
    """Read a generated report file"""
    file_path = RESULTS_DIR / job_id / filename
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {filename}")
    
    if filename.endswith(".json") or filename.endswith(".csv"):
        return file_path.read_text()
    else:
        # Binary files (PDF) might need different handling depending on MCP client support
        # For now, return string representation or handle as needed
        return f"[Binary file: {file_path.stat().st_size} bytes]"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(mcp.app, host="0.0.0.0", port=8000)

"""
FastAPI Service for HRV Analysis Agent
Provides REST API endpoints for HRV analysis
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
import uuid
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import json

from hrv_agent.agent import HRVAgent
from hrv_agent.core.parsers.parser_factory import ParserFactory

# Initialize FastAPI app
app = FastAPI(
    title="HRV Analysis Agent API",
    description="API for analyzing Apple Health heart rate data and generating HRV metrics",
    version="1.0.0"
)

# Storage for job status and results
jobs_db = {}
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)


class AnalysisConfig(BaseModel):
    """Configuration for HRV analysis"""
    date_range: Optional[Dict[str, Optional[str]]] = Field(
        default={'start_date': None, 'end_date': None},
        description="Start and end dates (YYYY-MM-DD format)"
    )
    output_options: Optional[Dict[str, bool]] = Field(
        default={
            'hrv_metrics_csv': True,
            'hourly_patterns_csv': True,
            'weekly_analysis': True,
            'chakra_analysis': True,
            'pdf_report': True
        },
        description="Which outputs to generate"
    )
    analysis_config: Optional[Dict] = Field(
        default={
            'window_size_minutes': 15,
            'remove_outliers': True,
            'ectopic_detection': 'malik'
        },
        description="Analysis parameters"
    )


class JobStatus(BaseModel):
    """Job status response"""
    job_id: str
    status: str  # 'pending', 'processing', 'completed', 'failed'
    created_at: str
    updated_at: str
    progress: Optional[str] = None
    error: Optional[str] = None
    results: Optional[Dict] = None


def run_analysis_task(job_id: str, zip_path: str, config: Dict):
    """
    Background task to run HRV analysis
    
    Args:
        job_id: Unique job identifier
        zip_path: Path to uploaded zip file
        config: Analysis configuration
    """
    try:
        # Update status
        jobs_db[job_id]['status'] = 'processing'
        jobs_db[job_id]['progress'] = 'Initializing analysis...'
        jobs_db[job_id]['updated_at'] = datetime.now().isoformat()
        
        # Create output directory for this job
        output_dir = RESULTS_DIR / job_id
        output_dir.mkdir(exist_ok=True, parents=True)
        
        # Run analysis
        agent = HRVAgent(zip_path, str(output_dir), config)
        results = agent.run()
        
        # Update job status
        jobs_db[job_id]['status'] = 'completed'
        jobs_db[job_id]['progress'] = 'Analysis complete'
        jobs_db[job_id]['results'] = results
        jobs_db[job_id]['updated_at'] = datetime.now().isoformat()
        
        # Clean up uploaded zip
        Path(zip_path).unlink(missing_ok=True)
        
    except Exception as e:
        jobs_db[job_id]['status'] = 'failed'
        jobs_db[job_id]['error'] = str(e)
        jobs_db[job_id]['updated_at'] = datetime.now().isoformat()
        
        # Clean up
        Path(zip_path).unlink(missing_ok=True)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "HRV Analysis Agent API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/v1/analyze", response_model=Dict)
async def submit_analysis(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    device_type: str = "apple_watch",
    config: Optional[str] = None
):
    """
    Submit an HRV analysis job
    
    Args:
        file: Device export.zip file (Apple Health or Fitbit)
        device_type: Device type ('apple_watch' or 'fitbit'), default: 'apple_watch'
        config: Optional JSON string with analysis configuration
        
    Returns:
        Dictionary with job_id and status
    """ 
    # Validate device type
    if not ParserFactory.is_supported(device_type):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported device type: '{device_type}'. Supported: {ParserFactory.get_supported_devices()}"
        )
    # Validate file
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="File must be a .zip file")
    
    # Parse config
    analysis_config = {}
    if config:
        try:
            analysis_config = json.loads(config)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON config")
    
    # Add device type to config
    if 'device' not in analysis_config:
        analysis_config['device'] = {}
    analysis_config['device']['type'] = device_type
    
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Save uploaded file
    temp_dir = Path("temp")
    temp_dir.mkdir(exist_ok=True)
    zip_path = temp_dir / f"{job_id}.zip"
    
    with open(zip_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create job entry
    jobs_db[job_id] = {
        'job_id': job_id,
        'status': 'pending',
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat(),
        'progress': None,
        'error': None,
        'results': None
    }
    
    # Start background task
    background_tasks.add_task(run_analysis_task, job_id, str(zip_path), analysis_config)
    
    return {
        "job_id": job_id,
        "status": "pending",
        "message": "Analysis job submitted successfully"
    }


@app.get("/api/v1/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get status of an analysis job
    
    Args:
        job_id: Job identifier
        
    Returns:
        Job status information
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return jobs_db[job_id]


@app.get("/api/v1/results/{job_id}")
async def get_results(job_id: str):
    """
    Get results of a completed analysis job
    
    Args:
        job_id: Job identifier
        
    Returns:
        Dictionary with results and file URLs
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_db[job_id]
    
    if job['status'] != 'completed':
        raise HTTPException(
            status_code=400,
            detail=f"Job not completed. Current status: {job['status']}"
        )
    
    return {
        "job_id": job_id,
        "status": "completed",
        "results": job['results'],
        "download_urls": {
            "hrv_metrics_csv": f"/api/v1/download/{job_id}/hrv_metrics.csv",
            "hourly_patterns_csv": f"/api/v1/download/{job_id}/hourly_patterns.csv",
            "weekly_analysis": f"/api/v1/download/{job_id}/weekly_analysis.json",
            "chakra_analysis": f"/api/v1/download/{job_id}/chakra_analysis.json",
            "pdf_report": f"/api/v1/download/{job_id}/hrv_report.pdf"
        }
    }


@app.get("/api/v1/download/{job_id}/{filename}")
async def download_file(job_id: str, filename: str):
    """
    Download a specific output file
    
    Args:
        job_id: Job identifier
        filename: Name of file to download
        
    Returns:
        File response
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    file_path = RESULTS_DIR / job_id / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/octet-stream'
    )


@app.delete("/api/v1/jobs/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a job and its results
    
    Args:
        job_id: Job identifier
        
    Returns:
        Confirmation message
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Delete result files
    result_dir = RESULTS_DIR / job_id
    if result_dir.exists():
        shutil.rmtree(result_dir)
    
    # Delete job from database
    del jobs_db[job_id]
    
    return {
        "message": f"Job {job_id} deleted successfully"
    }


@app.get("/api/v1/jobs")
async def list_jobs():
    """
    List all jobs
    
    Returns:
        List of job summaries
    """
    return {
        "jobs": [
            {
                "job_id": job_id,
                "status": job['status'],
                "created_at": job['created_at']
            }
            for job_id, job in jobs_db.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

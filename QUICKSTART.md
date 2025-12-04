# Quick Start Guide 🚀

## 5-Minute Setup

### 1. Install Everything
```bash
cd /Users/sreekanthgopi/Desktop/Apps/HRV_Analyser_Agent
./setup.sh
```

### 2. Activate Environment
```bash
source venv/bin/activate
```

### 3. Test with Your Data
```bash
# Copy your export.zip here, then:
python test_agent.py export.zip
```

### 4. Check Results
```bash
ls -lh test_outputs/
```

You should see:
- ✅ hrv_metrics.csv
- ✅ hourly_patterns.csv  
- ✅ weekly_analysis.json
- ✅ chakra_analysis.json
- ✅ hrv_report.pdf

## Common Commands

### Run Analysis
```bash
python run_analysis.py export.zip
```

### Start API Server
```bash
python -m uvicorn hrv_agent.api.main:app --reload --port 8000
```

### Test API
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Submit job (from another terminal)
curl -X POST -F "file=@export.zip" http://localhost:8000/api/v1/analyze
```

## Troubleshooting

**Import errors?**
```bash
source venv/bin/activate  # Make sure env is active
pip install -r requirements.txt
```

**No data found?**
- Check that export.zip is from Apple Health
- Verify dates (default is last 30 days)

**API won't start?**
```bash
pip install fastapi uvicorn python-multipart
```

## Files You Care About

- `hrv_agent/agent.py` - Main logic
- `hrv_agent/api/main.py` - API endpoints
- `run_analysis.py` - CLI tool
- `example_config.json` - Config template

## Need Help?

1. Check README.md for full documentation
2. Run test script for validation
3. Check IMPLEMENTATION_COMPLETE.md for details

---

**You're all set! 🎉**

Now try: `python test_agent.py export.zip`

# HRV Analysis Agent 🫀

A comprehensive Heart Rate Variability (HRV) analysis system that transforms Apple Health export data into actionable insights with chakra balancing recommendations.

## Features

- **Complete HRV Analysis**: 20+ metrics including RMSSD, SDNN, LF/HF ratio, and more
- **Weekly Pattern Analysis**: Identify best/worst HRV hours, workweek difficulty ranking
- **Chakra Balancing**: Map HRV frequency bands to energy centers with personalized recommendations
- **Beautiful Reports**: Auto-generated PDF reports with visualizations
- **RESTful API**: FastAPI service for integration with web applications
- **CLI Interface**: Command-line tool for local analysis

## Project Structure

```
HRV_Analyser_Agent/
├── hrv_agent/
│   ├── core/                    # Core analysis modules
│   │   ├── data_parser.py       # Apple Health XML parser
│   │   ├── hrv_processor.py     # IBI calculation & windowing
│   │   ├── hrv_features.py      # HRV feature extraction
│   │   ├── weekly_analyzer.py   # Weekly pattern analysis
│   │   └── chakra_analyzer.py   # Chakra balance analysis
│   ├── outputs/                 # Output generators
│   │   └── report_generator.py  # PDF report creation
│   ├── api/                     # API service
│   │   └── main.py             # FastAPI endpoints
│   └── agent.py                # Main agent orchestrator
├── run_analysis.py              # CLI interface
├── test_agent.py               # Test script
└── requirements.txt            # Dependencies
```

## Installation

### 1. Clone/Navigate to Directory

```bash
cd /Users/sreekanthgopi/Desktop/Apps/HRV_Analyser_Agent
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Option 1: CLI Interface

```bash
# Basic usage (analyzes last 30 days)
python run_analysis.py export.zip

# Custom date range
python run_analysis.py export.zip --start-date 2024-11-01 --end-date 2024-12-01

# Custom output directory
python run_analysis.py export.zip -o my_results

# Skip PDF generation
python run_analysis.py export.zip --skip-pdf

# Custom window size
python run_analysis.py export.zip --window-size 10
```

### Option 2: Python API

```python
from hrv_agent.agent import HRVAgent

# Configure analysis
config = {
    'date_range': {
        'start_date': '2024-11-01',
        'end_date': '2024-12-01'
    },
    'output_options': {
        'hrv_metrics_csv': True,
        'hourly_patterns_csv': True,
        'weekly_analysis': True,
        'chakra_analysis': True,
        'pdf_report': True
    }
}

# Run analysis
agent = HRVAgent('export.zip', 'outputs', config)
results = agent.run()

# Access results
print(results['statistics'])
print(results['output_files'])
```

### Option 3: REST API Server

```bash
# Start API server
python -m uvicorn hrv_agent.api.main:app --reload --host 0.0.0.0 --port 8000

# Or run directly
cd hrv_agent/api
python main.py
```

#### API Endpoints

- `POST /api/v1/analyze` - Submit analysis job
- `GET /api/v1/status/{job_id}` - Check job status  
- `GET /api/v1/results/{job_id}` - Get results
- `GET /api/v1/download/{job_id}/{filename}` - Download file
- `GET /api/v1/jobs` - List all jobs
- `DELETE /api/v1/jobs/{job_id}` - Delete job

#### Example API Usage

```python
import requests

# Submit analysis
with open('export.zip', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/analyze',
        files={'file': f}
    )
job_id = response.json()['job_id']

# Check status
status = requests.get(f'http://localhost:8000/api/v1/status/{job_id}')
print(status.json())

# Get results (when completed)
results = requests.get(f'http://localhost:8000/api/v1/results/{job_id}')
print(results.json())

# Download PDF report
pdf = requests.get(f'http://localhost:8000/api/v1/download/{job_id}/hrv_report.pdf')
with open('report.pdf', 'wb') as f:
    f.write(pdf.content)
```

## Testing

Run the test script with your Apple Health export:

```bash
python test_agent.py export.zip
```

This will:
1. Parse your data
2. Compute HRV metrics
3. Analyze weekly patterns
4. Perform chakra analysis
5. Generate all outputs
6. Validate results

## Outputs

The agent generates the following files:

1. **hrv_metrics.csv** - Time-series of all HRV features (RMSSD, SDNN, LF, HF, etc.)
2. **hourly_patterns.csv** - Average metrics by hour of day
3. **weekly_analysis.json** - Best/worst hours, workweek difficulty, stressful days
4. **chakra_analysis.json** - Chakra scores and balancing recommendations
5. **hrv_report.pdf** - Comprehensive visual report with all analyses

## Configuration Options

### Date Range
```python
'date_range': {
    'start_date': '2024-11-01',  # YYYY-MM-DD or None (auto: 30 days ago)
    'end_date': '2024-12-01'      # YYYY-MM-DD or None (auto: most recent)
}
```

### Output Options
```python
'output_options': {
    'hrv_metrics_csv': True,       # HRV time-series CSV
    'hourly_patterns_csv': True,   # Hourly averages CSV
    'weekly_analysis': True,       # Weekly patterns JSON
    'chakra_analysis': True,       # Chakra balance JSON
    'pdf_report': True             # Visual PDF report
}
```

### Analysis Config
```python
'analysis_config': {
    'window_size_minutes': 15,     # Aggregation window size
    'remove_outliers': True,       # Enable outlier removal
    'ectopic_detection': 'malik'   # Ectopic beat detection method
}
```

## HRV Metrics Explained

### Time-Domain Features
- **RMSSD**: Root mean square of successive differences (parasympathetic activity)
- **SDNN**: Standard deviation of NN intervals (overall HRV)
- **pNN50**: Percentage of successive intervals differing by >50ms
- **Mean HR**: Average heart rate

### Frequency-Domain Features
- **VLF**: Very low frequency power (0.003-0.04 Hz)
- **LF**: Low frequency power (0.04-0.15 Hz) - sympathetic activity
- **HF**: High frequency power (0.15-0.4 Hz) - parasympathetic activity
- **LF/HF Ratio**: Autonomic balance

### Non-Linear Features
- **SD1**: Short-term variability (Poincaré plot)
- **SD2**: Long-term variability (Poincaré plot)

## Chakra Mapping

The system maps HRV frequency bands to chakras:

- **Root** (VLF) - Grounding, survival
- **Sacral** (LF low) - Creativity, emotions
- **Solar Plexus** (LF high) - Personal power
- **Heart** (HF low) - Love, compassion
- **Throat** (HF mid) - Communication
- **Third Eye** (HF high) - Intuition
- **Crown** (Overall balance) - Spiritual connection

## Requirements

- Python 3.11+
- pandas >= 2.0.0
- numpy >= 1.24.0
- hrvanalysis >= 1.0.4
- fastapi >= 0.100.0
- matplotlib >= 3.7.0
- seaborn >= 0.12.0

## Troubleshooting

### Common Issues

**"TypeError: 'nolds.datasets' is not a package" (Python 3.11)**
- This is a known compatibility issue with the `nolds` library
- **Solution**: The requirements.txt includes `nolds==0.5.2` which fixes this
- If you still see this error, run:
  ```bash
  pip uninstall -y nolds hrv-analysis
  pip install -r requirements.txt
  ```

**"No heart rate data found"**
- Ensure your export.zip contains the apple_health_export/export.xml file
- Verify that heart rate data exists in your Apple Health app

**"Module not found"**
- Ensure you've activated the virtual environment
- Run `pip install -r requirements.txt`

**"No data in date range"**
- Check your start/end dates
- Verify you have data in the Apple Health app for that period

## License

MIT License

## Support

For issues or questions:
- Check the test script output for debugging
- Review the generated logs
- Ensure export.zip is from Apple Health (not modified)

## Roadmap

- [ ] Docker containerization
- [ ] Database integration for job persistence
- [ ] Real-time WebSocket updates
- [ ] Multi-user support with authentication
- [ ] Additional visualizations
- [ ] Export to other formats (Excel, JSON)
- [ ] Comparison reports (week-to-week)
- [ ] Mobile app integration

---

**Made with ❤️ for better heart health insights**

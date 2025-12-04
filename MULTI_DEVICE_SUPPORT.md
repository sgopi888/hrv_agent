# Multi-Device Support - Quick Reference

## ✅ Supported Devices

- **Apple Watch** (via Apple Health export)
- **Fitbit** (via Fitbit export)

## Usage Examples

### CLI Usage

```bash
# Apple Watch (default)
python run_analysis.py export.zip

# Explicitly specify Apple Watch
python run_analysis.py export.zip --device apple_watch

# Fitbit
python run_analysis.py fitbit_export.zip --device fitbit
```

### Python API Usage

```python
from hrv_agent.agent import HRVAgent

# Apple Watch
config = {'device': {'type': 'apple_watch'}}
agent = HRVAgent('export.zip', 'outputs', config)
results = agent.run()

# Fitbit
config = {'device': {'type': 'fitbit'}}
agent = HRVAgent('fitbit_export.zip', 'outputs', config)
results = agent.run()
```

### REST API Usage

```bash
# Apple Watch
curl -X POST -F "file=@export.zip" -F "device_type=apple_watch" \
  http://localhost:8000/api/v1/analyze

# Fitbit
curl -X POST -F "file=@fitbit.zip" -F "device_type=fitbit" \
  http://localhost:8000/api/v1/analyze
```

## Data Format Requirements

### Apple Watch
- **File**: `export.zip` from Apple Health app
- **Location**: Health app → Profile → Export All Health Data
- **Contains**: `apple_health_export/export.xml`

### Fitbit
- **File**:  `fitbit_export.zip` from Fitbit account
- **Location**: Fitbit.com → Settings → Data Export
- **Contains**: `Physical Activity/heart_rate-YYYY-MM-DD.json` files
- **Note**: Only heart rate records with confidence >= 2 are used

## Configuration

### Full Config Example

```json
{
  "device": {
    "type": "fitbit"
  },
  "date_range": {
    "start_date": "2024-11-01",
    "end_date": "2024-12-01"
  },
  "output_options": {
    "hrv_metrics_csv": true,
    "hourly_patterns_csv": true,
    "weekly_analysis": true,
    "chakra_analysis": true,
    "pdf_report": true
  },
  "analysis_config": {
    "window_size_minutes": 15,
    "remove_outliers": true,
    "ectopic_detection": "malik"
  }
}
```

## Output Format

**All devices produce identical output:**
- `hrv_metrics.csv` - HRV time-series
- `hourly_patterns.csv` - Hourly statistics
- `weekly_analysis.json` - Weekly patterns
- `chakra_analysis.json` - Chakra balance
- `hrv_report.pdf` - Visual report

## Adding New Devices

To add support for a new device:

1. Create parser in `hrv_agent/core/parsers/new_device_parser.py`
2. Inherit from `BaseDeviceParser`
3. Implement: `parse()`, `validate_input()`, `get_device_name()`
4. Add to `ParserFactory.SUPPORTED_DEVICES`
5. Update documentation

See `apple_health_parser.py` or `fitbit_parser.py` for examples.

## Backward Compatibility

- Default device is `'apple_watch'` if not specified
- Existing code/configs work without changes
- All HRV analysis logic is device-agnostic

---

**Key Point:** The agent only cares about getting timestamp + BPM data. 
The rest of the HRV analysis is identical for all devices!

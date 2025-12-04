"""
Fitbit Data Parser Module
Extracts heart rate data from Fitbit export data
"""

import pandas as pd
import json
from pathlib import Path
from typing import Optional
import zipfile
import tempfile
import shutil
import re

from hrv_agent.core.parsers.base_parser import BaseDeviceParser


class FitbitParser(BaseDeviceParser):
    """Parse Fitbit export data and extract heart rate records"""
    
    def __init__(self, data_path: str):
        """
        Initialize parser with path to Fitbit export zip
        
        Args:
            data_path: Path to Fitbit export.zip file
        """
        super().__init__(data_path)
        self.zip_path = self.data_path
        self.temp_dir = None
    
    def extract_zip(self) -> Path:
        """
        Extract zip file to temporary directory
        
        Returns:
            Path to extracted directory
        """
        self.temp_dir = tempfile.mkdtemp(prefix="fitbit_")
        
        with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
            zip_ref.extractall(self.temp_dir)
        
        return Path(self.temp_dir)
    
    def parse_heart_rate_json(self, file_path: Path) -> list:
        """
        Parse a single heart rate JSON file
        
        Args:
            file_path: Path to heart_rate-YYYY-MM-DD.json file
            
        Returns:
            List of heart rate records
        """
        records = []
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Fitbit format: list of {"value": {"bpm": ..., "confidence": ...}, "dateTime": ...}
            for entry in data:
                value = entry.get('value', {})
                
                # Filter by confidence level (>= 2 is good quality)
                confidence = value.get('confidence', 0)
                if confidence >= 2:
                    records.append({
                        'timestamp': entry.get('dateTime'),
                        'bpm': float(value.get('bpm')),
                        'source': 'Fitbit',
                        'device': 'Fitbit Device',
                        'confidence': confidence
                    })
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Warning: Could not parse {file_path}: {e}")
        
        return records
    
    def find_heart_rate_files(self, base_dir: Path) -> list:
        """
        Find all heart rate JSON files in the export
        
        Args:
            base_dir: Base directory of extracted zip
            
        Returns:
            List of heart rate file paths
        """
        # Pattern: heart_rate-YYYY-MM-DD.json
        pattern = re.compile(r'heart_rate-(\d{4}-\d{2}-\d{2})\.json')
        
        hr_files = []
        
        # Search in common Fitbit export locations
        search_paths = [
            base_dir / "Physical Activity",
            base_dir / "user",
            base_dir
        ]
        
        for search_path in search_paths:
            if search_path.exists():
                for file in search_path.rglob("*.json"):
                    if pattern.match(file.name):
                        hr_files.append(file)
        
        return hr_files
    
    def parse_heart_rate_data(self) -> pd.DataFrame:
        """
        Parse all heart rate data from extracted files
        
        Returns:
            DataFrame with columns: timestamp, bpm, source, device, confidence
        """
        if self.temp_dir is None:
            raise ValueError("No extracted directory. Call extract_zip() first.")
        
        base_dir = Path(self.temp_dir)
        hr_files = self.find_heart_rate_files(base_dir)
        
        if not hr_files:
            raise ValueError("No heart rate JSON files found in Fitbit export")
        
        print(f"Found {len(hr_files)} Fitbit heart rate files")
        
        all_records = []
        for file in hr_files:
            records = self.parse_heart_rate_json(file)
            all_records.extend(records)
        
        if not all_records:
            raise ValueError("No valid heart rate data found in Fitbit files")
        
        df = pd.DataFrame(all_records)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        return df
    
    def filter_date_range(
        self, 
        df: pd.DataFrame, 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Filter DataFrame by date range
        
        Args:
            df: Input DataFrame
            start_date: Start date (YYYY-MM-DD format), defaults to 30 days ago
            end_date: End date (YYYY-MM-DD format), defaults to most recent
            
        Returns:
            Filtered DataFrame
        """
        if end_date is None:
            end_ts = df['timestamp'].max()
        else:
            end_ts = pd.to_datetime(end_date)
            
        if start_date is None:
            # Default to 30 days before end
            start_ts = end_ts - pd.Timedelta(days=30)
        else:
            start_ts = pd.to_datetime(start_date)
        
        mask = (df['timestamp'] >= start_ts) & (df['timestamp'] <= end_ts)
        filtered_df = df[mask].copy()
        
        if filtered_df.empty:
            raise ValueError(f"No data found in date range {start_ts} to {end_ts}")
        
        return filtered_df
    
    def cleanup(self):
        """Remove temporary directory"""
        if self.temp_dir and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
    
    def parse(
        self, 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Complete parsing pipeline: extract zip, parse JSON files, filter dates
        
        Args:
            start_date: Optional start date (YYYY-MM-DD)
            end_date: Optional end date (YYYY-MM-DD)
            
        Returns:
            Filtered heart rate DataFrame with columns: timestamp, bpm, source, device
        """
        try:
            self.extract_zip()
            df = self.parse_heart_rate_data()
            df_filtered = self.filter_date_range(df, start_date, end_date)
            
            # Drop confidence column for standard output format
            if 'confidence' in df_filtered.columns:
                df_filtered = df_filtered.drop(columns=['confidence'])
            
            return df_filtered
        finally:
            self.cleanup()
    
    def validate_input(self) -> bool:
        """
        Validate that input is a zip file
        
        Returns:
            True if valid
            
        Raises:
            FileNotFoundError: If zip file doesn't exist
            ValueError: If not a zip file
        """
        if not self.data_path.exists():
            raise FileNotFoundError(f"File not found: {self.data_path}")
        
        if not self.data_path.suffix == '.zip':
            raise ValueError(f"Expected .zip file, got: {self.data_path.suffix}")
        
        return True
    
    def get_device_name(self) -> str:
        """
        Get device name
        
        Returns:
            "Fitbit"
        """
        return "Fitbit"

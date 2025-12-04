"""
Apple Health Data Parser Module
Extracts heart rate data from Apple Health export.xml files
"""

import pandas as pd
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
import zipfile
import tempfile
import shutil

from hrv_agent.core.parsers.base_parser import BaseDeviceParser


class AppleHealthParser(BaseDeviceParser):
    """Parse Apple Health export data and extract heart rate records"""
    
    def __init__(self, data_path: str):
        """
        Initialize parser with path to Apple Health export zip
        
        Args:
            data_path: Path to export.zip file
        """
        super().__init__(data_path)
        self.zip_path = self.data_path
        self.temp_dir = None
        self.export_xml_path = None
        
    def extract_zip(self) -> Path:
        """
        Extract zip file to temporary directory
        
        Returns:
            Path to extracted export.xml file
        """
        self.temp_dir = tempfile.mkdtemp(prefix="apple_health_")
        
        with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
            zip_ref.extractall(self.temp_dir)
        
        # Find export.xml
        export_xml = Path(self.temp_dir) / "apple_health_export" / "export.xml"
        if not export_xml.exists():
            # Try alternative paths
            export_xml = Path(self.temp_dir) / "export.xml"
            
        if not export_xml.exists():
            raise FileNotFoundError("export.xml not found in zip file")
            
        self.export_xml_path = export_xml
        return export_xml
    
    def parse_heart_rate_data(self, xml_path: Optional[Path] = None) -> pd.DataFrame:
        """
        Parse heart rate records from export.xml
        
        Args:
            xml_path: Optional path to export.xml (uses extracted path if not provided)
            
        Returns:
            DataFrame with columns: timestamp, bpm, source, device
        """
        if xml_path is None:
            xml_path = self.export_xml_path
            
        if xml_path is None:
            raise ValueError("No XML path provided. Call extract_zip() first.")
        
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        records = []
        
        for record in root.findall("./Record"):
            if record.attrib.get("type") == "HKQuantityTypeIdentifierHeartRate":
                records.append({
                    "timestamp": record.attrib.get("startDate"),
                    "bpm": float(record.attrib.get("value")),
                    "source": record.attrib.get("sourceName"),
                    "device": record.attrib.get("device") or "",
                })
        
        df = pd.DataFrame(records)
        
        if df.empty:
            raise ValueError("No heart rate data found in export file")
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp").reset_index(drop=True)
        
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
            end_ts = df["timestamp"].max()
        else:
            end_ts = pd.to_datetime(end_date)
            
        if start_date is None:
            # Default to 30 days before end
            start_ts = end_ts - pd.Timedelta(days=30)
        else:
            start_ts = pd.to_datetime(start_date)
        
        mask = (df["timestamp"] >= start_ts) & (df["timestamp"] <= end_ts)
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
        Complete parsing pipeline: extract zip, parse XML, filter dates
        
        Args:
            start_date: Optional start date (YYYY-MM-DD)
            end_date: Optional end date (YYYY-MM-DD)
            
        Returns:
            Filtered heart rate DataFrame
        """
        try:
            self.extract_zip()
            df = self.parse_heart_rate_data()
            df_filtered = self.filter_date_range(df, start_date, end_date)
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
            "Apple Watch"
        """
        return "Apple Watch"

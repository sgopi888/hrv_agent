"""
Abstract Base Parser
Defines interface for all device-specific parsers
"""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Optional
from pathlib import Path


class BaseDeviceParser(ABC):
    """
    Abstract base class for device-specific health data parsers
    
    All device parsers must implement this interface to ensure
    consistent output format for the HRV analysis pipeline.
    """
    
    def __init__(self, data_path: str):
        """
        Initialize parser with path to device data
        
        Args:
            data_path: Path to device export file (usually .zip)
        """
        self.data_path = Path(data_path)
    
    @abstractmethod
    def parse(
        self, 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Parse device data and return standardized heart rate DataFrame
        
        Args:
            start_date: Optional start date (YYYY-MM-DD format)
            end_date: Optional end date (YYYY-MM-DD format)
            
        Returns:
            DataFrame with columns:
                - timestamp (datetime): Timestamp of measurement
                - bpm (float): Beats per minute
                - source (str): Device source name
                - device (str): Device identifier/model
        """
        pass
    
    @abstractmethod
    def validate_input(self) -> bool:
        """
        Validate that input data is in the expected format
        
        Returns:
            True if input is valid
            
        Raises:
            FileNotFoundError: If data file doesn't exist
            ValueError: If data format is invalid
        """
        pass
    
    @abstractmethod
    def get_device_name(self) -> str:
        """
        Get the human-readable device name
        
        Returns:
            Device name (e.g., "Apple Watch", "Fitbit")
        """
        pass

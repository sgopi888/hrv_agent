"""
Parser Factory Module
Creates device-specific parsers based on device type
"""

from typing import List
from hrv_agent.core.parsers.base_parser import BaseDeviceParser
from hrv_agent.core.parsers.apple_health_parser import AppleHealthParser
from hrv_agent.core.parsers.fitbit_parser import FitbitParser


class ParserFactory:
    """Factory for creating device-specific parsers"""
    
    # Supported device types
    SUPPORTED_DEVICES = ['apple_watch', 'fitbit']
    
    @staticmethod
    def create_parser(device_type: str, data_path: str) -> BaseDeviceParser:
        """
        Create appropriate parser based on device type
        
        Args:
            device_type: Type of device ('apple_watch' or 'fitbit')
            data_path: Path to device export file
            
        Returns:
            Device-specific parser instance
            
        Raises:
            ValueError: If device type is not supported
        """
        device_type = device_type.lower().strip()
        
        if device_type == 'apple_watch':
            return AppleHealthParser(data_path)
        elif device_type == 'fitbit':
            return FitbitParser(data_path)
        else:
            raise ValueError(
                f"Unsupported device type: '{device_type}'. "
                f"Supported devices: {', '.join(ParserFactory.SUPPORTED_DEVICES)}"
            )
    
    @staticmethod
    def get_supported_devices() -> List[str]:
        """
        Get list of supported device types
        
        Returns:
            List of supported device type strings
        """
        return ParserFactory.SUPPORTED_DEVICES.copy()
    
    @staticmethod
    def is_supported(device_type: str) -> bool:
        """
        Check if a device type is supported
        
        Args:
            device_type: Device type to check
            
        Returns:
            True if supported, False otherwise
        """
        return device_type.lower().strip() in ParserFactory.SUPPORTED_DEVICES

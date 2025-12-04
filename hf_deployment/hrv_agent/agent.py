"""
Main HRV Agent Class
Orchestrates the entire HRV analysis pipeline
"""

import pandas as pd
import json
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

from hrv_agent.core.parsers.parser_factory import ParserFactory
from hrv_agent.core.hrv_processor import HRVProcessor
from hrv_agent.core.hrv_features import HRVFeatureExtractor
from hrv_agent.core.weekly_analyzer import WeeklyAnalyzer
from hrv_agent.core.chakra_analyzer import ChakraAnalyzer
from hrv_agent.outputs.report_generator import ReportGenerator


class HRVAgent:
    """
    Main HRV Analysis Agent
    Coordinates all analysis components and generates outputs
    """
    
    def __init__(
        self,
        zip_path: str,
        output_dir: str = "outputs",
        config: Optional[Dict] = None
    ):
        """
        Initialize HRV Agent
        
        Args:
            zip_path: Path to device export.zip file
            output_dir: Directory for output files
            config: Optional configuration dictionary with device type
        """
        self.zip_path = zip_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        # Default configuration
        self.config = {
            'date_range': {
                'start_date': None,
                'end_date': None
            },
            'output_options': {
                'hrv_metrics_csv': True,
                'hourly_patterns_csv': True,
                'weekly_analysis': True,
                'chakra_analysis': True,
                'pdf_report': True
            },
            'analysis_config': {
                'window_size_minutes': 15,
                'remove_outliers': True,
                'ectopic_detection': 'malik'
            }
        }
        
        # Update with provided config
        if config:
            self._update_config(config)
        
        # Get device type from config (default to 'apple_watch' for backward compatibility)
        device_type = self.config.get('device', {}).get('type', 'apple_watch')
        
        # Initialize parser using factory
        self.parser = ParserFactory.create_parser(device_type, zip_path)
        self.device_type = device_type
        self.processor = HRVProcessor(
            window_size_minutes=self.config['analysis_config']['window_size_minutes']
        )
        self.feature_extractor = HRVFeatureExtractor(
            remove_outliers_flag=self.config['analysis_config']['remove_outliers'],
            ectopic_detection=self.config['analysis_config']['ectopic_detection']
        )
        self.weekly_analyzer = WeeklyAnalyzer()
        self.chakra_analyzer = ChakraAnalyzer()
        self.report_generator = ReportGenerator()
        
        # Store results
        self.df_raw = None
        self.df_filtered = None
        self.df_windows = None
        self.df_hrv = None
        self.weekly_summary = None
        self.chakra_analysis = None
        self.output_files = {}
    
    def _update_config(self, new_config: Dict):
        """Recursively update configuration"""
        for key, value in new_config.items():
            if isinstance(value, dict) and key in self.config:
                self.config[key].update(value)
            else:
                self.config[key] = value
    
    def validate_input(self) -> bool:
        """
        Validate input zip file
        
        Returns:
            True if valid, raises exception otherwise
        """
        zip_file = Path(self.zip_path)
        if not zip_file.exists():
            raise FileNotFoundError(f"Zip file not found: {self.zip_path}")
        
        if not zip_file.suffix == '.zip':
            raise ValueError("Input file must be a .zip file")
        
        return True
    
    def parse_device_data(self) -> pd.DataFrame:
        """
        Parse device export data and filter by date range
        
        Returns:
            Filtered heart rate DataFrame
        """
        device_name = self.parser.get_device_name()
        print(f"Parsing {device_name} data...")
        
        start_date = self.config['date_range']['start_date']
        end_date = self.config['date_range']['end_date']
        
        self.df_filtered = self.parser.parse(start_date, end_date)
        
        print(f"✓ Parsed {len(self.df_filtered)} heart rate records")
        print(f"  Date range: {self.df_filtered['timestamp'].min()} to {self.df_filtered['timestamp'].max()}")
        
        return self.df_filtered
    
    def compute_hrv_metrics(self) -> pd.DataFrame:
        """
        Compute HRV metrics from heart rate data
        
        Returns:
            DataFrame with HRV features
        """
        print("Computing HRV metrics...")
        
        # Process data into windows
        self.df_windows = self.processor.process(self.df_filtered)
        print(f"  Created {len(self.df_windows)} time windows")
        
        # Extract HRV features
        self.df_hrv = self.feature_extractor.process_windows(self.df_windows)
        print(f"✓ Computed HRV features for {len(self.df_hrv)} windows")
        
        return self.df_hrv
    
    def analyze_weekly_patterns(self) -> Dict:
        """
        Analyze weekly and hourly patterns
        
        Returns:
            Dictionary with weekly analysis results
        """
        print("Analyzing weekly patterns...")
        
        self.weekly_summary = self.weekly_analyzer.create_weekly_summary(self.df_hrv)
        
        print("✓ Weekly analysis complete")
        print(f"  Best HRV hours: {[h['hour'] for h in self.weekly_summary['best_hrv_hours']]}")
        
        return self.weekly_summary
    
    def analyze_chakras(self) -> Dict:
        """
        Perform chakra analysis
        
        Returns:
            Dictionary with chakra analysis and balancing plan
        """
        print("Analyzing chakras...")
        
        self.chakra_analysis = self.chakra_analyzer.analyze(self.df_hrv)
        
        overall_balance = self.chakra_analysis['analysis']['overall_balance_score']
        print(f"✓ Chakra analysis complete")
        print(f"  Overall balance score: {overall_balance:.1f}/100")
        
        return self.chakra_analysis
    
    def generate_reports(self) -> Dict[str, str]:
        """
        Generate all requested output files
        
        Returns:
            Dictionary mapping output type to file path
        """
        print("Generating outputs...")
        
        outputs = self.config['output_options']
        
        # HRV Metrics CSV
        if outputs['hrv_metrics_csv']:
            csv_path = self.output_dir / "hrv_metrics.csv"
            self.df_hrv.to_csv(csv_path, index=False)
            self.output_files['hrv_metrics_csv'] = str(csv_path)
            print(f"  ✓ HRV metrics CSV: {csv_path}")
        
        # Hourly Patterns CSV
        if outputs['hourly_patterns_csv']:
            hourly_df = pd.DataFrame(self.weekly_summary['hourly_patterns'])
            csv_path = self.output_dir / "hourly_patterns.csv"
            hourly_df.to_csv(csv_path, index=False)
            self.output_files['hourly_patterns_csv'] = str(csv_path)
            print(f"  ✓ Hourly patterns CSV: {csv_path}")
        
        # Weekly Analysis JSON
        if outputs['weekly_analysis']:
            json_path = self.output_dir / "weekly_analysis.json"
            with open(json_path, 'w') as f:
                json.dump(self.weekly_summary, f, indent=2, default=str)
            self.output_files['weekly_analysis'] = str(json_path)
            print(f"  ✓ Weekly analysis JSON: {json_path}")
        
        # Chakra Analysis JSON
        if outputs['chakra_analysis']:
            json_path = self.output_dir / "chakra_analysis.json"
            with open(json_path, 'w') as f:
                json.dump(self.chakra_analysis, f, indent=2, default=str)
            self.output_files['chakra_analysis'] = str(json_path)
            print(f"  ✓ Chakra analysis JSON: {json_path}")
        
        # PDF Report
        if outputs['pdf_report']:
            pdf_path = self.output_dir / "hrv_report.pdf"
            
            # Create date range string
            start = self.df_hrv['timestamp'].min()
            end = self.df_hrv['timestamp'].max()
            date_range = f"{start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}"
            
            self.report_generator.create_report(
                self.df_hrv,
                self.weekly_summary,
                self.chakra_analysis,
                str(pdf_path),
                date_range
            )
            self.output_files['pdf_report'] = str(pdf_path)
            print(f"  ✓ PDF report: {pdf_path}")
        
        return self.output_files
    
    def package_outputs(self) -> Dict:
        """
        Package all outputs into a result dictionary
        
        Returns:
            Dictionary containing file paths and summary data
        """
        return {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'config': self.config,
            'statistics': {
                'total_records': len(self.df_filtered),
                'total_windows': len(self.df_hrv),
                'date_range': {
                    'start': str(self.df_filtered['timestamp'].min()),
                    'end': str(self.df_filtered['timestamp'].max())
                },
                'average_metrics': {
                    'rmssd': float(self.df_hrv['rmssd'].mean()),
                    'sdnn': float(self.df_hrv['sdnn'].mean()),
                    'mean_hr': float(self.df_hrv['mean_hr'].mean()),
                    'lf_hf_ratio': float(self.df_hrv['lf_hf_ratio'].mean())
                }
            },
            'output_files': self.output_files
        }
    
    def run(self) -> Dict:
        """
        Execute complete HRV analysis pipeline
        
        Returns:
            Dictionary with results and output file paths
        """
        print("=" * 60)
        print("HRV ANALYSIS AGENT")
        print("=" * 60)
        
        try:
            # Validate input
            self.validate_input()
            print("✓ Input validation passed\n")
            
            # Parse data
            self.parse_device_data()
            print()
            
            # Compute HRV
            self.compute_hrv_metrics()
            print()
            
            # Analyze patterns
            if self.config['output_options']['weekly_analysis']:
                self.analyze_weekly_patterns()
                print()
            
            # Analyze chakras
            if self.config['output_options']['chakra_analysis']:
                self.analyze_chakras()
                print()
            
            # Generate outputs
            self.generate_reports()
            print()
            
            # Package results
            results = self.package_outputs()
            
            print("=" * 60)
            print("ANALYSIS COMPLETE")
            print("=" * 60)
            print(f"Output directory: {self.output_dir}")
            print(f"Generated {len(self.output_files)} files")
            
            return results
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            raise

"""
Simple CLI interface for HRV Agent
Allows running analysis from command line
"""

import argparse
import json
from pathlib import Path
from hrv_agent.agent import HRVAgent


def main():
    parser = argparse.ArgumentParser(
        description='HRV Analysis Agent - Analyze Apple Health heart rate data'
    )
    
    parser.add_argument(
        'zip_file',
        type=str,
        help='Path to device export.zip file (Apple Health or Fitbit)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='outputs',
        help='Output directory (default: outputs)'
    )
    
    parser.add_argument(
        '--start-date',
        type=str,
        default=None,
        help='Start date (YYYY-MM-DD format)'
    )
    
    parser.add_argument(
        '--end-date',
        type=str,
        default=None,
        help='End date (YYYY-MM-DD format)'
    )
    
    parser.add_argument(
        '--window-size',
        type=int,
        default=15,
        help='Window size in minutes (default: 15)'
    )
    
    parser.add_argument(
        '--no-outliers',
        action='store_true',
        help='Disable outlier removal'
    )
    
    parser.add_argument(
        '--skip-pdf',
        action='store_true',
        help='Skip PDF report generation'
    )
    
    parser.add_argument(
        '--skip-chakra',
        action='store_true',
        help='Skip chakra analysis'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default=None,
        help='Path to JSON config file'
    )
    
    parser.add_argument(
        '--device',
        type=str,
        default='apple_watch',
        choices=['apple_watch', 'fitbit'],
        help='Device type: apple_watch or fitbit (default: apple_watch)'
    )
    
    args = parser.parse_args()
    
    # Build configuration
    if args.config:
        with open(args.config, 'r') as f:
            config = json.load(f)
    else:
        config = {
            'device': {
                'type': args.device
            },
            'date_range': {
                'start_date': args.start_date,
                'end_date': args.end_date
            },
            'output_options': {
                'hrv_metrics_csv': True,
                'hourly_patterns_csv': True,
                'weekly_analysis': True,
                'chakra_analysis': not args.skip_chakra,
                'pdf_report': not args.skip_pdf
            },
            'analysis_config': {
                'window_size_minutes': args.window_size,
                'remove_outliers': not args.no_outliers,
                'ectopic_detection': 'malik'
            }
        }
    
    # Run analysis
    try:
        agent = HRVAgent(args.zip_file, args.output, config)
        results = agent.run()
        
        # Print summary
        print("\n" + "=" * 60)
        print("RESULTS SUMMARY")
        print("=" * 60)
        print(json.dumps(results['statistics'], indent=2))
        print("\nOutput files:")
        for output_type, path in results['output_files'].items():
            print(f"  • {output_type}: {path}")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Analysis failed: {str(e)}")
        return 1


if __name__ == '__main__':
    exit(main())

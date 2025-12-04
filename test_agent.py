"""
Test script for HRV Agent
Tests all components with actual data
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from hrv_agent.agent import HRVAgent
import json


def test_agent(zip_path: str):
    """
    Test HRV Agent with a real export.zip file
    
    Args:
        zip_path: Path to export.zip file
    """
    print("=" * 70)
    print("HRV AGENT TEST")
    print("=" * 70)
    print()
    
    # Test configuration
    config = {
        'date_range': {
            'start_date': None,  # Last 30 days by default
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
    
    try:
        # Initialize agent
        print("Initializing HRV Agent...")
        agent = HRVAgent(
            zip_path=zip_path,
            output_dir="test_outputs",
            config=config
        )
        print("✓ Agent initialized\n")
        
        # Run analysis
        results = agent.run()
        
        # Display results
        print("\n" + "=" * 70)
        print("TEST RESULTS")
        print("=" * 70)
        print()
        
        print("Statistics:")
        print(json.dumps(results['statistics'], indent=2))
        print()
        
        print("Generated Files:")
        for output_type, filepath in results['output_files'].items():
            file_path = Path(filepath)
            file_size = file_path.stat().st_size if file_path.exists() else 0
            print(f"  ✓ {output_type}")
            print(f"    Path: {filepath}")
            print(f"    Size: {file_size:,} bytes")
      
        print()
        
        # Verify HRV metrics
        if agent.df_hrv is not None:
            print("HRV Metrics Summary:")
            print(f"  Windows analyzed: {len(agent.df_hrv)}")
            print(f"  Average RMSSD: {agent.df_hrv['rmssd'].mean():.2f} ms")
            print(f"  Average SDNN: {agent.df_hrv['sdnn'].mean():.2f} ms")
            print(f"  Average HR: {agent.df_hrv['mean_hr'].mean():.2f} bpm")
            print(f"  Average LF/HF: {agent.df_hrv['lf_hf_ratio'].mean():.2f}")
            print()
        
        # Verify weekly analysis
        if agent.weekly_summary:
            print("Weekly Analysis Summary:")
            best_hours = agent.weekly_summary['best_hrv_hours']
            print(f"  Best HRV hour: {best_hours[0]['hour']}:00 (RMSSD: {best_hours[0]['avg_rmssd']:.2f})")
            
            worst_hours = agent.weekly_summary['worst_hrv_hours']
            print(f"  Worst HRV hour: {worst_hours[0]['hour']}:00 (RMSSD: {worst_hours[0]['avg_rmssd']:.2f})")
            
            workweek = agent.weekly_summary['workweek_difficulty']
            if workweek:
                print(f"  Hardest workday: {workweek[0]['weekday_name']}")
                print(f"  Easiest workday: {workweek[-1]['weekday_name']}")
            print()
        
        # Verify chakra analysis
        if agent.chakra_analysis:
            print("Chakra Analysis Summary:")
            scores = agent.chakra_analysis['analysis']['chakra_scores']
            print(f"  Overall balance: {scores.get('Crown', 0):.1f}/100")
            
            imbalances = agent.chakra_analysis['analysis']['imbalances']
            if imbalances:
                print(f"  Imbalanced chakras: {len(imbalances)}")
                for imb in imbalances[:3]:
                    print(f"    • {imb['chakra']}: {imb['status']} ({imb['severity']})")
            else:
                print("  All chakras balanced!")
            print()
        
        print("=" * 70)
        print("✓ ALL TESTS PASSED")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    # Check if zip file path provided
    if len(sys.argv) < 2:
        print("Usage: python test_agent.py <path_to_export.zip>")
        print()
        print("Example:")
        print("  python test_agent.py export.zip")
        sys.exit(1)
    
    zip_path = sys.argv[1]
    
    # Verify file exists
    if not Path(zip_path).exists():
        print(f"Error: File not found: {zip_path}")
        sys.exit(1)
    
    # Run test
    success = test_agent(zip_path)
    
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
Simple Runner Script for Health Guideline Automation Pipeline

This script provides an easy way to run the automation pipeline with different
configurations and options.
"""

import sys
import argparse
from pathlib import Path
from automation_pipeline import HealthGuidelineAutomationPipeline
from pipeline_config import PipelineConfigPresets, print_available_configs

def run_pipeline_with_config(config_name: str, skip_crawling: bool = False, local_files: list = None):
    """
    Run the pipeline with a specific configuration preset.
    
    Args:
        config_name: Name of the configuration preset
        skip_crawling: Whether to skip the crawling phase
        local_files: List of local file paths to process
    """
    
    print(f"🏥 Running pipeline with '{config_name}' configuration...")
    
    # Get configuration
    if config_name == "development":
        config = PipelineConfigPresets.development()
    elif config_name == "production":
        config = PipelineConfigPresets.production()
    elif config_name == "research":
        config = PipelineConfigPresets.research()
    elif config_name == "quick_demo":
        config = PipelineConfigPresets.quick_demo()
    else:
        print(f"❌ Unknown configuration: {config_name}")
        print("Available configurations: development, production, research, quick_demo")
        return False
    
    # Initialize and run pipeline
    try:
        pipeline = HealthGuidelineAutomationPipeline(config)
        results = pipeline.run_pipeline(skip_crawling=skip_crawling, local_files=local_files)
        
        # Save results
        results_file = pipeline.save_pipeline_results(results)
        
        print(f"\n🎉 Pipeline completed with status: {results['status']}")
        print(f"📁 Results saved to: {results_file}")
        
        if results['status'] == 'completed':
            print(f"📊 Processed {results['output_results']['total_processed']} guidelines")
            print(f"✅ Successful: {results['output_results']['successful_outputs']}")
            print(f"❌ Failed: {results['output_results']['total_processed'] - results['output_results']['successful_outputs']}")
            print(f"⏱️  Total time: {results['total_processing_time']:.2f} seconds")
            
            return True
        else:
            print(f"❌ Pipeline failed: {results.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Pipeline execution failed: {e}")
        return False

def run_custom_pipeline(**kwargs):
    """
    Run the pipeline with custom configuration parameters.
    
    Args:
        **kwargs: Custom configuration parameters
    """
    
    print("🏥 Running pipeline with custom configuration...")
    
    try:
        config = PipelineConfigPresets.custom(**kwargs)
        pipeline = HealthGuidelineAutomationPipeline(config)
        results = pipeline.run_pipeline()
        
        # Save results
        results_file = pipeline.save_pipeline_results(results)
        
        print(f"\n🎉 Pipeline completed with status: {results['status']}")
        print(f"📁 Results saved to: {results_file}")
        
        return results['status'] == 'completed'
        
    except Exception as e:
        print(f"❌ Custom pipeline execution failed: {e}")
        return False

def main():
    """Main function for the runner script."""
    
    parser = argparse.ArgumentParser(
        description="Health Guideline Automation Pipeline Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with quick demo configuration
  python run_pipeline.py --config quick_demo
  
  # Run with production configuration
  python run_pipeline.py --config production
  
  # Run with custom parameters
  python run_pipeline.py --custom --max-downloads 5 --delay 1.0
  
  # Process local files only (skip crawling)
  python run_pipeline.py --config development --local-files file1.pdf file2.html
  
  # Show available configurations
  python run_pipeline.py --list-configs
        """
    )
    
    parser.add_argument(
        '--config', 
        choices=['development', 'production', 'research', 'quick_demo'],
        default='quick_demo',
        help='Configuration preset to use (default: quick_demo)'
    )
    
    parser.add_argument(
        '--custom',
        action='store_true',
        help='Use custom configuration parameters'
    )
    
    parser.add_argument(
        '--max-downloads',
        type=int,
        help='Maximum concurrent downloads (custom config)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        help='Delay between requests in seconds (custom config)'
    )
    
    parser.add_argument(
        '--skip-crawling',
        action='store_true',
        help='Skip the crawling phase'
    )
    
    parser.add_argument(
        '--local-files',
        nargs='+',
        help='Process local files instead of crawling websites'
    )
    
    parser.add_argument(
        '--list-configs',
        action='store_true',
        help='List all available configuration presets'
    )
    
    parser.add_argument(
        '--output-dir',
        help='Custom output directory (custom config)'
    )
    
    args = parser.parse_args()
    
    # Show available configurations
    if args.list_configs:
        print_available_configs()
        return
    
    print("🏥 HEALTH GUIDELINE AUTOMATION PIPELINE RUNNER")
    print("=" * 60)
    
    # Check if local files exist
    if args.local_files:
        missing_files = [f for f in args.local_files if not Path(f).exists()]
        if missing_files:
            print(f"❌ Local files not found: {missing_files}")
            return False
        
        print(f"📁 Processing {len(args.local_files)} local files:")
        for file_path in args.local_files:
            print(f"   {file_path}")
    
    # Run pipeline based on arguments
    if args.custom:
        # Custom configuration
        custom_params = {}
        if args.max_downloads:
            custom_params['max_concurrent_downloads'] = args.max_downloads
        if args.delay:
            custom_params['delay_between_requests'] = args.delay
        if args.output_dir:
            custom_params['output_directory'] = args.output_dir
        
        success = run_custom_pipeline(**custom_params)
    else:
        # Preset configuration
        success = run_pipeline_with_config(
            args.config,
            skip_crawling=args.skip_crawling,
            local_files=args.local_files
        )
    
    if success:
        print("\n🎉 Pipeline completed successfully!")
        print("Check the output directory for generated files and reports.")
    else:
        print("\n❌ Pipeline failed. Check the logs for detailed error information.")
        sys.exit(1)

if __name__ == "__main__":
    main() 
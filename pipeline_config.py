#!/usr/bin/env python3
"""
Configuration presets for the Health Guideline Automation Pipeline

This file contains different configuration options for various use cases:
- Development/Testing: Fast processing with minimal delays
- Production: Robust processing with proper rate limiting
- Research: Comprehensive processing with all features enabled
- Quick Demo: Minimal processing for demonstration purposes
"""

from automation_pipeline import PipelineConfig

class PipelineConfigPresets:
    """Predefined configuration presets for different use cases."""
    
    @staticmethod
    def development() -> PipelineConfig:
        """Development configuration for testing and debugging."""
        return PipelineConfig(
            max_concurrent_downloads=1,
            download_timeout=15,
            retry_attempts=1,
            delay_between_requests=0.5,
            max_file_size_mb=10,
            enable_nlp_processing=True,
            enable_enhanced_metadata=True,
            output_directory="dev_output",
            output_format="json",
            include_validation_errors=True,
            generate_summary_report=True,
            log_level="DEBUG",
            log_to_file=True,
            log_file="dev_pipeline.log"
        )
    
    @staticmethod
    def production() -> PipelineConfig:
        """Production configuration for robust processing."""
        return PipelineConfig(
            max_concurrent_downloads=3,
            download_timeout=60,
            retry_attempts=3,
            delay_between_requests=2.0,
            max_file_size_mb=100,
            enable_nlp_processing=True,
            enable_enhanced_metadata=True,
            output_directory="production_output",
            output_format="json",
            include_validation_errors=True,
            generate_summary_report=True,
            log_level="INFO",
            log_to_file=True,
            log_file="production_pipeline.log"
        )
    
    @staticmethod
    def research() -> PipelineConfig:
        """Research configuration for comprehensive analysis."""
        return PipelineConfig(
            max_concurrent_downloads=2,
            download_timeout=45,
            retry_attempts=2,
            delay_between_requests=1.5,
            max_file_size_mb=50,
            enable_nlp_processing=True,
            enable_enhanced_metadata=True,
            output_directory="research_output",
            output_format="json",
            include_validation_errors=True,
            generate_summary_report=True,
            log_level="INFO",
            log_to_file=True,
            log_file="research_pipeline.log"
        )
    
    @staticmethod
    def quick_demo() -> PipelineConfig:
        """Quick demo configuration for fast demonstration."""
        return PipelineConfig(
            max_concurrent_downloads=1,
            download_timeout=20,
            retry_attempts=1,
            delay_between_requests=0.5,
            max_file_size_mb=20,
            enable_nlp_processing=True,
            enable_enhanced_metadata=False,
            output_directory="demo_output",
            output_format="json",
            include_validation_errors=True,
            generate_summary_report=True,
            log_level="INFO",
            log_to_file=False,
            log_file="demo_pipeline.log"
        )
    
    @staticmethod
    def custom(**kwargs) -> PipelineConfig:
        """Custom configuration with user-specified parameters."""
        base_config = PipelineConfig()
        
        # Update with custom parameters
        for key, value in kwargs.items():
            if hasattr(base_config, key):
                setattr(base_config, key, value)
            else:
                print(f"Warning: Unknown configuration parameter '{key}'")
        
        return base_config

# Example usage configurations
EXAMPLE_CONFIGS = {
    "development": {
        "description": "Fast processing for development and testing",
        "use_case": "When developing new features or debugging issues",
        "config": PipelineConfigPresets.development()
    },
    "production": {
        "description": "Robust processing for production environments",
        "use_case": "When running the pipeline in production with real data",
        "config": PipelineConfigPresets.production()
    },
    "research": {
        "description": "Comprehensive processing for research purposes",
        "use_case": "When conducting detailed analysis of health guidelines",
        "config": PipelineConfigPresets.research()
    },
    "quick_demo": {
        "description": "Fast processing for demonstrations",
        "use_case": "When showing the pipeline to stakeholders or in presentations",
        "config": PipelineConfigPresets.quick_demo()
    }
}

def print_available_configs():
    """Print all available configuration presets."""
    print("🏥 Available Pipeline Configuration Presets")
    print("=" * 60)
    
    for name, info in EXAMPLE_CONFIGS.items():
        print(f"\n📋 {name.upper()}")
        print(f"   Description: {info['description']}")
        print(f"   Use Case: {info['use_case']}")
        print(f"   Concurrent Downloads: {info['config'].max_concurrent_downloads}")
        print(f"   Delay Between Requests: {info['config'].delay_between_requests}s")
        print(f"   Max File Size: {info['config'].max_file_size_mb}MB")
        print(f"   NLP Processing: {'Enabled' if info['config'].enable_nlp_processing else 'Disabled'}")
        print(f"   Enhanced Metadata: {'Enabled' if info['config'].enable_enhanced_metadata else 'Disabled'}")
        print(f"   Output Directory: {info['config'].output_directory}")

if __name__ == "__main__":
    print_available_configs() 
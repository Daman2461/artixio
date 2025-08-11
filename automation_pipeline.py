#!/usr/bin/env python3
"""
Modular Automation Pipeline for Health Authority Guidelines

A comprehensive automation system that connects:
1. Web crawler for collecting guideline links
2. Document parser for extracting metadata
3. NLP pipeline for summary and topic generation
4. Output validator and formatter

Features:
- Modular design for easy extension
- Comprehensive logging and error handling
- Configurable processing parameters
- Batch processing capabilities
- Progress tracking and reporting
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import traceback
from dataclasses import dataclass, asdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Import our modules
try:
    from enhanced_crawler import EnhancedGuidelineCrawlerManager
    from health_guideline_parser import HealthGuidelineParser
    from nlp_pipeline import RegulatoryNLPPipeline
    from json_validator import MetadataValidator, JSONOutputGenerator
    print("✅ All required modules imported successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required modules are available")
    sys.exit(1)

@dataclass
class PipelineConfig:
    """Configuration for the automation pipeline."""
    
    # Crawling settings
    max_concurrent_downloads: int = 3
    download_timeout: int = 30
    retry_attempts: int = 3
    delay_between_requests: float = 2.0
    
    # Processing settings
    max_file_size_mb: int = 50
    supported_formats: List[str] = None
    enable_nlp_processing: bool = True
    enable_enhanced_metadata: bool = True
    
    # Output settings
    output_directory: str = "pipeline_output"
    output_format: str = "json"  # json, csv, excel
    include_validation_errors: bool = True
    generate_summary_report: bool = True
    
    # Logging settings
    log_level: str = "INFO"
    log_to_file: bool = True
    log_file: str = "pipeline.log"
    
    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = ['.pdf', '.html', '.htm', '.doc', '.docx']

@dataclass
class ProcessingResult:
    """Result of processing a single guideline."""
    
    source_url: str
    file_path: Optional[str]
    file_type: str
    processing_status: str  # success, failed, skipped
    metadata: Optional[Dict[str, Any]] = None
    nlp_results: Optional[Dict[str, Any]] = None
    validation_errors: List[str] = None
    processing_time: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.validation_errors is None:
            self.validation_errors = []

class PipelineLogger:
    """Centralized logging for the automation pipeline."""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration."""
        
        # Create logs directory
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Configure logging
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Setup root logger
        self.logger = logging.getLogger('HealthGuidelinePipeline')
        self.logger.setLevel(log_level)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        if self.config.log_to_file:
            log_file_path = logs_dir / self.config.log_file
            file_handler = logging.FileHandler(log_file_path, encoding='utf-8')
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        self.logger.info("Pipeline logging initialized")
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)

class CrawlingModule:
    """Module responsible for crawling health authority websites."""
    
    def __init__(self, config: PipelineConfig, logger: PipelineLogger):
        self.config = config
        self.logger = logger
        self.crawler_manager = EnhancedGuidelineCrawlerManager()
    
    def crawl_websites(self) -> Dict[str, Any]:
        """
        Crawl all configured health authority websites.
        
        Returns:
            Dictionary containing crawling results
        """
        
        self.logger.info("Starting website crawling phase...")
        
        try:
            # Crawl all websites
            all_guidelines = self.crawler_manager.crawl_all()
            
            # Save individual results
            for crawler in self.crawler_manager.crawlers:
                crawler.save_results()
            
            # Save combined results
            self.crawler_manager.save_combined_results()
            
            # Prepare results summary
            results = {
                'total_guidelines': len(all_guidelines),
                'guidelines_by_source': {
                    crawler.name: len(crawler.guidelines) 
                    for crawler in self.crawler_manager.crawlers
                },
                'all_guidelines': all_guidelines,
                'crawling_timestamp': datetime.now().isoformat(),
                'status': 'completed'
            }
            
            self.logger.info(f"Crawling completed: {results['total_guidelines']} guidelines found")
            
            # Log breakdown by source
            for source, count in results['guidelines_by_source'].items():
                self.logger.info(f"  {source}: {count} guidelines")
            
            return results
            
        except Exception as e:
            error_msg = f"Crawling failed: {e}"
            self.logger.error(error_msg)
            return {
                'total_guidelines': 0,
                'guidelines_by_source': {},
                'all_guidelines': [],
                'crawling_timestamp': datetime.now().isoformat(),
                'status': 'failed',
                'error': error_msg
            }
    
    def get_downloadable_guidelines(self, crawling_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filter guidelines to only those that can be downloaded and processed.
        
        Args:
            crawling_results: Results from crawling phase
            
        Returns:
            List of guidelines ready for download
        """
        
        downloadable = []
        
        for guideline in crawling_results.get('all_guidelines', []):
            url = guideline.get('url', '')
            file_type = guideline.get('file_type', '')
            
            # Check if URL is downloadable
            if url and file_type in ['PDF', 'HTML']:
                # Check file size if possible (this would require HEAD request)
                downloadable.append(guideline)
        
        self.logger.info(f"Found {len(downloadable)} downloadable guidelines")
        return downloadable

class DownloadModule:
    """Module responsible for downloading guideline documents."""
    
    def __init__(self, config: PipelineConfig, logger: PipelineLogger):
        self.config = config
        self.logger = logger
        self.download_dir = Path("downloads")
        self.download_dir.mkdir(exist_ok=True)
    
    def download_guideline(self, guideline: Dict[str, Any]) -> Optional[str]:
        """
        Download a single guideline document.
        
        Args:
            guideline: Guideline metadata containing URL and file type
            
        Returns:
            Path to downloaded file, or None if download failed
        """
        
        url = guideline.get('url', '')
        file_type = guideline.get('file_type', '')
        title = guideline.get('title', 'unknown')
        
        if not url or not file_type:
            self.logger.warning(f"Skipping guideline with missing URL or file type: {title}")
            return None
        
        try:
            import requests
            
            # Create filename
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title[:100]  # Limit length
            
            # Determine file extension
            if file_type == 'PDF':
                extension = '.pdf'
            elif file_type == 'HTML':
                extension = '.html'
            else:
                extension = '.txt'
            
            filename = f"{safe_title}{extension}"
            file_path = self.download_dir / filename
            
            # Download file
            self.logger.info(f"Downloading: {title}")
            
            response = requests.get(url, timeout=self.config.download_timeout)
            response.raise_for_status()
            
            # Check file size
            content_length = len(response.content)
            if content_length > self.config.max_file_size_mb * 1024 * 1024:
                self.logger.warning(f"File too large ({content_length / 1024 / 1024:.1f}MB): {title}")
                return None
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            self.logger.info(f"Downloaded: {filename} ({content_length / 1024:.1f}KB)")
            
            # Add delay between requests
            time.sleep(self.config.delay_between_requests)
            
            return str(file_path)
            
        except Exception as e:
            self.logger.error(f"Download failed for {title}: {e}")
            return None
    
    def download_guidelines_batch(self, guidelines: List[Dict[str, Any]]) -> List[Tuple[Dict[str, Any], Optional[str]]]:
        """
        Download multiple guidelines concurrently.
        
        Args:
            guidelines: List of guidelines to download
            
        Returns:
            List of tuples (guideline, file_path)
        """
        
        self.logger.info(f"Starting batch download of {len(guidelines)} guidelines...")
        
        results = []
        
        with ThreadPoolExecutor(max_workers=self.config.max_concurrent_downloads) as executor:
            # Submit download tasks
            future_to_guideline = {
                executor.submit(self.download_guideline, guideline): guideline
                for guideline in guidelines
            }
            
            # Process completed downloads
            for future in as_completed(future_to_guideline):
                guideline = future_to_guideline[future]
                try:
                    file_path = future.result()
                    results.append((guideline, file_path))
                except Exception as e:
                    self.logger.error(f"Download task failed for {guideline.get('title', 'unknown')}: {e}")
                    results.append((guideline, None))
        
        successful_downloads = len([r for r in results if r[1] is not None])
        self.logger.info(f"Batch download completed: {successful_downloads}/{len(guidelines)} successful")
        
        return results

class ParsingModule:
    """Module responsible for parsing downloaded documents."""
    
    def __init__(self, config: PipelineConfig, logger: PipelineLogger):
        self.config = config
        self.logger = logger
        self.parser = HealthGuidelineParser()
    
    def parse_guideline(self, guideline: Dict[str, Any], file_path: str) -> Optional[Dict[str, Any]]:
        """
        Parse a single guideline document.
        
        Args:
            guideline: Original guideline metadata
            file_path: Path to downloaded file
            
        Returns:
            Parsed metadata, or None if parsing failed
        """
        
        title = guideline.get('title', 'unknown')
        
        try:
            self.logger.info(f"Parsing: {title}")
            
            # Extract metadata
            metadata = self.parser.extract_health_guideline_metadata(file_path, guideline.get('url'))
            
            # Add original crawling data
            metadata['source_url'] = guideline.get('url', '')
            metadata['crawled_title'] = guideline.get('title', '')
            metadata['crawled_file_type'] = guideline.get('file_type', '')
            metadata['parsing_timestamp'] = datetime.now().isoformat()
            
            self.logger.info(f"Parsing completed: {title}")
            return metadata
            
        except Exception as e:
            self.logger.error(f"Parsing failed for {title}: {e}")
            return None
    
    def parse_guidelines_batch(self, download_results: List[Tuple[Dict[str, Any], Optional[str]]]) -> List[ProcessingResult]:
        """
        Parse multiple guidelines.
        
        Args:
            download_results: List of (guideline, file_path) tuples
            
        Returns:
            List of ProcessingResult objects
        """
        
        self.logger.info(f"Starting batch parsing of {len(download_results)} guidelines...")
        
        results = []
        
        for guideline, file_path in download_results:
            start_time = time.time()
            
            if file_path is None:
                # Download failed
                result = ProcessingResult(
                    source_url=guideline.get('url', ''),
                    file_path=None,
                    file_type=guideline.get('file_type', ''),
                    processing_status='failed',
                    error_message='Download failed',
                    processing_time=0.0
                )
            else:
                # Parse the document
                metadata = self.parse_guideline(guideline, file_path)
                
                if metadata:
                    result = ProcessingResult(
                        source_url=guideline.get('url', ''),
                        file_path=file_path,
                        file_type=guideline.get('file_type', ''),
                        processing_status='success',
                        metadata=metadata,
                        processing_time=time.time() - start_time
                    )
                else:
                    result = ProcessingResult(
                        source_url=guideline.get('url', ''),
                        file_path=file_path,
                        file_type=guideline.get('file_type', ''),
                        processing_status='failed',
                        error_message='Parsing failed',
                        processing_time=time.time() - start_time
                    )
            
            results.append(result)
        
        successful_parses = len([r for r in results if r.processing_status == 'success'])
        self.logger.info(f"Batch parsing completed: {successful_parses}/{len(results)} successful")
        
        return results

class NLPModule:
    """Module responsible for NLP processing of parsed content."""
    
    def __init__(self, config: PipelineConfig, logger: PipelineLogger):
        self.config = config
        self.logger = logger
        self.nlp_pipeline = RegulatoryNLPPipeline()
    
    def process_guideline(self, processing_result: ProcessingResult) -> ProcessingResult:
        """
        Apply NLP processing to a single guideline.
        
        Args:
            processing_result: Result from parsing phase
            
        Returns:
            Updated ProcessingResult with NLP data
        """
        
        if processing_result.processing_status != 'success' or not processing_result.metadata:
            return processing_result
        
        title = processing_result.metadata.get('title', 'unknown')
        
        try:
            self.logger.info(f"Applying NLP processing: {title}")
            
            # Extract text content for NLP processing
            text_content = processing_result.metadata.get('summary', '')
            if not text_content:
                text_content = processing_result.metadata.get('title', '')
            
            # Apply NLP processing
            nlp_results = self.nlp_pipeline.extract_summary_and_topics(text_content)
            
            # Update processing result
            processing_result.nlp_results = nlp_results
            processing_result.metadata['nlp_summary'] = nlp_results.get('summary', '')
            processing_result.metadata['nlp_topics'] = nlp_results.get('topics', [])
            processing_result.metadata['nlp_timestamp'] = datetime.now().isoformat()
            
            self.logger.info(f"NLP processing completed: {title}")
            
        except Exception as e:
            self.logger.error(f"NLP processing failed for {title}: {e}")
            processing_result.error_message = f"NLP processing failed: {e}"
        
        return processing_result
    
    def process_guidelines_batch(self, parsing_results: List[ProcessingResult]) -> List[ProcessingResult]:
        """
        Apply NLP processing to multiple guidelines.
        
        Args:
            parsing_results: List of ProcessingResult objects from parsing phase
            
        Returns:
            List of updated ProcessingResult objects
        """
        
        if not self.config.enable_nlp_processing:
            self.logger.info("NLP processing disabled, skipping...")
            return parsing_results
        
        self.logger.info(f"Starting batch NLP processing of {len(parsing_results)} guidelines...")
        
        results = []
        
        for result in parsing_results:
            if result.processing_status == 'success':
                updated_result = self.process_guideline(result)
                results.append(updated_result)
            else:
                results.append(result)
        
        successful_nlp = len([r for r in results if r.nlp_results is not None])
        self.logger.info(f"Batch NLP processing completed: {successful_nlp}/{len(results)} successful")
        
        return results

class OutputModule:
    """Module responsible for validating and formatting output."""
    
    def __init__(self, config: PipelineConfig, logger: PipelineLogger):
        self.config = config
        self.logger = logger
        self.validator = MetadataValidator()
        self.json_generator = JSONOutputGenerator(self.validator)
        
        # Set output directory
        output_dir = Path(config.output_directory)
        output_dir.mkdir(exist_ok=True)
        self.json_generator.set_output_directory(str(output_dir))
    
    def validate_and_format_guideline(self, processing_result: ProcessingResult) -> ProcessingResult:
        """
        Validate and format a single guideline.
        
        Args:
            processing_result: Result from NLP processing phase
            
        Returns:
            Updated ProcessingResult with validation results
        """
        
        if processing_result.processing_status != 'success' or not processing_result.metadata:
            return processing_result
        
        title = processing_result.metadata.get('title', 'unknown')
        
        try:
            self.logger.info(f"Validating and formatting: {title}")
            
            # Validate metadata
            is_valid, errors, cleaned_data = self.validator.validate_metadata(processing_result.metadata)
            
            # Update processing result
            processing_result.validation_errors = errors
            processing_result.metadata['validation_status'] = 'valid' if is_valid else 'invalid'
            processing_result.metadata['validation_errors'] = errors
            
            if is_valid:
                # Generate JSON output
                filename = f"guideline_{hash(title) % 10000:04d}"
                success, output_path, json_errors = self.json_generator.generate_json(
                    cleaned_data, filename
                )
                
                if success:
                    processing_result.metadata['output_file'] = output_path
                    self.logger.info(f"Output generated: {os.path.basename(output_path)}")
                else:
                    processing_result.error_message = f"JSON generation failed: {json_errors}"
            
            self.logger.info(f"Validation and formatting completed: {title}")
            
        except Exception as e:
            self.logger.error(f"Validation and formatting failed for {title}: {e}")
            processing_result.error_message = f"Validation and formatting failed: {e}"
        
        return processing_result
    
    def process_guidelines_batch(self, nlp_results: List[ProcessingResult]) -> List[ProcessingResult]:
        """
        Validate and format multiple guidelines.
        
        Args:
            nlp_results: List of ProcessingResult objects from NLP phase
            
        Returns:
            List of updated ProcessingResult objects
        """
        
        self.logger.info(f"Starting batch validation and formatting of {len(nlp_results)} guidelines...")
        
        results = []
        
        for result in nlp_results:
            if result.processing_status == 'success':
                updated_result = self.validate_and_format_guideline(result)
                results.append(updated_result)
            else:
                results.append(result)
        
        successful_outputs = len([r for r in results if r.metadata and r.metadata.get('output_file')])
        self.logger.info(f"Batch validation and formatting completed: {successful_outputs}/{len(results)} successful")
        
        return results
    
    def generate_summary_report(self, all_results: List[ProcessingResult]) -> str:
        """
        Generate a comprehensive summary report.
        
        Args:
            all_results: All processing results
            
        Returns:
            Path to generated report file
        """
        
        if not self.config.generate_summary_report:
            return ""
        
        self.logger.info("Generating summary report...")
        
        # Calculate statistics
        total_processed = len(all_results)
        successful = len([r for r in all_results if r.processing_status == 'success'])
        failed = len([r for r in all_results if r.processing_status == 'failed'])
        
        successful_with_nlp = len([r for r in all_results if r.nlp_results is not None])
        successful_with_output = len([r for r in all_results if r.metadata and r.metadata.get('output_file')])
        
        # Generate report
        report_data = {
            'pipeline_summary': {
                'total_processed': total_processed,
                'successful': successful,
                'failed': failed,
                'successful_with_nlp': successful_with_nlp,
                'successful_with_output': successful_with_output,
                'processing_timestamp': datetime.now().isoformat()
            },
            'results_by_status': {
                'success': [asdict(r) for r in all_results if r.processing_status == 'success'],
                'failed': [asdict(r) for r in all_results if r.processing_status == 'failed']
            },
            'errors_summary': {
                'download_errors': [r.error_message for r in all_results if r.error_message and 'Download' in r.error_message],
                'parsing_errors': [r.error_message for r in all_results if r.error_message and 'Parsing' in r.error_message],
                'nlp_errors': [r.error_message for r in all_results if r.error_message and 'NLP' in r.error_message],
                'validation_errors': [r.error_message for r in all_results if r.error_message and 'Validation' in r.error_message]
            }
        }
        
        # Save report
        report_file = Path(self.config.output_directory) / "pipeline_summary_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        
        self.logger.info(f"Summary report generated: {report_file}")
        return str(report_file)

class HealthGuidelineAutomationPipeline:
    """
    Main automation pipeline that orchestrates all modules.
    
    This class coordinates the entire workflow from crawling to final output.
    """
    
    def __init__(self, config: PipelineConfig = None):
        self.config = config or PipelineConfig()
        self.logger = PipelineLogger(self.config)
        
        # Initialize modules
        self.crawling_module = CrawlingModule(self.config, self.logger)
        self.download_module = DownloadModule(self.config, self.logger)
        self.parsing_module = ParsingModule(self.config, self.logger)
        self.nlp_module = NLPModule(self.config, self.logger)
        self.output_module = OutputModule(self.config, self.logger)
        
        self.logger.info("Health Guideline Automation Pipeline initialized")
    
    def run_pipeline(self, skip_crawling: bool = False, local_files: List[str] = None) -> Dict[str, Any]:
        """
        Run the complete automation pipeline.
        
        Args:
            skip_crawling: Whether to skip the crawling phase
            local_files: List of local file paths to process instead of crawling
            
        Returns:
            Dictionary containing pipeline results
        """
        
        start_time = time.time()
        self.logger.info("Starting automation pipeline...")
        
        pipeline_results = {
            'pipeline_start_time': datetime.now().isoformat(),
            'configuration': asdict(self.config),
            'crawling_results': None,
            'download_results': None,
            'parsing_results': None,
            'nlp_results': None,
            'output_results': None,
            'summary_report': None,
            'total_processing_time': 0.0,
            'status': 'running'
        }
        
        try:
            # Phase 1: Crawling
            if not skip_crawling:
                self.logger.info("=" * 60)
                self.logger.info("PHASE 1: WEBSITE CRAWLING")
                self.logger.info("=" * 60)
                
                crawling_results = self.crawling_module.crawl_websites()
                pipeline_results['crawling_results'] = crawling_results
                
                if crawling_results['status'] == 'failed':
                    raise Exception("Crawling phase failed")
                
                # Get downloadable guidelines
                guidelines = self.crawling_module.get_downloadable_guidelines(crawling_results)
            else:
                self.logger.info("Skipping crawling phase")
                guidelines = []
            
            # Phase 2: Download
            self.logger.info("=" * 60)
            self.logger.info("PHASE 2: DOCUMENT DOWNLOAD")
            self.logger.info("=" * 60)
            
            if local_files:
                # Process local files instead of downloading
                self.logger.info(f"Processing {len(local_files)} local files")
                download_results = [(None, file_path) for file_path in local_files]
            else:
                download_results = self.download_module.download_guidelines_batch(guidelines)
            
            pipeline_results['download_results'] = {
                'total_files': len(download_results),
                'successful_downloads': len([r for r in download_results if r[1] is not None]),
                'download_details': download_results
            }
            
            # Phase 3: Parsing
            self.logger.info("=" * 60)
            self.logger.info("PHASE 3: DOCUMENT PARSING")
            self.logger.info("=" * 60)
            
            parsing_results = self.parsing_module.parse_guidelines_batch(download_results)
            pipeline_results['parsing_results'] = {
                'total_parsed': len(parsing_results),
                'successful_parses': len([r for r in parsing_results if r.processing_status == 'success']),
                'parsing_details': [asdict(r) for r in parsing_results]
            }
            
            # Phase 4: NLP Processing
            if self.config.enable_nlp_processing:
                self.logger.info("=" * 60)
                self.logger.info("PHASE 4: NLP PROCESSING")
                self.logger.info("=" * 60)
                
                nlp_results = self.nlp_module.process_guidelines_batch(parsing_results)
                pipeline_results['nlp_results'] = {
                    'total_processed': len(nlp_results),
                    'successful_nlp': len([r for r in nlp_results if r.nlp_results is not None]),
                    'nlp_details': [asdict(r) for r in nlp_results]
                }
            else:
                nlp_results = parsing_results
                pipeline_results['nlp_results'] = {
                    'total_processed': len(nlp_results),
                    'successful_nlp': 0,
                    'nlp_details': [asdict(r) for r in nlp_results]
                }
            
            # Phase 5: Output Generation
            self.logger.info("=" * 60)
            self.logger.info("PHASE 5: OUTPUT GENERATION")
            self.logger.info("=" * 60)
            
            output_results = self.output_module.process_guidelines_batch(nlp_results)
            pipeline_results['output_results'] = {
                'total_processed': len(output_results),
                'successful_outputs': len([r for r in output_results if r.metadata and r.metadata.get('output_file')]),
                'output_details': [asdict(r) for r in output_results]
            }
            
            # Generate summary report
            summary_report = self.output_module.generate_summary_report(output_results)
            pipeline_results['summary_report'] = summary_report
            
            # Pipeline completed successfully
            pipeline_results['status'] = 'completed'
            pipeline_results['total_processing_time'] = time.time() - start_time
            
            self.logger.info("=" * 60)
            self.logger.info("PIPELINE COMPLETED SUCCESSFULLY")
            self.logger.info("=" * 60)
            
            # Log final statistics
            total_processed = len(output_results)
            successful = len([r for r in output_results if r.processing_status == 'success'])
            failed = len([r for r in output_results if r.processing_status == 'failed'])
            
            self.logger.info(f"Final Results:")
            self.logger.info(f"  Total processed: {total_processed}")
            self.logger.info(f"  Successful: {successful}")
            self.logger.info(f"  Failed: {failed}")
            self.logger.info(f"  Processing time: {pipeline_results['total_processing_time']:.2f} seconds")
            
        except Exception as e:
            error_msg = f"Pipeline failed: {e}"
            self.logger.error(error_msg)
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            
            pipeline_results['status'] = 'failed'
            pipeline_results['error'] = error_msg
            pipeline_results['total_processing_time'] = time.time() - start_time
        
        return pipeline_results
    
    def save_pipeline_results(self, results: Dict[str, Any]) -> str:
        """
        Save pipeline results to a file.
        
        Args:
            results: Pipeline results dictionary
            
        Returns:
            Path to saved results file
        """
        
        results_file = Path(self.config.output_directory) / "pipeline_results.json"
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False, default=str)
        
        self.logger.info(f"Pipeline results saved to: {results_file}")
        return str(results_file)


def main():
    """Main function demonstrating the automation pipeline."""
    
    print("🏥 HEALTH GUIDELINE AUTOMATION PIPELINE")
    print("=" * 60)
    
    # Create configuration
    config = PipelineConfig(
        max_concurrent_downloads=2,  # Conservative for demo
        download_timeout=30,
        retry_attempts=2,
        delay_between_requests=1.0,
        max_file_size_mb=25,
        enable_nlp_processing=True,
        enable_enhanced_metadata=True,
        output_directory="pipeline_output",
        output_format="json",
        include_validation_errors=True,
        generate_summary_report=True,
        log_level="INFO",
        log_to_file=True
    )
    
    # Initialize pipeline
    pipeline = HealthGuidelineAutomationPipeline(config)
    
    # Run pipeline
    print("\n🚀 Starting automation pipeline...")
    print("   This will crawl health authority websites, download guidelines,")
    print("   parse documents, apply NLP processing, and generate structured output.")
    print("\n   Estimated time: 5-15 minutes depending on website response times.")
    
    try:
        results = pipeline.run_pipeline()
        
        # Save results
        results_file = pipeline.save_pipeline_results(results)
        
        print(f"\n🎉 Pipeline completed with status: {results['status']}")
        print(f"📁 Results saved to: {results_file}")
        
        if results['status'] == 'completed':
            print(f"📊 Processed {results['output_results']['total_processed']} guidelines")
            print(f"✅ Successful: {results['output_results']['successful_outputs']}")
            print(f"❌ Failed: {results['output_results']['total_processed'] - results['output_results']['successful_outputs']}")
            print(f"⏱️  Total time: {results['total_processing_time']:.2f} seconds")
        
    except KeyboardInterrupt:
        print("\n⚠️ Pipeline interrupted by user")
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        print("Check the logs for detailed error information")


if __name__ == "__main__":
    main() 
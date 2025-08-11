# 🏥 Health Guideline Automation Pipeline

A comprehensive, modular automation system that orchestrates the entire workflow from crawling health authority websites to generating structured JSON output with advanced NLP processing.

## 🎯 **Pipeline Overview**

The automation pipeline integrates all components into a seamless workflow:

```
🌐 Health Authority Websites
         ↓
🕷️ Web Crawler (CDSCO, FDA, EMA)
         ↓
📥 Document Downloader
         ↓
📄 Document Parser (PDF, HTML, Word)
         ↓
🧠 NLP Pipeline (Summary + Topics)
         ↓
✅ Validation & JSON Output
         ↓
📊 Structured Results + Reports
```

## 🏗️ **Architecture**

### **Core Modules**

1. **`CrawlingModule`** - Collects guideline links from health authority websites
2. **`DownloadModule`** - Downloads documents with concurrent processing
3. **`ParsingModule`** - Extracts metadata from various document formats
4. **`NLPModule`** - Generates summaries and extracts topics using AI
5. **`OutputModule`** - Validates data and generates structured output
6. **`PipelineLogger`** - Centralized logging and monitoring

### **Configuration System**

- **Preset Configurations**: Development, Production, Research, Quick Demo
- **Custom Configurations**: User-defined parameters
- **Runtime Configuration**: Command-line options

## 🚀 **Quick Start**

### **1. Basic Usage**

```bash
# Run with quick demo configuration (recommended for first use)
python run_pipeline.py --config quick_demo

# Run with production configuration
python run_pipeline.py --config production

# Show all available configurations
python run_pipeline.py --list-configs
```

### **2. Advanced Usage**

```bash
# Process local files only (skip crawling)
python run_pipeline.py --config development --local-files file1.pdf file2.html

# Custom configuration
python run_pipeline.py --custom --max-downloads 5 --delay 1.0

# Skip crawling phase
python run_pipeline.py --config research --skip-crawling
```

### **3. Programmatic Usage**

```python
from automation_pipeline import HealthGuidelineAutomationPipeline
from pipeline_config import PipelineConfigPresets

# Use preset configuration
config = PipelineConfigPresets.research()
pipeline = HealthGuidelineAutomationPipeline(config)

# Run pipeline
results = pipeline.run_pipeline()

# Check results
if results['status'] == 'completed':
    print(f"Processed {results['output_results']['total_processed']} guidelines")
```

## ⚙️ **Configuration Presets**

### **Quick Demo** (Default)
- **Use Case**: Fast demonstrations and testing
- **Concurrent Downloads**: 1
- **Delay Between Requests**: 0.5s
- **Max File Size**: 20MB
- **NLP Processing**: Enabled
- **Enhanced Metadata**: Disabled

### **Development**
- **Use Case**: Development and debugging
- **Concurrent Downloads**: 1
- **Delay Between Requests**: 0.5s
- **Max File Size**: 10MB
- **Log Level**: DEBUG
- **All Features**: Enabled

### **Production**
- **Use Case**: Production environments
- **Concurrent Downloads**: 3
- **Delay Between Requests**: 2.0s
- **Max File Size**: 100MB
- **Retry Attempts**: 3
- **Robust Error Handling**: Enabled

### **Research**
- **Use Case**: Comprehensive analysis
- **Concurrent Downloads**: 2
- **Delay Between Requests**: 1.5s
- **Max File Size**: 50MB
- **All Features**: Enabled
- **Detailed Reporting**: Enabled

## 📋 **Pipeline Phases**

### **Phase 1: Website Crawling**
- Crawls CDSCO, FDA, and EMA websites
- Identifies downloadable guideline documents
- Filters by file type (PDF, HTML)
- Generates crawling report

### **Phase 2: Document Download**
- Downloads documents with concurrent processing
- Implements rate limiting and retry logic
- Validates file sizes and formats
- Handles download errors gracefully

### **Phase 3: Document Parsing**
- Extracts metadata from PDF, HTML, and Word documents
- Identifies health authority, country, product type
- Extracts document titles and content
- Handles parsing errors with fallbacks

### **Phase 4: NLP Processing**
- Generates 100-300 word summaries
- Extracts 5-10 relevant topics
- Uses spaCy and Transformers for advanced processing
- Falls back to rule-based methods if needed

### **Phase 5: Output Generation**
- Validates extracted metadata
- Generates structured JSON output
- Creates comprehensive reports
- Handles validation errors

## 📊 **Output Structure**

### **Generated Files**
```
pipeline_output/
├── guideline_0001_cdsco.json
├── guideline_0002_fda.json
├── guideline_0003_ema.json
├── batch_guidelines_summary.json
├── pipeline_summary_report.json
└── pipeline_results.json
```

### **JSON Output Format**
```json
{
  "country": "India",
  "agency": "CDSCO",
  "product_type": "Medical Device Class B",
  "title": "Guidance on Import License for Medical Devices",
  "summary": "This guideline outlines...",
  "topics": ["Import License", "Submission Timeline", "Application Form"],
  "health_domains": ["devices", "regulatory"],
  "guideline_type": "Import License Guideline",
  "target_audience": ["importers", "manufacturers"],
  "regulatory_status": "Final/Approved",
  "risk_level": "Medium",
  "compliance_requirements": ["documentation", "timeline", "review"],
  "extraction_timestamp": "2024-01-15T10:30:00",
  "validation_status": "valid"
}
```

## 🔧 **Customization**

### **Adding New Health Authorities**

```python
# In enhanced_crawler.py
class NewAuthorityCrawler(EnhancedHealthAuthorityCrawler):
    def __init__(self):
        super().__init__(
            "https://new-authority.com/guidelines",
            "New Authority"
        )
    
    def crawl(self):
        # Implement custom crawling logic
        pass

# Add to manager
self.crawlers.append(NewAuthorityCrawler())
```

### **Custom Configuration**

```python
from pipeline_config import PipelineConfigPresets

# Custom configuration
config = PipelineConfigPresets.custom(
    max_concurrent_downloads=5,
    delay_between_requests=1.0,
    max_file_size_mb=75,
    output_directory="custom_output"
)
```

### **Extending NLP Processing**

```python
# In nlp_pipeline.py
class CustomNLPPipeline(RegulatoryNLPPipeline):
    def _extract_custom_features(self, text):
        # Add custom NLP features
        pass
```

## 📝 **Logging and Monitoring**

### **Log Files**
- **Console Output**: Real-time progress and status
- **File Logs**: Detailed logging for debugging
- **Pipeline Logs**: Processing results and statistics

### **Progress Tracking**
- Phase-by-phase progress updates
- Real-time status monitoring
- Error reporting and handling
- Performance metrics

### **Error Handling**
- Graceful failure handling
- Retry logic for network issues
- Fallback mechanisms for parsing
- Comprehensive error reporting

## 🚨 **Error Handling**

### **Common Issues and Solutions**

1. **Network Timeouts**
   - Increase `download_timeout` in configuration
   - Reduce `max_concurrent_downloads`
   - Increase `delay_between_requests`

2. **Memory Issues**
   - Reduce `max_file_size_mb`
   - Process files in smaller batches
   - Enable garbage collection

3. **Parsing Failures**
   - Check document format support
   - Verify file integrity
   - Review parsing error logs

4. **NLP Processing Issues**
   - Ensure spaCy model is installed
   - Check available memory
   - Verify text content quality

## 🔍 **Troubleshooting**

### **Debug Mode**
```python
# Enable debug logging
config = PipelineConfigPresets.development()
config.log_level = "DEBUG"
```

### **Skip Phases**
```bash
# Skip crawling (use local files)
python run_pipeline.py --config development --local-files *.pdf

# Skip NLP processing
config.enable_nlp_processing = False
```

### **Performance Optimization**
```python
# Increase concurrency for faster processing
config.max_concurrent_downloads = 5
config.delay_between_requests = 0.5

# Reduce file size limits for memory efficiency
config.max_file_size_mb = 25
```

## 📈 **Performance Metrics**

### **Typical Processing Times**
- **Crawling**: 2-5 minutes (depending on website response)
- **Download**: 1-3 minutes per document
- **Parsing**: 10-30 seconds per document
- **NLP Processing**: 5-15 seconds per document
- **Total Pipeline**: 10-30 minutes for 10-20 documents

### **Resource Requirements**
- **Memory**: 2-4 GB RAM recommended
- **Storage**: 1-5 GB for downloads and output
- **Network**: Stable internet connection required
- **CPU**: Multi-core recommended for concurrent processing

## 🔮 **Future Enhancements**

### **Planned Features**
- Database integration for persistent storage
- Web interface for pipeline management
- Scheduled pipeline execution
- Advanced error recovery mechanisms
- Machine learning-based content classification

### **Extensibility Points**
- Custom document parsers
- Additional NLP models
- New output formats
- Integration with external APIs
- Custom validation rules

## 📚 **API Reference**

### **Main Classes**

#### `HealthGuidelineAutomationPipeline`
Main pipeline orchestrator class.

**Methods:**
- `run_pipeline(skip_crawling=False, local_files=None)`: Execute the complete pipeline
- `save_pipeline_results(results)`: Save results to file

#### `PipelineConfig`
Configuration class for pipeline parameters.

**Key Attributes:**
- `max_concurrent_downloads`: Number of concurrent downloads
- `delay_between_requests`: Delay between HTTP requests
- `enable_nlp_processing`: Enable/disable NLP features
- `output_directory`: Output directory path

#### `ProcessingResult`
Data class for individual processing results.

**Attributes:**
- `processing_status`: Success/failed/skipped
- `metadata`: Extracted metadata
- `nlp_results`: NLP processing results
- `validation_errors`: Validation error messages

## 🤝 **Contributing**

### **Adding New Features**
1. Create feature branch
2. Implement functionality
3. Add tests
4. Update documentation
5. Submit pull request

### **Testing**
```bash
# Run all tests
python -m pytest tests/

# Run specific module tests
python test_json_validator.py
python test_metadata_extraction.py
```

## 📄 **License**

This project is provided as-is for educational and research purposes. Please ensure compliance with applicable laws and website terms of service.

---

**Happy Automating! 🚀🏥📚** 
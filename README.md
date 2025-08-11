# Health Authority Guideline Web Crawler & Parser

A comprehensive solution for collecting and parsing health authority guideline documents with advanced metadata extraction capabilities.

## 🎯 Project Overview

This project provides two main components:

1. **Web Crawler** - Collects PDF/HTML guideline links from health authority websites
2. **Document Parser** - Extracts structured metadata from collected guideline documents

### Supported Health Authorities

- **CDSCO** (Central Drugs Standard Control Organization) - India
- **FDA** (Food and Drug Administration) - United States  
- **EMA** (European Medicines Agency) - European Union

## ✨ Features

### Web Crawler
- **Modular Design**: Easy to extend with new health authority websites
- **Smart Parsing**: Intelligent detection of PDF and HTML guideline documents
- **Duplicate Prevention**: Automatic removal of duplicate URLs
- **Respectful Crawling**: Built-in delays and proper user agents
- **Comprehensive Output**: JSON format with title, URL, file type, and source

### Document Parser
- **Multi-format Support**: PDF, HTML, and Word documents
- **Advanced NLP**: Uses spaCy and Transformers for intelligent text processing
- **Metadata Extraction**: Comprehensive metadata including health domains, risk levels, and compliance requirements
- **Batch Processing**: Process multiple documents simultaneously
- **Multiple Export Formats**: JSON, CSV, and Excel output

## 📋 Requirements

- Python 3.7+
- Internet connection
- Required packages (see `requirements.txt`)

### Key Dependencies
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `pdfplumber` & `PyMuPDF` - PDF parsing
- `spacy` - Natural language processing
- `transformers` - Advanced NLP models
- `nltk` - Basic NLP functionality

## 🚀 Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy model** (optional but recommended):
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Verify installation**:
   ```bash
   python test_crawler.py
   python test_metadata_extraction.py
   ```

## 💻 Usage

### Web Crawler

#### Basic Crawler
```bash
python health_guideline_crawler.py
```

#### Enhanced Crawler (Recommended)
```bash
python enhanced_crawler.py
```

### Document Parser

#### Parse Local Files
```python
from health_guideline_parser import HealthGuidelineParser

parser = HealthGuidelineParser()

# Parse a PDF file
metadata = parser.extract_health_guideline_metadata("guideline.pdf")

# Parse an HTML file
metadata = parser.extract_health_guideline_metadata("guideline.html")

# Parse a Word document
metadata = parser.extract_health_guideline_metadata("guideline.docx")
```

#### Parse from URLs
```python
# Parse directly from URL
metadata = parser.parse_health_guideline_url("https://example.com/guideline.pdf")
```

#### Batch Processing
```python
# Process multiple files
file_paths = ["guideline1.pdf", "guideline2.html", "guideline3.docx"]
results = parser.batch_parse_guidelines(file_paths)

# Export results
parser.export_metadata(results, "output.json", "json")
parser.export_metadata(results, "output.csv", "csv")
parser.export_metadata(results, "output.xlsx", "excel")
```

## 📊 Output Format

### Web Crawler Output
```json
[
  {
    "title": "Clinical Trial Guidelines",
    "url": "https://example.com/guidelines.pdf",
    "file_type": "PDF",
    "source": "FDA"
  }
]
```

### Document Parser Output
```json
{
  "title": "Clinical Trial Guidelines for Drug Development",
  "country": "United States",
  "agency": "FDA",
  "product_type": "drug",
  "summary": "Comprehensive guidelines for conducting clinical trials...",
  "topics": ["clinical trials", "drug development", "safety"],
  "health_domains": ["clinical_trials", "drug_development"],
  "guideline_type": "Clinical Trial Guideline",
  "target_audience": ["researchers", "manufacturers"],
  "implementation_date": "To be determined",
  "version": "Current version",
  "regulatory_status": "Final/Approved",
  "risk_level": "Medium",
  "compliance_requirements": ["documentation", "monitoring"]
}
```

## 🔧 Configuration

### Parser Configuration
Modify `config.py` to customize:
- Request delays and timeouts
- File type detection patterns
- Content filtering keywords
- Output file naming
- Logging levels

### NLP Configuration
The parser automatically detects available NLP components:
- **spaCy**: Primary NLP engine for text processing
- **Transformers**: Advanced summarization capabilities
- **NLTK**: Fallback NLP functionality

## 🧪 Testing

### Web Crawler Tests
```bash
python test_crawler.py
```

### Metadata Extraction Tests
```bash
python test_metadata_extraction.py
```

### Example Usage
```bash
python example_usage.py
```

## 📁 Project Structure

```
artixio_daman/
├── health_guideline_crawler.py    # Basic web crawler
├── enhanced_crawler.py            # Advanced web crawler
├── guideline_parser.py            # Base document parser
├── health_guideline_parser.py     # Specialized health guideline parser
├── test_crawler.py                # Web crawler tests
├── test_metadata_extraction.py    # Parser tests
├── example_usage.py               # Usage examples
├── config.py                      # Configuration settings
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── sample_output.json             # Sample crawler output
```

## 🔍 Metadata Extraction Details

### Supported Document Types
- **PDF**: Using pdfplumber and PyMuPDF
- **HTML**: Using BeautifulSoup
- **Word**: Using python-docx

### Extracted Metadata Fields

#### Basic Fields
- **Title**: Document title
- **Country**: Inferred from domain or content
- **Agency**: Health authority (FDA, EMA, CDSCO, etc.)
- **Product Type**: Drug, biologic, device, etc.
- **Summary**: 100-300 word summary using NLP
- **Topics**: List of section headers or inferred topics

#### Enhanced Fields
- **Health Domains**: Clinical trials, manufacturing, regulatory, etc.
- **Guideline Type**: Classification based on content
- **Target Audience**: Researchers, manufacturers, regulators, etc.
- **Risk Level**: High, medium, or low risk assessment
- **Compliance Requirements**: Documentation, monitoring, training, etc.
- **Regulatory Status**: Draft, final, superseded, etc.

### NLP Capabilities
- **Text Summarization**: Using BART and spaCy
- **Topic Extraction**: From section headers and content
- **Content Classification**: Health domain and guideline type
- **Risk Assessment**: Based on keyword analysis
- **Audience Identification**: Target stakeholder detection

## 🚨 Important Notes

### Legal Considerations
- Ensure compliance with website terms of service
- Check robots.txt files before crawling
- Use responsibly and ethically

### Rate Limiting
- Built-in delays between requests
- Respectful crawling practices
- Configurable timing parameters

### Error Handling
- Graceful failure handling
- Comprehensive logging
- Fallback mechanisms for missing components

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **NLP Model Issues**: Download spaCy English model if needed
3. **PDF Parsing Errors**: Check if pdfplumber/PyMuPDF are installed
4. **Memory Issues**: Large documents may require more RAM
5. **Network Timeouts**: Adjust timeout values in configuration

### Debug Mode
Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

### Adding New Health Authorities
1. Create a new crawler class inheriting from `HealthAuthorityCrawler`
2. Implement the `crawl()` method
3. Add the crawler to the manager class
4. Update tests and documentation

### Extending Parser Functionality
1. Inherit from `HealthGuidelineParser`
2. Override specific methods for your needs
3. Add custom metadata fields
4. Implement domain-specific extraction logic

## 📄 License

This project is provided as-is for educational and research purposes. Please ensure compliance with applicable laws and website terms of service.

## 🔮 Future Enhancements

### Planned Features
- Support for more health authority websites
- Advanced content analysis and categorization
- Database storage and querying capabilities
- Web interface for results visualization
- Scheduled crawling and monitoring
- Machine learning-based content classification

### Potential Improvements
- Multi-language support
- Advanced document structure analysis
- Integration with regulatory databases
- Automated compliance checking
- Real-time guideline updates

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review test outputs
3. Examine log files for error details
4. Verify all dependencies are installed

---

**Happy Crawling and Parsing! 🕷️📚🔍** 
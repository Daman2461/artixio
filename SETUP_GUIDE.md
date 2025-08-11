# 🚀 **Health Guideline Automation Pipeline - Setup Guide**

## 🎯 **What This System Does**

This is a **complete automation pipeline** that:
1. **Crawls health authority websites** (CDSCO, FDA, EMA) to find guideline documents
2. **Downloads PDF/HTML documents** automatically
3. **Extracts metadata** using AI-powered parsing
4. **Generates summaries** and **identifies topics** using NLP
5. **Outputs structured JSON** with validation

## 📦 **What's Included**

- **Web Crawler** - Collects guideline links from health authority websites
- **Document Parser** - Extracts metadata from PDF, HTML, and Word documents
- **NLP Pipeline** - AI-powered summary and topic extraction
- **JSON Validator** - Ensures data quality and outputs structured format
- **Automation Pipeline** - Orchestrates the entire workflow
- **Configuration System** - Easy setup for different use cases

## 🛠️ **Installation Steps**

### **Step 1: Extract the Zip File**
```bash
# Extract to a folder of your choice
# Example: C:\Users\YourName\health_guideline_pipeline
```

### **Step 2: Open Command Prompt/PowerShell**
- Press `Win + R`, type `cmd` or `powershell`, press Enter
- Navigate to the extracted folder:
```bash
cd C:\Users\YourName\health_guideline_pipeline
```

### **Step 3: Create Virtual Environment (Recommended)**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### **Step 4: Install Dependencies**
```bash
# Install all required packages
pip install -r requirements.txt

# This will install:
# - requests, beautifulsoup4 (web crawling)
# - pdfplumber, PyMuPDF (PDF parsing)
# - spacy, transformers (NLP processing)
# - python-docx (Word document parsing)
# - And many more...
```

### **Step 5: Download spaCy Model**
```bash
# Download English language model for NLP
python -m spacy download en_core_web_sm
```

## 🚀 **Quick Start - Run the Pipeline**

### **Option 1: Quick Demo (Recommended for First Run)**
```bash
# Run with quick demo configuration
python run_pipeline.py --config quick_demo
```

### **Option 2: Process Local Files Only**
```bash
# If you have PDF/HTML files to process
python run_pipeline.py --config development --local-files file1.pdf file2.html
```

### **Option 3: Show Available Options**
```bash
# See all available configurations
python run_pipeline.py --list-configs

# Get help
python run_pipeline.py --help
```

## ⚙️ **Configuration Options**

### **Quick Demo** (Default)
- Fast processing for demonstrations
- Good for testing the system

### **Development**
- Detailed logging for debugging
- All features enabled

### **Production**
- Robust processing with proper rate limiting
- Best for real-world use

### **Research**
- Comprehensive analysis with all features
- Detailed reporting

## 📁 **What Happens When You Run It**

1. **Phase 1**: Crawls health authority websites (CDSCO, FDA, EMA)
2. **Phase 2**: Downloads guideline documents
3. **Phase 3**: Extracts metadata from documents
4. **Phase 4**: Generates AI-powered summaries and topics
5. **Phase 5**: Creates validated JSON output

## 📊 **Output Files**

After running, you'll find these files in the output directory:
- `guideline_0001_cdsco.json` - Individual guideline data
- `batch_guidelines_summary.json` - Summary of all guidelines
- `pipeline_summary_report.json` - Complete pipeline report
- `pipeline_results.json` - Overall results

## 🔧 **Troubleshooting**

### **Common Issues**

1. **"Module not found" errors**
   - Make sure you're in the virtual environment
   - Run `pip install -r requirements.txt` again

2. **spaCy model not found**
   - Run `python -m spacy download en_core_web_sm`

3. **Memory issues with large files**
   - Use `--config development` (smaller file limits)
   - Process files in smaller batches

4. **Network timeouts**
   - Use `--config production` (longer timeouts)
   - Check your internet connection

### **Getting Help**
```bash
# Show all available options
python run_pipeline.py --help

# List configurations
python run_pipeline.py --list-configs

# Run with debug logging
python run_pipeline.py --config development
```

## 📚 **Advanced Usage**

### **Custom Configuration**
```bash
# Custom settings
python run_pipeline.py --custom --max-downloads 5 --delay 1.0
```

### **Skip Crawling (Use Local Files)**
```bash
# Process only local files
python run_pipeline.py --config development --local-files *.pdf
```

### **Programmatic Usage**
```python
from automation_pipeline import HealthGuidelineAutomationPipeline
from pipeline_config import PipelineConfigPresets

# Use preset configuration
config = PipelineConfigPresets.research()
pipeline = HealthGuidelineAutomationPipeline(config)

# Run pipeline
results = pipeline.run_pipeline()
```

## 🎯 **Example Use Cases**

1. **Research**: Analyze health guidelines from multiple authorities
2. **Compliance**: Extract regulatory requirements automatically
3. **Documentation**: Generate summaries for large document collections
4. **Analysis**: Identify trends across different health authorities

## 🔮 **What You Can Customize**

- **Add new health authorities** by extending the crawler
- **Modify parsing rules** for different document types
- **Adjust NLP processing** parameters
- **Change output formats** (JSON, CSV, Excel)
- **Add custom validation rules**

## 📞 **Need Help?**

If you encounter issues:
1. Check the error messages in the console
2. Look at the log files in the output directory
3. Try running with `--config development` for detailed logging
4. Check that all dependencies are installed correctly

## 🎉 **You're Ready!**

The system is designed to be **easy to use** and **highly customizable**. Start with the quick demo to see it in action, then explore the different configurations for your specific needs.

**Happy Automating! 🚀🏥📚** 
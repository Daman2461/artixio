#!/usr/bin/env python3
"""
Example Usage of Health Guideline Parser

This script demonstrates how to use the HealthGuidelineParser to extract metadata
from various types of health authority guideline documents.
"""

import os
import json
from health_guideline_parser import HealthGuidelineParser

def example_parse_local_files():
    """Example: Parse local guideline files."""
    print("=" * 60)
    print("EXAMPLE: Parsing Local Guideline Files")
    print("=" * 60)
    
    parser = HealthGuidelineParser()
    
    # Example file paths (replace with actual files)
    example_files = [
        # "path/to/guideline1.pdf",
        # "path/to/guideline2.html",
        # "path/to/guideline3.docx"
    ]
    
    if example_files and all(os.path.exists(f) for f in example_files):
        print(f"Parsing {len(example_files)} local files...")
        
        # Parse each file
        for file_path in example_files:
            try:
                metadata = parser.extract_health_guideline_metadata(file_path)
                print(f"\n✅ Successfully parsed: {os.path.basename(file_path)}")
                print(f"   Title: {metadata['title'][:80]}...")
                print(f"   Agency: {metadata['agency']}")
                print(f"   Product Type: {metadata['product_type']}")
                print(f"   Health Domains: {', '.join(metadata['health_domains'][:3])}")
                
            except Exception as e:
                print(f"❌ Error parsing {file_path}: {e}")
    else:
        print("No example files found. Please add actual file paths to test local parsing.")
        print("Example:")
        print("example_files = ['guideline1.pdf', 'guideline2.html']")

def example_parse_urls():
    """Example: Parse guidelines from URLs."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Parsing Guidelines from URLs")
    print("=" * 60)
    
    parser = HealthGuidelineParser()
    
    # Example URLs (these are real health authority URLs)
    example_urls = [
        "https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs",
        "https://www.ema.europa.eu/en/documents/guideline",
        "https://cdsco.gov.in/opencms/opencms/en/Guidelines/"
    ]
    
    print(f"Attempting to parse {len(example_urls)} URLs...")
    
    for url in example_urls:
        try:
            print(f"\n🔍 Parsing: {url}")
            metadata = parser.parse_health_guideline_url(url)
            
            print(f"   ✅ Success!")
            print(f"   Title: {metadata['title'][:80]}...")
            print(f"   Country: {metadata['country']}")
            print(f"   Agency: {metadata['agency']}")
            print(f"   Guideline Type: {metadata['guideline_type']}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")

def example_batch_processing():
    """Example: Batch processing of multiple guidelines."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Batch Processing")
    print("=" * 60)
    
    parser = HealthGuidelineParser()
    
    # Example: Process multiple files
    example_files = [
        # "guidelines/ema_guideline1.pdf",
        # "guidelines/fda_guideline1.html",
        # "guidelines/cdsco_guideline1.pdf"
    ]
    
    if example_files and all(os.path.exists(f) for f in example_files):
        print(f"Batch processing {len(example_files)} files...")
        
        # Process all files
        results = parser.batch_parse_guidelines(example_files)
        
        print(f"\n📊 Batch Processing Results:")
        print(f"   Total files: {len(example_files)}")
        print(f"   Successfully parsed: {len([r for r in results if not r.get('error', False)])}")
        print(f"   Failed: {len([r for r in results if r.get('error', False)])}")
        
        # Export results
        output_file = "batch_parsing_results.json"
        parser.export_metadata(results, output_file, 'json')
        print(f"   Results exported to: {output_file}")
        
    else:
        print("No example files found for batch processing.")
        print("Add actual file paths to test batch processing.")

def example_metadata_analysis():
    """Example: Analyze extracted metadata."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Metadata Analysis")
    print("=" * 60)
    
    # Sample metadata for analysis (replace with actual parsed data)
    sample_metadata = [
        {
            "title": "Clinical Trial Guidelines for Drug Development",
            "country": "United States",
            "agency": "FDA",
            "product_type": "drug",
            "health_domains": ["clinical_trials", "drug_development"],
            "guideline_type": "Clinical Trial Guideline",
            "risk_level": "Medium"
        },
        {
            "title": "Quality Assurance Guidelines for Manufacturing",
            "country": "European Union",
            "agency": "EMA",
            "product_type": "manufacturing",
            "health_domains": ["manufacturing", "quality_assurance"],
            "guideline_type": "Quality Assurance Guideline",
            "risk_level": "High"
        }
    ]
    
    print("Analyzing sample metadata...")
    
    # Count by agency
    agency_counts = {}
    for metadata in sample_metadata:
        agency = metadata.get('agency', 'Unknown')
        agency_counts[agency] = agency_counts.get(agency, 0) + 1
    
    print(f"\n📈 Agency Distribution:")
    for agency, count in agency_counts.items():
        print(f"   {agency}: {count}")
    
    # Count by product type
    product_counts = {}
    for metadata in sample_metadata:
        product_type = metadata.get('product_type', 'Unknown')
        product_counts[product_type] = product_counts.get(product_type, 0) + 1
    
    print(f"\n🏭 Product Type Distribution:")
    for product_type, count in product_counts.items():
        print(f"   {product_type}: {count}")
    
    # Count by risk level
    risk_counts = {}
    for metadata in sample_metadata:
        risk_level = metadata.get('risk_level', 'Unknown')
        risk_counts[risk_level] = risk_counts.get(risk_level, 0) + 1
    
    print(f"\n⚠️ Risk Level Distribution:")
    for risk_level, count in risk_counts.items():
        print(f"   {risk_level}: {count}")

def example_export_formats():
    """Example: Export metadata in different formats."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Export Formats")
    print("=" * 60)
    
    parser = HealthGuidelineParser()
    
    # Sample metadata
    sample_metadata = [
        {
            "title": "Sample Guideline 1",
            "country": "United States",
            "agency": "FDA",
            "product_type": "drug",
            "summary": "This is a sample guideline for demonstration purposes.",
            "topics": ["clinical trials", "drug development", "safety"],
            "health_domains": ["clinical_trials"],
            "guideline_type": "Clinical Trial Guideline",
            "target_audience": ["researchers", "manufacturers"],
            "regulatory_status": "Final/Approved",
            "risk_level": "Medium",
            "compliance_requirements": ["documentation", "monitoring"]
        }
    ]
    
    print("Exporting sample metadata in different formats...")
    
    # Export as JSON
    json_file = "sample_metadata.json"
    parser.export_metadata(sample_metadata, json_file, 'json')
    print(f"   ✅ JSON: {json_file}")
    
    # Export as CSV
    csv_file = "sample_metadata.csv"
    parser.export_metadata(sample_metadata, csv_file, 'csv')
    print(f"   ✅ CSV: {csv_file}")
    
    # Try to export as Excel (requires pandas)
    try:
        excel_file = "sample_metadata.xlsx"
        parser.export_metadata(sample_metadata, excel_file, 'excel')
        print(f"   ✅ Excel: {excel_file}")
    except Exception as e:
        print(f"   ❌ Excel export failed: {e}")

def example_custom_parsing():
    """Example: Custom parsing with specific requirements."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Custom Parsing")
    print("=" * 60)
    
    parser = HealthGuidelineParser()
    
    # Example: Parse a specific type of guideline
    print("Custom parsing example:")
    print("1. Focus on clinical trial guidelines")
    print("2. Extract specific compliance requirements")
    print("3. Identify risk factors")
    
    # This would be used with actual files
    print("\nTo implement custom parsing:")
    print("1. Create custom parser class inheriting from HealthGuidelineParser")
    print("2. Override specific methods for your needs")
    print("3. Add custom metadata fields")
    print("4. Implement domain-specific extraction logic")

def main():
    """Run all examples."""
    print("🏥 HEALTH GUIDELINE PARSER - EXAMPLE USAGE")
    print("=" * 80)
    
    # Run examples
    example_parse_local_files()
    example_parse_urls()
    example_batch_processing()
    example_metadata_analysis()
    example_export_formats()
    example_custom_parsing()
    
    print("\n" + "=" * 80)
    print("🎉 All examples completed!")
    print("\nNext steps:")
    print("1. Install required dependencies: pip install -r requirements.txt")
    print("2. Add your actual guideline files")
    print("3. Modify the examples to use your data")
    print("4. Run the parser on your documents")
    print("\nFor more information, see the README.md file.")

if __name__ == "__main__":
    main() 
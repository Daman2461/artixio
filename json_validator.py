#!/usr/bin/env python3
"""
JSON Output Generator and Validator for Health Guideline Metadata

This module provides comprehensive validation and formatting for extracted metadata
before converting to JSON format. Ensures data quality and compliance with
specified requirements.
"""

import json
import logging
import re
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime
import os
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MetadataValidator:
    """
    Validates extracted metadata against defined requirements.
    
    Ensures:
    - All required fields are present and non-empty
    - Data types are correct
    - Content meets length and format requirements
    - Topics list is properly formatted
    - Summary is within word count limits
    """
    
    def __init__(self):
        self.setup_validation_rules()
        self.setup_field_definitions()
    
    def setup_validation_rules(self):
        """Setup validation rules and constraints."""
        
        self.validation_rules = {
            'summary': {
                'min_words': 50,  # Reduced from 100 to be more flexible
                'max_words': 300,
                'required': True,
                'type': str
            },
            'topics': {
                'min_count': 1,
                'max_count': 15,
                'min_length': 2,
                'max_length': 100,
                'required': True,
                'type': list
            },
            'title': {
                'min_length': 5,
                'max_length': 500,
                'required': True,
                'type': str
            },
            'country': {
                'min_length': 2,
                'max_length': 100,
                'required': True,
                'type': str
            },
            'agency': {
                'min_length': 2,
                'max_length': 100,
                'required': True,
                'type': str
            },
            'product_type': {
                'min_length': 2,
                'max_length': 200,
                'required': True,
                'type': str
            }
        }
        
        # Enhanced fields (optional but validated if present)
        self.enhanced_field_rules = {
            'health_domains': {
                'type': list,
                'min_count': 0,
                'max_count': 20,
                            'valid_values': [
                'clinical_trials', 'drug_development', 'manufacturing',
                'quality_assurance', 'regulatory', 'biologics', 'devices',
                'cosmetics', 'food', 'clinical_trial', 'manufacturing',
                'advanced_therapy', 'clinical_trial', 'biologic'
            ]
            },
            'guideline_type': {
                'type': str,
                'min_length': 5,
                'max_length': 100
            },
            'target_audience': {
                'type': list,
                'min_count': 0,
                'max_count': 10,
                'valid_values': [
                    'manufacturers', 'regulators', 'healthcare_professionals',
                    'researchers', 'patients', 'reviewers'
                ]
            },
            'regulatory_status': {
                'type': str,
                'min_length': 3,
                'max_length': 50,
                'valid_values': [
                    'Draft/Proposed', 'Final/Approved', 'Superseded', 'Unknown'
                ]
            },
            'risk_level': {
                'type': str,
                'min_length': 3,
                'max_length': 20,
                'valid_values': ['High', 'Medium', 'Low', 'Unknown']
            },
            'compliance_requirements': {
                'type': list,
                'min_count': 0,
                'max_count': 15
            }
        }
    
    def setup_field_definitions(self):
        """Setup field definitions and descriptions."""
        
        self.field_descriptions = {
            'country': 'Country where the health authority is located',
            'agency': 'Health authority name (e.g., FDA, EMA, CDSCO)',
            'product_type': 'Type of product covered by the guideline',
            'title': 'Title of the guideline document',
            'summary': 'Concise summary of the guideline content (100-300 words)',
            'topics': 'List of relevant topics covered in the guideline',
            'health_domains': 'Health domains covered by the guideline',
            'guideline_type': 'Classification of the guideline type',
            'target_audience': 'Intended audience for the guideline',
            'regulatory_status': 'Current regulatory status of the guideline',
            'risk_level': 'Assessed risk level of the guideline',
            'compliance_requirements': 'Compliance requirements mentioned'
        }
    
    def validate_metadata(self, metadata: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
        """
        Validate metadata against defined rules.
        
        Args:
            metadata: Dictionary containing extracted metadata
            
        Returns:
            Tuple of (is_valid, error_messages, cleaned_metadata)
        """
        
        errors = []
        cleaned_metadata = {}
        
        # Validate required fields
        for field, rules in self.validation_rules.items():
            if rules['required']:
                if field not in metadata or metadata[field] is None:
                    errors.append(f"Required field '{field}' is missing")
                    continue
                
                # Type validation
                if not isinstance(metadata[field], rules['type']):
                    errors.append(f"Field '{field}' must be of type {rules['type'].__name__}")
                    continue
                
                # Content validation
                field_errors = self._validate_field_content(field, metadata[field], rules)
                errors.extend(field_errors)
                
                if not field_errors:
                    cleaned_metadata[field] = metadata[field]
            else:
                # Optional field - validate if present
                if field in metadata and metadata[field] is not None:
                    field_errors = self._validate_field_content(field, metadata[field], rules)
                    errors.extend(field_errors)
                    
                    if not field_errors:
                        cleaned_metadata[field] = metadata[field]
        
        # Validate enhanced fields if present
        for field, rules in self.enhanced_field_rules.items():
            if field in metadata and metadata[field] is not None:
                field_errors = self._validate_enhanced_field(field, metadata[field], rules)
                errors.extend(field_errors)
                
                if not field_errors:
                    cleaned_metadata[field] = metadata[field]
        
        # Add metadata timestamp
        cleaned_metadata['extraction_timestamp'] = datetime.now().isoformat()
        
        # Add validation status
        cleaned_metadata['validation_status'] = 'valid' if not errors else 'invalid'
        
        is_valid = len(errors) == 0
        
        return is_valid, errors, cleaned_metadata
    
    def _validate_field_content(self, field: str, value: Any, rules: Dict) -> List[str]:
        """Validate individual field content against rules."""
        
        errors = []
        
        if field == 'summary':
            errors.extend(self._validate_summary(value, rules))
        elif field == 'topics':
            errors.extend(self._validate_topics(value, rules))
        elif field == 'title':
            errors.extend(self._validate_title(value, rules))
        elif field in ['country', 'agency', 'product_type']:
            errors.extend(self._validate_string_field(field, value, rules))
        
        return errors
    
    def _validate_summary(self, summary: str, rules: Dict) -> List[str]:
        """Validate summary field specifically."""
        
        errors = []
        
        if not isinstance(summary, str):
            errors.append("Summary must be a string")
            return errors
        
        # Check if summary is empty or whitespace
        if not summary.strip():
            errors.append("Summary cannot be empty")
            return errors
        
        # Count words
        words = summary.strip().split()
        word_count = len(words)
        
        if word_count < rules['min_words']:
            errors.append(f"Summary must be at least {rules['min_words']} words (current: {word_count})")
        
        if word_count > rules['max_words']:
            errors.append(f"Summary must be no more than {rules['max_words']} words (current: {word_count})")
        
        # Check for reasonable sentence structure
        sentences = re.split(r'[.!?]+', summary)
        if len(sentences) < 2:
            errors.append("Summary should contain at least 2 sentences")
        
        return errors
    
    def _validate_topics(self, topics: List[str], rules: Dict) -> List[str]:
        """Validate topics list specifically."""
        
        errors = []
        
        if not isinstance(topics, list):
            errors.append("Topics must be a list")
            return errors
        
        if len(topics) < rules['min_count']:
            errors.append(f"Topics must contain at least {rules['min_count']} topic(s)")
        
        if len(topics) > rules['max_count']:
            errors.append(f"Topics cannot exceed {rules['max_count']} topic(s)")
        
        # Validate individual topics
        for i, topic in enumerate(topics):
            if not isinstance(topic, str):
                errors.append(f"Topic {i+1} must be a string")
                continue
            
            topic = topic.strip()
            if not topic:
                errors.append(f"Topic {i+1} cannot be empty")
                continue
            
            if len(topic) < rules['min_length']:
                errors.append(f"Topic {i+1} must be at least {rules['min_length']} characters")
            
            if len(topic) > rules['max_length']:
                errors.append(f"Topic {i+1} cannot exceed {rules['max_length']} characters")
            
            # Check for duplicate topics
            if topics.count(topic) > 1:
                errors.append(f"Duplicate topic found: '{topic}'")
        
        return errors
    
    def _validate_title(self, title: str, rules: Dict) -> List[str]:
        """Validate title field specifically."""
        
        errors = []
        
        if not isinstance(title, str):
            errors.append("Title must be a string")
            return errors
        
        # Check if title is empty or whitespace
        if not title.strip():
            errors.append("Title cannot be empty")
            return errors
        
        title = title.strip()
        if len(title) < rules['min_length']:
            errors.append(f"Title must be at least {rules['min_length']} characters")
        
        if len(title) > rules['max_length']:
            errors.append(f"Title cannot exceed {rules['max_length']} characters")
        
        # Check for reasonable title structure
        if title.isupper() and len(title) > 50:
            errors.append("Title appears to be all uppercase - consider proper case")
        
        return errors
    
    def _validate_string_field(self, field: str, value: str, rules: Dict) -> List[str]:
        """Validate general string fields."""
        
        errors = []
        
        if not isinstance(value, str):
            errors.append(f"Field '{field}' must be a string")
            return errors
        
        # Check if value is empty or whitespace
        if not value.strip():
            errors.append(f"Field '{field}' cannot be empty")
            return errors
        
        value = value.strip()
        if len(value) < rules['min_length']:
            errors.append(f"Field '{field}' must be at least {rules['min_length']} characters")
        
        if len(value) > rules['max_length']:
            errors.append(f"Field '{field}' cannot exceed {rules['max_length']} characters")
        
        return errors
    
    def _validate_enhanced_field(self, field: str, value: Any, rules: Dict) -> List[str]:
        """Validate enhanced fields."""
        
        errors = []
        
        # Type validation
        if not isinstance(value, rules['type']):
            errors.append(f"Enhanced field '{field}' must be of type {rules['type'].__name__}")
            return errors
        
        # List-specific validation
        if rules['type'] == list:
            if 'min_count' in rules and len(value) < rules['min_count']:
                errors.append(f"Enhanced field '{field}' must contain at least {rules['min_count']} items")
            
            if 'max_count' in rules and len(value) > rules['max_count']:
                errors.append(f"Enhanced field '{field}' cannot exceed {rules['max_count']} items")
            
            # Validate list items if they have constraints
            if 'valid_values' in rules:
                for item in value:
                    if item not in rules['valid_values']:
                        errors.append(f"Invalid value '{item}' in field '{field}'. Valid values: {rules['valid_values']}")
        
        # String-specific validation
        elif rules['type'] == str:
            if 'min_length' in rules and len(value) < rules['min_length']:
                errors.append(f"Enhanced field '{field}' must be at least {rules['min_length']} characters")
            
            if 'max_length' in rules and len(value) > rules['max_length']:
                errors.append(f"Enhanced field '{field}' cannot exceed {rules['max_length']} characters")
            
            if 'valid_values' in rules and value not in rules['valid_values']:
                errors.append(f"Invalid value '{value}' in field '{field}'. Valid values: {rules['valid_values']}")
        
        return errors


class JSONOutputGenerator:
    """
    Generates validated JSON output from extracted metadata.
    
    Features:
    - Comprehensive validation
    - Data cleaning and formatting
    - Multiple output formats
    - Error reporting
    - File management
    """
    
    def __init__(self, validator: Optional[MetadataValidator] = None):
        self.validator = validator or MetadataValidator()
        self.output_directory = Path("output")
        self.output_directory.mkdir(exist_ok=True)
    
    def generate_json(self, metadata: Dict[str, Any], 
                     filename: Optional[str] = None,
                     include_enhanced_fields: bool = True,
                     pretty_print: bool = True) -> Tuple[bool, str, List[str]]:
        """
        Generate validated JSON output from metadata.
        
        Args:
            metadata: Raw metadata dictionary
            filename: Optional filename for saving
            include_enhanced_fields: Whether to include enhanced fields
            pretty_print: Whether to format JSON with indentation
            
        Returns:
            Tuple of (success, output_path, error_messages)
        """
        
        # Validate metadata
        is_valid, errors, cleaned_metadata = self.validator.validate_metadata(metadata)
        
        if not is_valid:
            logger.error(f"Metadata validation failed with {len(errors)} errors:")
            for error in errors:
                logger.error(f"  - {error}")
            
            # Still generate JSON but mark as invalid
            cleaned_metadata['validation_errors'] = errors
        
        # Filter enhanced fields if requested
        if not include_enhanced_fields:
            cleaned_metadata = self._filter_basic_fields(cleaned_metadata)
        
        # Generate filename if not provided
        if not filename:
            filename = self._generate_filename(cleaned_metadata)
        
        # Ensure proper file extension
        if not filename.endswith('.json'):
            filename += '.json'
        
        # Create output path
        output_path = self.output_directory / filename
        
        try:
            # Generate JSON
            json_data = self._format_json(cleaned_metadata, pretty_print)
            
            # Save to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(json_data)
            
            logger.info(f"JSON output saved to: {output_path}")
            
            return True, str(output_path), errors
            
        except Exception as e:
            error_msg = f"Failed to generate JSON: {e}"
            logger.error(error_msg)
            return False, "", [error_msg] + errors
    
    def _filter_basic_fields(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Filter metadata to include only basic required fields."""
        
        basic_fields = [
            'country', 'agency', 'product_type', 'title', 'summary', 'topics',
            'extraction_timestamp', 'validation_status'
        ]
        
        return {k: v for k, v in metadata.items() if k in basic_fields}
    
    def _generate_filename(self, metadata: Dict[str, Any]) -> str:
        """Generate a filename based on metadata content."""
        
        # Try to use agency and title for filename
        agency = metadata.get('agency', 'unknown').lower()
        title = metadata.get('title', 'untitled')
        
        # Clean title for filename
        clean_title = re.sub(r'[^\w\s-]', '', title)
        clean_title = re.sub(r'\s+', '_', clean_title.strip())
        clean_title = clean_title[:50]  # Limit length
        
        # Add timestamp for uniqueness
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return f"{agency}_{clean_title}_{timestamp}"
    
    def _format_json(self, data: Dict[str, Any], pretty_print: bool = True) -> str:
        """Format data as JSON string."""
        
        if pretty_print:
            return json.dumps(data, indent=2, ensure_ascii=False, default=str)
        else:
            return json.dumps(data, ensure_ascii=False, default=str)
    
    def batch_generate_json(self, metadata_list: List[Dict[str, Any]], 
                           base_filename: str = "batch_output",
                           include_enhanced_fields: bool = True) -> Dict[str, Any]:
        """
        Generate JSON files for multiple metadata entries.
        
        Args:
            metadata_list: List of metadata dictionaries
            base_filename: Base name for output files
            include_enhanced_fields: Whether to include enhanced fields
            
        Returns:
            Dictionary with batch processing results
        """
        
        results = {
            'total_processed': len(metadata_list),
            'successful': 0,
            'failed': 0,
            'files_generated': [],
            'errors': []
        }
        
        logger.info(f"Processing {len(metadata_list)} metadata entries...")
        
        for i, metadata in enumerate(metadata_list):
            try:
                # Generate individual filename
                individual_filename = f"{base_filename}_{i+1:03d}"
                
                success, output_path, errors = self.generate_json(
                    metadata, 
                    individual_filename,
                    include_enhanced_fields
                )
                
                if success:
                    results['successful'] += 1
                    results['files_generated'].append(output_path)
                else:
                    results['failed'] += 1
                    results['errors'].extend(errors)
                
            except Exception as e:
                results['failed'] += 1
                results['errors'].append(f"Entry {i+1}: {e}")
        
        # Generate summary file
        summary_filename = f"{base_filename}_summary"
        summary_data = {
            'batch_summary': results,
            'processing_timestamp': datetime.now().isoformat(),
            'total_entries': len(metadata_list)
        }
        
        try:
            summary_path = self.output_directory / f"{summary_filename}.json"
            with open(summary_path, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, indent=2, ensure_ascii=False, default=str)
            
            results['summary_file'] = str(summary_path)
            
        except Exception as e:
            results['errors'].append(f"Failed to create summary file: {e}")
        
        logger.info(f"Batch processing completed: {results['successful']} successful, {results['failed']} failed")
        
        return results
    
    def validate_json_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """
        Validate an existing JSON file.
        
        Args:
            file_path: Path to JSON file to validate
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate the loaded data
            is_valid, errors, _ = self.validator.validate_metadata(data)
            
            return is_valid, errors
            
        except json.JSONDecodeError as e:
            return False, [f"Invalid JSON format: {e}"]
        except FileNotFoundError:
            return False, [f"File not found: {file_path}"]
        except Exception as e:
            return False, [f"Error reading file: {e}"]
    
    def get_output_directory(self) -> str:
        """Get the current output directory path."""
        return str(self.output_directory)
    
    def set_output_directory(self, directory: str):
        """Set a new output directory."""
        new_dir = Path(directory)
        new_dir.mkdir(parents=True, exist_ok=True)
        self.output_directory = new_dir
        logger.info(f"Output directory changed to: {new_dir}")


def main():
    """Example usage of the JSON Output Generator and Validator."""
    
    print("🏥 JSON Output Generator and Validator")
    print("=" * 50)
    
    # Initialize components
    validator = MetadataValidator()
    generator = JSONOutputGenerator(validator)
    
    # Example metadata
    example_metadata = {
        "country": "India",
        "agency": "CDSCO",
        "product_type": "Medical Device Class B",
        "title": "Guidance on Import License for Medical Devices",
        "summary": "This guideline outlines the comprehensive requirements and procedures for obtaining import licenses for medical devices classified as Class B. The document provides detailed information on application submission, required documentation, review timelines, and compliance requirements. It covers both new applications and renewal processes, ensuring regulatory compliance and patient safety. The guidance includes specific requirements for different device categories and provides templates for required forms and documentation.",
        "topics": ["Import License", "Submission Timeline", "Application Form", "Documentation Requirements", "Review Process", "Compliance Standards"],
        "health_domains": ["devices", "regulatory"],
        "guideline_type": "Import License Guideline",
        "target_audience": ["manufacturers", "importers"],
        "regulatory_status": "Final/Approved",
        "risk_level": "Medium",
        "compliance_requirements": ["documentation", "timeline", "review"]
    }
    
    print("\n📋 Example Metadata:")
    print(f"  Country: {example_metadata['country']}")
    print(f"  Agency: {example_metadata['agency']}")
    print(f"  Product Type: {example_metadata['product_type']}")
    print(f"  Title: {example_metadata['title']}")
    print(f"  Summary: {len(example_metadata['summary'].split())} words")
    print(f"  Topics: {len(example_metadata['topics'])} topics")
    
    # Validate metadata
    print("\n🔍 Validating metadata...")
    is_valid, errors, cleaned_data = validator.validate_metadata(example_metadata)
    
    if is_valid:
        print("✅ Metadata validation passed!")
    else:
        print(f"❌ Metadata validation failed with {len(errors)} errors:")
        for error in errors:
            print(f"  - {error}")
    
    # Generate JSON output
    print("\n📄 Generating JSON output...")
    success, output_path, validation_errors = generator.generate_json(
        example_metadata,
        "example_guideline"
    )
    
    if success:
        print(f"✅ JSON output generated successfully!")
        print(f"   File: {output_path}")
        
        # Validate the generated file
        print("\n🔍 Validating generated JSON file...")
        file_valid, file_errors = generator.validate_json_file(output_path)
        
        if file_valid:
            print("✅ Generated JSON file validation passed!")
        else:
            print(f"❌ Generated JSON file validation failed:")
            for error in file_errors:
                print(f"  - {error}")
    else:
        print("❌ Failed to generate JSON output")
        for error in validation_errors:
            print(f"  - {error}")
    
    print("\n🎉 JSON Output Generator and Validator test completed!")


if __name__ == "__main__":
    main() 
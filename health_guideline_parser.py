#!/usr/bin/env python3
"""
Specialized Health Guideline Parser

A domain-specific parser for health authority guidelines with enhanced metadata extraction.
"""

import os
import re
import json
import logging
from typing import Dict, List, Optional, Union
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

# Import the base parser
from guideline_parser import GuidelineMetadataExtractor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HealthGuidelineParser(GuidelineMetadataExtractor):
    """Specialized parser for health authority guidelines."""
    
    def __init__(self):
        super().__init__()
        self.setup_health_domain_keywords()
        self.setup_guideline_sections()
    
    def setup_health_domain_keywords(self):
        """Setup health domain specific keywords."""
        self.health_domains = {
            'clinical_trials': [
                'clinical trial', 'clinical study', 'investigational', 'protocol',
                'patient recruitment', 'inclusion criteria', 'exclusion criteria',
                'primary endpoint', 'secondary endpoint', 'safety assessment'
            ],
            'drug_development': [
                'drug development', 'preclinical', 'toxicology', 'pharmacokinetics',
                'pharmacodynamics', 'dose finding', 'formulation', 'stability'
            ],
            'manufacturing': [
                'manufacturing', 'good manufacturing practice', 'GMP', 'quality control',
                'batch production', 'sterilization', 'packaging', 'storage conditions'
            ],
            'regulatory': [
                'regulatory', 'approval process', 'marketing authorization', 'licensing',
                'compliance', 'post-marketing', 'pharmacovigilance', 'risk management'
            ],
            'quality_assurance': [
                'quality assurance', 'quality control', 'validation', 'verification',
                'documentation', 'standard operating procedures', 'audit', 'inspection'
            ],
            'biologics': [
                'biologic', 'biological product', 'recombinant', 'monoclonal antibody',
                'cell therapy', 'gene therapy', 'vaccine', 'plasma derived'
            ],
            'medical_devices': [
                'medical device', 'implant', 'diagnostic', 'therapeutic device',
                'software as medical device', 'combination product'
            ]
        }
    
    def setup_guideline_sections(self):
        """Setup common guideline section patterns."""
        self.guideline_sections = [
            'introduction', 'scope', 'background', 'objective', 'purpose',
            'definitions', 'abbreviations', 'general principles', 'requirements',
            'procedures', 'methods', 'criteria', 'standards', 'specifications',
            'documentation', 'reporting', 'monitoring', 'evaluation',
            'conclusion', 'references', 'appendices', 'annex'
        ]
    
    def extract_health_guideline_metadata(self, file_path: str, url: str = None) -> Dict:
        """
        Extract specialized metadata for health guidelines.
        
        Args:
            file_path: Path to the guideline document
            url: Optional URL for additional context
            
        Returns:
            Enhanced metadata dictionary
        """
        # Get base metadata
        base_metadata = self.extract_metadata(file_path, url)
        
        # Enhance with health-specific information
        enhanced_metadata = self._enhance_health_metadata(base_metadata, file_path, url)
        
        return enhanced_metadata
    
    def _enhance_health_metadata(self, base_metadata: Dict, file_path: str, url: str = None) -> Dict:
        """Enhance base metadata with health-specific information."""
        enhanced = base_metadata.copy()
        
        # Extract additional health-specific fields
        enhanced.update({
            'health_domains': self._extract_health_domains(base_metadata.get('summary', '')),
            'guideline_type': self._classify_guideline_type(base_metadata),
            'target_audience': self._extract_target_audience(base_metadata),
            'implementation_date': self._extract_implementation_date(file_path, url),
            'version': self._extract_version_info(file_path, url),
            'regulatory_status': self._extract_regulatory_status(base_metadata),
            'risk_level': self._assess_risk_level(base_metadata),
            'compliance_requirements': self._extract_compliance_requirements(base_metadata)
        })
        
        return enhanced
    
    def _extract_health_domains(self, text: str) -> List[str]:
        """Extract health domains from text content."""
        if not text:
            return []
        
        text_lower = text.lower()
        detected_domains = []
        
        for domain, keywords in self.health_domains.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_domains.append(domain)
        
        return detected_domains
    
    def _classify_guideline_type(self, metadata: Dict) -> str:
        """Classify the type of guideline."""
        title_lower = metadata.get('title', '').lower()
        summary_lower = metadata.get('summary', '').lower()
        product_type = metadata.get('product_type', '').lower()
        
        # Check for specific guideline types
        if any(word in title_lower for word in ['clinical trial', 'study protocol']):
            return 'Clinical Trial Guideline'
        elif any(word in title_lower for word in ['manufacturing', 'production', 'GMP']):
            return 'Manufacturing Guideline'
        elif any(word in title_lower for word in ['quality', 'assurance', 'control']):
            return 'Quality Assurance Guideline'
        elif any(word in title_lower for word in ['regulatory', 'approval', 'licensing']):
            return 'Regulatory Guideline'
        elif any(word in title_lower for word in ['safety', 'pharmacovigilance']):
            return 'Safety Guideline'
        elif any(word in title_lower for word in ['biologic', 'biological']):
            return 'Biologics Guideline'
        elif any(word in title_lower for word in ['device', 'implant']):
            return 'Medical Device Guideline'
        else:
            return 'General Guideline'
    
    def _extract_target_audience(self, metadata: Dict) -> List[str]:
        """Extract target audience information."""
        audience = []
        text_lower = (metadata.get('title', '') + ' ' + metadata.get('summary', '')).lower()
        
        # Define audience patterns
        audience_patterns = {
            'manufacturers': ['manufacturer', 'industry', 'pharmaceutical company', 'sponsor'],
            'regulators': ['regulator', 'regulatory authority', 'health authority'],
            'healthcare_professionals': ['physician', 'doctor', 'nurse', 'pharmacist', 'healthcare provider'],
            'researchers': ['researcher', 'investigator', 'scientist', 'clinical trial'],
            'patients': ['patient', 'subject', 'participant', 'volunteer'],
            'reviewers': ['reviewer', 'assessor', 'evaluator', 'committee']
        }
        
        for audience_type, keywords in audience_patterns.items():
            if any(keyword in text_lower for keyword in keywords):
                audience.append(audience_type)
        
        return audience if audience else ['General']
    
    def _extract_implementation_date(self, file_path: str, url: str = None) -> str:
        """Extract implementation or effective date."""
        # This would require more sophisticated date extraction
        # For now, return a placeholder
        return "To be determined"
    
    def _extract_version_info(self, file_path: str, url: str = None) -> str:
        """Extract version information."""
        # This would require parsing document headers or metadata
        # For now, return a placeholder
        return "Current version"
    
    def _extract_regulatory_status(self, metadata: Dict) -> str:
        """Extract regulatory status information."""
        text_lower = (metadata.get('title', '') + ' ' + metadata.get('summary', '')).lower()
        
        if any(word in text_lower for word in ['draft', 'proposed', 'consultation']):
            return 'Draft/Proposed'
        elif any(word in text_lower for word in ['final', 'approved', 'effective']):
            return 'Final/Approved'
        elif any(word in text_lower for word in ['superseded', 'replaced', 'obsolete']):
            return 'Superseded'
        else:
            return 'Unknown'
    
    def _assess_risk_level(self, metadata: Dict) -> str:
        """Assess the risk level of the guideline."""
        text_lower = (metadata.get('title', '') + ' ' + metadata.get('summary', '')).lower()
        
        # High risk indicators
        high_risk_keywords = ['critical', 'high risk', 'serious', 'life-threatening', 'emergency']
        if any(keyword in text_lower for keyword in high_risk_keywords):
            return 'High'
        
        # Medium risk indicators
        medium_risk_keywords = ['moderate', 'medium risk', 'significant', 'important']
        if any(keyword in text_lower for keyword in medium_risk_keywords):
            return 'Medium'
        
        # Low risk indicators
        low_risk_keywords = ['low risk', 'minor', 'routine', 'standard']
        if any(keyword in text_lower for keyword in low_risk_keywords):
            return 'Low'
        
        return 'Unknown'
    
    def _extract_compliance_requirements(self, metadata: Dict) -> List[str]:
        """Extract compliance requirements."""
        requirements = []
        text_lower = (metadata.get('title', '') + ' ' + metadata.get('summary', '')).lower()
        
        # Define compliance patterns
        compliance_patterns = {
            'documentation': ['documentation', 'document', 'record', 'file'],
            'training': ['training', 'education', 'certification', 'qualification'],
            'monitoring': ['monitoring', 'surveillance', 'tracking', 'oversight'],
            'reporting': ['reporting', 'notification', 'disclosure', 'submission'],
            'audit': ['audit', 'inspection', 'review', 'assessment'],
            'timeline': ['timeline', 'deadline', 'schedule', 'timeframe']
        }
        
        for req_type, keywords in compliance_patterns.items():
            if any(keyword in text_lower for keyword in keywords):
                requirements.append(req_type)
        
        return requirements
    
    def parse_health_guideline_url(self, url: str) -> Dict:
        """
        Parse health guideline directly from URL.
        
        Args:
            url: URL to the guideline document
            
        Returns:
            Enhanced metadata dictionary
        """
        # Get base metadata from URL
        base_metadata = self.parse_url_content(url)
        
        # Enhance with health-specific information
        enhanced_metadata = self._enhance_health_metadata(base_metadata, None, url)
        
        return enhanced_metadata
    
    def batch_parse_guidelines(self, file_paths: List[str], urls: List[str] = None) -> List[Dict]:
        """
        Parse multiple guidelines in batch.
        
        Args:
            file_paths: List of file paths to parse
            urls: Optional list of corresponding URLs
            
        Returns:
            List of metadata dictionaries
        """
        results = []
        
        for i, file_path in enumerate(file_paths):
            try:
                url = urls[i] if urls and i < len(urls) else None
                metadata = self.extract_health_guideline_metadata(file_path, url)
                results.append(metadata)
                
                logger.info(f"Successfully parsed {file_path}")
                
            except Exception as e:
                logger.error(f"Error parsing {file_path}: {e}")
                # Add error metadata
                error_metadata = self._create_error_metadata(file_path, urls[i] if urls and i < len(urls) else None)
                results.append(error_metadata)
        
        return results
    
    def _create_error_metadata(self, file_path: str, url: str = None) -> Dict:
        """Create metadata for files that failed to parse."""
        return {
            'title': f'Error parsing {os.path.basename(file_path)}',
            'country': self._extract_country(url, '') if url else 'Unknown',
            'agency': self._extract_agency(url, '') if url else 'Unknown',
            'product_type': 'Unknown',
            'summary': f'Failed to extract metadata from {file_path}',
            'topics': [],
            'health_domains': [],
            'guideline_type': 'Unknown',
            'target_audience': ['Unknown'],
            'implementation_date': 'Unknown',
            'version': 'Unknown',
            'regulatory_status': 'Unknown',
            'risk_level': 'Unknown',
            'compliance_requirements': [],
            'error': True,
            'file_path': file_path
        }
    
    def export_metadata(self, metadata_list: List[Dict], output_file: str, format: str = 'json'):
        """
        Export metadata to various formats.
        
        Args:
            metadata_list: List of metadata dictionaries
            output_file: Output file path
            format: Output format ('json', 'csv', 'excel')
        """
        if format.lower() == 'json':
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(metadata_list, f, indent=2, ensure_ascii=False)
        
        elif format.lower() == 'csv':
            import csv
            if metadata_list:
                fieldnames = metadata_list[0].keys()
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(metadata_list)
        
        elif format.lower() == 'excel':
            try:
                import pandas as pd
                df = pd.DataFrame(metadata_list)
                df.to_excel(output_file, index=False)
            except ImportError:
                logger.error("pandas not available for Excel export")
                return
        
        logger.info(f"Metadata exported to {output_file} in {format} format")


def main():
    """Example usage of the HealthGuidelineParser."""
    parser = HealthGuidelineParser()
    
    print("Health Guideline Parser initialized successfully!")
    print("\nAvailable methods:")
    print("- extract_health_guideline_metadata(file_path, url)")
    print("- parse_health_guideline_url(url)")
    print("- batch_parse_guidelines(file_paths, urls)")
    print("- export_metadata(metadata_list, output_file, format)")
    
    print("\nExample usage:")
    print("metadata = parser.extract_health_guideline_metadata('guideline.pdf')")
    print("parser.export_metadata([metadata], 'output.json', 'json')")


if __name__ == "__main__":
    main() 
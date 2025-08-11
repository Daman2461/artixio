#!/usr/bin/env python3
"""
Configuration file for the Health Authority Guideline Web Crawler

Modify these settings to customize the crawler behavior.
"""

# Crawling Configuration
CRAWLING_CONFIG = {
    # Delay between requests (in seconds)
    'REQUEST_DELAY': 2,
    
    # Delay between different websites (in seconds)
    'SITE_DELAY': 3,
    
    # Request timeout (in seconds)
    'REQUEST_TIMEOUT': 30,
    
    # Maximum retries for failed requests
    'MAX_RETRIES': 3,
    
    # User agent string
    'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Health Authority URLs
HEALTH_AUTHORITIES = {
    'CDSCO': {
        'name': 'Central Drugs Standard Control Organization',
        'country': 'India',
        'base_url': 'https://cdsco.gov.in/opencms/opencms/en/Guidelines/',
        'related_pages': [
            'https://cdsco.gov.in/opencms/opencms/en/Notices/',
            'https://cdsco.gov.in/opencms/opencms/en/Regulations/',
            'https://cdsco.gov.in/opencms/opencms/en/Publications/'
        ]
    },
    
    'FDA': {
        'name': 'Food and Drug Administration',
        'country': 'United States',
        'base_url': 'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs',
        'related_pages': [
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs/clinical-pharmacology',
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs/clinical-trials',
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs/chemistry-manufacturing-controls'
        ]
    },
    
    'EMA': {
        'name': 'European Medicines Agency',
        'country': 'European Union',
        'base_url': 'https://www.ema.europa.eu/en/documents/guideline',
        'related_pages': [
            'https://www.ema.europa.eu/en/documents/scientific-guideline',
            'https://www.ema.europa.eu/en/documents/regulatory-procedural-guideline',
            'https://www.ema.europa.eu/en/documents/quality-guideline'
        ]
    }
}

# File Type Detection
FILE_TYPE_PATTERNS = {
    'PDF': [
        '.pdf',
        'pdf',
        'application/pdf'
    ],
    'HTML': [
        '.html',
        '.htm',
        'html'
    ]
}

# Guideline Keywords for Content Filtering
GUIDELINE_KEYWORDS = [
    'guideline',
    'guidance',
    'regulation',
    'policy',
    'standard',
    'procedure',
    'protocol',
    'requirement',
    'specification',
    'document',
    'manual',
    'handbook',
    'framework'
]

# Navigation Keywords to Skip
SKIP_KEYWORDS = [
    'home',
    'back',
    'next',
    'previous',
    'menu',
    'navigation',
    'search',
    'index'
]

# Output Configuration
OUTPUT_CONFIG = {
    # Default output directory
    'output_dir': './output',
    
    # File naming patterns
    'individual_pattern': '{source}_guidelines.json',
    'combined_pattern': 'all_health_guidelines.json',
    'enhanced_pattern': 'enhanced_health_guidelines.json',
    
    # JSON formatting
    'json_indent': 2,
    'ensure_ascii': False
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'format': '%(asctime)s - %(levelname)s - %(message)s',
    'file': None  # Set to filename to log to file
}

# Advanced Crawling Settings
ADVANCED_CONFIG = {
    # Maximum depth for crawling related pages
    'max_depth': 2,
    
    # Maximum number of pages to crawl per site
    'max_pages_per_site': 50,
    
    # Minimum title length to consider
    'min_title_length': 5,
    
    # Maximum title length
    'max_title_length': 200,
    
    # Enable/disable duplicate removal
    'remove_duplicates': True,
    
    # Enable/disable content filtering
    'enable_content_filtering': True
} 
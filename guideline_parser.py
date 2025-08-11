#!/usr/bin/env python3
"""
Health Authority Guideline Parser

A comprehensive parser for extracting structured metadata from PDF and HTML guideline documents.
Supports multiple health authorities and document formats.
"""

import os
import re
import json
import logging
from typing import Dict, List, Optional, Union, Tuple
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

# PDF parsing libraries
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logging.warning("pdfplumber not available. PDF parsing will be limited.")

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    logging.warning("PyMuPDF not available. PDF parsing will be limited.")

# NLP libraries
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available. NLP features will be limited.")

try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available. Advanced NLP features will be limited.")

try:
    import nltk
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    logging.warning("NLTK not available. Basic NLP features will be limited.")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GuidelineMetadataExtractor:
    """Extract structured metadata from health authority guideline documents."""
    
    def __init__(self):
        self.setup_nlp()
        self.setup_product_type_keywords()
        self.setup_health_agencies()
        
    def setup_nlp(self):
        """Initialize NLP components."""
        self.nlp = None
        self.summarizer = None
        
        if SPACY_AVAILABLE:
            try:
                # Try to load English model, download if not available
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("spaCy English model loaded successfully")
            except OSError:
                logger.info("Downloading spaCy English model...")
                try:
                    import subprocess
                    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], check=True)
                    self.nlp = spacy.load("en_core_web_sm")
                    logger.info("spaCy English model downloaded and loaded")
                except Exception as e:
                    logger.warning(f"Could not load spaCy model: {e}")
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
                logger.info("Transformers summarizer loaded successfully")
            except Exception as e:
                logger.warning(f"Could not load transformers summarizer: {e}")
        
        if NLTK_AVAILABLE:
            try:
                nltk.download('punkt', quiet=True)
                nltk.download('stopwords', quiet=True)
                nltk.download('averaged_perceptron_tagger', quiet=True)
            except Exception as e:
                logger.warning(f"Could not download NLTK data: {e}")
    
    def setup_product_type_keywords(self):
        """Setup keywords for product type classification."""
        self.product_type_keywords = {
            'drug': ['drug', 'medication', 'pharmaceutical', 'medicine', 'therapeutic', 'active ingredient'],
            'biologic': ['biologic', 'biological', 'biotechnology', 'recombinant', 'monoclonal antibody', 'vaccine'],
            'device': ['device', 'medical device', 'implant', 'equipment', 'instrument', 'apparatus'],
            'cosmetic': ['cosmetic', 'beauty', 'personal care', 'skincare', 'makeup'],
            'food': ['food', 'dietary supplement', 'nutrient', 'vitamin', 'mineral'],
            'clinical_trial': ['clinical trial', 'study', 'investigation', 'research', 'protocol'],
            'manufacturing': ['manufacturing', 'production', 'quality control', 'GMP', 'good manufacturing practice'],
            'regulatory': ['regulatory', 'compliance', 'approval', 'licensing', 'authorization']
        }
    
    def setup_health_agencies(self):
        """Setup health agency information."""
        self.health_agencies = {
            'CDSCO': {
                'name': 'Central Drugs Standard Control Organization',
                'country': 'India',
                'domains': ['cdsco.gov.in'],
                'keywords': ['cdsco', 'central drugs', 'india']
            },
            'FDA': {
                'name': 'Food and Drug Administration',
                'country': 'United States',
                'domains': ['fda.gov', 'accessdata.fda.gov'],
                'keywords': ['fda', 'food and drug administration', 'united states']
            },
            'EMA': {
                'name': 'European Medicines Agency',
                'country': 'European Union',
                'domains': ['ema.europa.eu'],
                'keywords': ['ema', 'european medicines agency', 'european union']
            },
            'WHO': {
                'name': 'World Health Organization',
                'country': 'International',
                'domains': ['who.int', 'who.org'],
                'keywords': ['who', 'world health organization', 'international']
            },
            'Health Canada': {
                'name': 'Health Canada',
                'country': 'Canada',
                'domains': ['canada.ca', 'hc-sc.gc.ca'],
                'keywords': ['health canada', 'canada', 'hc-sc']
            }
        }
    
    def extract_metadata(self, file_path: str, url: str = None) -> Dict:
        """
        Extract metadata from a guideline document.
        
        Args:
            file_path: Path to the document file
            url: Optional URL for additional context
            
        Returns:
            Dictionary containing extracted metadata
        """
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path, url)
            elif file_extension in ['.html', '.htm']:
                return self._extract_from_html(file_path, url)
            elif file_extension in ['.doc', '.docx']:
                return self._extract_from_word(file_path, url)
            else:
                logger.warning(f"Unsupported file type: {file_extension}")
                return self._create_default_metadata(url)
                
        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {e}")
            return self._create_default_metadata(url)
    
    def _extract_from_pdf(self, file_path: str, url: str = None) -> Dict:
        """Extract metadata from PDF documents."""
        logger.info(f"Extracting metadata from PDF: {file_path}")
        
        text_content = ""
        title = ""
        
        # Try pdfplumber first
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(file_path) as pdf:
                    # Extract text from first few pages
                    for i, page in enumerate(pdf.pages[:5]):  # First 5 pages
                        page_text = page.extract_text()
                        if page_text:
                            text_content += page_text + "\n"
                    
                    # Try to extract title from first page
                    if pdf.pages:
                        first_page = pdf.pages[0]
                        title = self._extract_title_from_pdf_page(first_page)
                        
            except Exception as e:
                logger.warning(f"pdfplumber failed: {e}")
        
        # Fallback to PyMuPDF if pdfplumber failed
        if not text_content and PYMUPDF_AVAILABLE:
            try:
                doc = fitz.open(file_path)
                for i in range(min(5, len(doc))):  # First 5 pages
                    page = doc[i]
                    text_content += page.get_text() + "\n"
                
                # Try to extract title from first page
                if len(doc) > 0:
                    first_page = doc[0]
                    title = self._extract_title_from_pymupdf_page(first_page)
                
                doc.close()
                
            except Exception as e:
                logger.warning(f"PyMuPDF failed: {e}")
        
        if not text_content:
            logger.error("Could not extract text from PDF")
            return self._create_default_metadata(url)
        
        return self._process_extracted_content(text_content, title, url)
    
    def _extract_from_html(self, file_path: str, url: str = None) -> Dict:
        """Extract metadata from HTML documents."""
        logger.info(f"Extracting metadata from HTML: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract title
            title = ""
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            # Extract main content
            text_content = ""
            
            # Look for main content areas
            content_selectors = [
                'main', 'article', '.content', '.main-content', '#content', '#main',
                '.guideline-content', '.document-content', '.body-content'
            ]
            
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    text_content = content_elem.get_text(separator=' ', strip=True)
                    break
            
            # Fallback to body if no specific content area found
            if not text_content:
                body = soup.find('body')
                if body:
                    text_content = body.get_text(separator=' ', strip=True)
            
            if not text_content:
                logger.warning("Could not extract text content from HTML")
                return self._create_default_metadata(url)
            
            return self._process_extracted_content(text_content, title, url)
            
        except Exception as e:
            logger.error(f"Error extracting from HTML: {e}")
            return self._create_default_metadata(url)
    
    def _extract_from_word(self, file_path: str, url: str = None) -> Dict:
        """Extract metadata from Word documents."""
        logger.info(f"Extracting metadata from Word document: {file_path}")
        
        try:
            from docx import Document
            doc = Document(file_path)
            
            # Extract title (first paragraph)
            title = ""
            if doc.paragraphs:
                title = doc.paragraphs[0].text.strip()
            
            # Extract text content
            text_content = ""
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            if not text_content:
                logger.warning("Could not extract text content from Word document")
                return self._create_default_metadata(url)
            
            return self._process_extracted_content(text_content, title, url)
            
        except Exception as e:
            logger.error(f"Error extracting from Word document: {e}")
            return self._create_default_metadata(url)
    
    def _extract_title_from_pdf_page(self, page) -> str:
        """Extract title from PDF page using pdfplumber."""
        try:
            # Look for text in the top portion of the page
            words = page.extract_words()
            if words:
                # Get words from top 20% of page
                page_height = page.height
                top_words = [word for word in words if word['top'] < page_height * 0.2]
                
                if top_words:
                    # Sort by position and take first few words
                    top_words.sort(key=lambda x: (x['top'], x['x0']))
                    title_words = [word['text'] for word in top_words[:10]]
                    return ' '.join(title_words)
        except Exception as e:
            logger.warning(f"Error extracting title from PDF page: {e}")
        
        return ""
    
    def _extract_title_from_pymupdf_page(self, page) -> str:
        """Extract title from PDF page using PyMuPDF."""
        try:
            # Get text blocks and look for title-like text
            blocks = page.get_text("dict")["blocks"]
            title_blocks = []
            
            for block in blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            # Look for larger text (potential title)
                            if span["size"] > 12:  # Adjust threshold as needed
                                title_blocks.append(span["text"])
            
            if title_blocks:
                return ' '.join(title_blocks[:3])  # First 3 title blocks
        
        except Exception as e:
            logger.warning(f"Error extracting title from PyMuPDF page: {e}")
        
        return ""
    
    def _process_extracted_content(self, text_content: str, title: str, url: str = None) -> Dict:
        """Process extracted content to generate metadata."""
        # Clean text content
        cleaned_text = self._clean_text(text_content)
        
        # Extract metadata
        metadata = {
            'title': title or self._extract_title_from_text(cleaned_text),
            'country': self._extract_country(url, cleaned_text),
            'agency': self._extract_agency(url, cleaned_text),
            'product_type': self._extract_product_type(cleaned_text),
            'summary': self._generate_summary(cleaned_text),
            'topics': self._extract_topics(cleaned_text)
        }
        
        return metadata
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]]', ' ', text)
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _extract_title_from_text(self, text: str) -> str:
        """Extract title from text content."""
        # Look for title in first few sentences
        sentences = text.split('.')[:3]
        first_sentence = sentences[0].strip()
        
        # Limit title length
        if len(first_sentence) > 200:
            first_sentence = first_sentence[:200] + "..."
        
        return first_sentence
    
    def _extract_country(self, url: str, text: str) -> str:
        """Extract country from URL or text content."""
        if url:
            # Try to infer from domain
            domain = urlparse(url).netloc.lower()
            for agency, info in self.health_agencies.items():
                if any(domain_pattern in domain for domain_pattern in info['domains']):
                    return info['country']
        
        # Try to infer from text content
        text_lower = text.lower()
        for agency, info in self.health_agencies.items():
            if any(keyword in text_lower for keyword in info['keywords']):
                return info['country']
        
        return "Unknown"
    
    def _extract_agency(self, url: str, text: str) -> str:
        """Extract health agency from URL or text content."""
        if url:
            # Try to infer from domain
            domain = urlparse(url).netloc.lower()
            for agency, info in self.health_agencies.items():
                if any(domain_pattern in domain for domain_pattern in info['domains']):
                    return agency
        
        # Try to infer from text content
        text_lower = text.lower()
        for agency, info in self.health_agencies.items():
            if any(keyword in text_lower for keyword in info['keywords']):
                return agency
        
        return "Unknown"
    
    def _extract_product_type(self, text: str) -> str:
        """Extract product type using keyword matching."""
        text_lower = text.lower()
        
        # Score each product type based on keyword matches
        scores = {}
        for product_type, keywords in self.product_type_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[product_type] = score
        
        if scores:
            # Return the product type with highest score
            return max(scores, key=scores.get)
        
        return "Unknown"
    
    def _generate_summary(self, text: str) -> str:
        """Generate a summary of the text content."""
        # Try transformers first
        if self.summarizer and len(text) > 100:
            try:
                # Truncate text if too long for summarizer
                max_length = 1024
                if len(text) > max_length:
                    text = text[:max_length]
                
                summary = self.summarizer(text, max_length=150, min_length=50, do_sample=False)
                if summary and len(summary) > 0:
                    return summary[0]['summary_text']
            except Exception as e:
                logger.warning(f"Transformers summarization failed: {e}")
        
        # Fallback to spaCy
        if self.nlp and len(text) > 100:
            try:
                doc = self.nlp(text)
                # Extract key sentences
                sentences = list(doc.sents)
                if len(sentences) > 1:
                    # Take first few sentences as summary
                    summary_sentences = sentences[:3]
                    summary = ' '.join([sent.text for sent in summary_sentences])
                    
                    # Limit summary length
                    if len(summary) > 300:
                        summary = summary[:300] + "..."
                    
                    return summary
            except Exception as e:
                logger.warning(f"spaCy summarization failed: {e}")
        
        # Fallback to NLTK
        if NLTK_AVAILABLE and len(text) > 100:
            try:
                from nltk.tokenize import sent_tokenize
                sentences = sent_tokenize(text)
                if len(sentences) > 1:
                    # Take first few sentences
                    summary = ' '.join(sentences[:3])
                    if len(summary) > 300:
                        summary = summary[:300] + "..."
                    return summary
            except Exception as e:
                logger.warning(f"NLTK summarization failed: {e}")
        
        # Final fallback: simple truncation
        if len(text) > 300:
            return text[:300] + "..."
        return text
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text content."""
        topics = []
        
        # Try to extract section headers
        if self.nlp:
            try:
                doc = self.nlp(text)
                
                # Look for noun phrases and named entities
                noun_phrases = [chunk.text for chunk in doc.noun_chunks]
                entities = [ent.text for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT', 'DISEASE', 'CHEMICAL']]
                
                # Combine and filter
                potential_topics = noun_phrases + entities
                for topic in potential_topics:
                    topic_clean = topic.strip()
                    if (len(topic_clean) > 3 and 
                        len(topic_clean) < 50 and 
                        topic_clean.lower() not in ['guideline', 'document', 'page']):
                        topics.append(topic_clean)
                
                # Limit number of topics
                topics = topics[:10]
                
            except Exception as e:
                logger.warning(f"spaCy topic extraction failed: {e}")
        
        # Fallback to simple keyword extraction
        if not topics:
            # Look for capitalized phrases (potential headers)
            capitalized_phrases = re.findall(r'\b[A-Z][A-Za-z\s]{3,30}\b', text)
            topics = [phrase.strip() for phrase in capitalized_phrases[:10]]
        
        return topics
    
    def _create_default_metadata(self, url: str = None) -> Dict:
        """Create default metadata when extraction fails."""
        return {
            'title': 'Unknown',
            'country': self._extract_country(url, '') if url else 'Unknown',
            'agency': self._extract_agency(url, '') if url else 'Unknown',
            'product_type': 'Unknown',
            'summary': 'Metadata extraction failed for this document.',
            'topics': []
        }
    
    def parse_url_content(self, url: str) -> Dict:
        """
        Parse content directly from a URL.
        
        Args:
            url: URL to parse
            
        Returns:
            Dictionary containing extracted metadata
        """
        try:
            logger.info(f"Parsing content from URL: {url}")
            
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Determine content type
            content_type = response.headers.get('content-type', '').lower()
            
            if 'pdf' in content_type:
                # Download PDF and parse
                temp_file = f"temp_document_{hash(url)}.pdf"
                try:
                    with open(temp_file, 'wb') as f:
                        f.write(response.content)
                    
                    metadata = self._extract_from_pdf(temp_file, url)
                    
                finally:
                    # Clean up temp file
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                
                return metadata
            
            elif 'html' in content_type:
                # Parse HTML content
                soup = BeautifulSoup(response.content, 'html.parser')
                text_content = soup.get_text(separator=' ', strip=True)
                title = ""
                
                title_tag = soup.find('title')
                if title_tag:
                    title = title_tag.get_text(strip=True)
                
                return self._process_extracted_content(text_content, title, url)
            
            else:
                logger.warning(f"Unsupported content type: {content_type}")
                return self._create_default_metadata(url)
                
        except Exception as e:
            logger.error(f"Error parsing URL {url}: {e}")
            return self._create_default_metadata(url)


def main():
    """Example usage of the GuidelineMetadataExtractor."""
    extractor = GuidelineMetadataExtractor()
    
    # Example: Parse a local file
    # metadata = extractor.extract_metadata("path/to/guideline.pdf")
    
    # Example: Parse from URL
    # metadata = extractor.parse_url_content("https://example.com/guideline.pdf")
    
    print("Guideline Metadata Extractor initialized successfully!")
    print("Use extract_metadata() for local files or parse_url_content() for URLs.")


if __name__ == "__main__":
    main() 
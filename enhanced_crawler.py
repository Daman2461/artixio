#!/usr/bin/env python3
"""
Enhanced Health Authority Guideline Web Crawler

Advanced crawler with website-specific parsing strategies for better guideline extraction.
"""

import requests
import json
import time
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Set
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnhancedHealthAuthorityCrawler:
    """Enhanced base class for health authority website crawlers."""
    
    def __init__(self, base_url: str, name: str):
        self.base_url = base_url
        self.name = name
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.guidelines = []
        self.visited_urls = set()
    
    def crawl(self) -> List[Dict]:
        """Main crawling method to be implemented by subclasses."""
        raise NotImplementedError
    
    def extract_guideline_info(self, link_element, base_url: str) -> Optional[Dict]:
        """Extract guideline information from a link element."""
        try:
            href = link_element.get('href')
            if not href:
                return None
            
            # Convert relative URLs to absolute
            full_url = urljoin(base_url, href)
            
            # Skip if already visited
            if full_url in self.visited_urls:
                return None
            
            # Determine file type
            file_type = self._get_file_type(full_url)
            
            # Extract title
            title = self._extract_title(link_element)
            
            if title and file_type:
                self.visited_urls.add(full_url)
                return {
                    'title': title.strip(),
                    'url': full_url,
                    'file_type': file_type,
                    'source': self.name
                }
            
        except Exception as e:
            logger.warning(f"Error extracting guideline info: {e}")
        
        return None
    
    def _get_file_type(self, url: str) -> Optional[str]:
        """Enhanced file type detection."""
        url_lower = url.lower()
        
        # Check for PDF files
        if (url_lower.endswith('.pdf') or 
            'pdf' in url_lower or 
            'application/pdf' in url_lower):
            return 'PDF'
        
        # Check for HTML documents
        if (url_lower.endswith('.html') or 
            url_lower.endswith('.htm') or 
            'html' in url_lower):
            return 'HTML'
        
        # Check for document-like URLs
        parsed = urlparse(url)
        path_parts = parsed.path.split('/')
        
        # Skip navigation and common non-document paths
        skip_patterns = ['/', '/en/', '/guidelines/', '/guidance', '/search', '/index']
        if any(pattern in parsed.path.lower() for pattern in skip_patterns):
            return None
        
        # Consider deep paths as potential documents
        if len(path_parts) > 3 and any(part for part in path_parts if part):
            return 'HTML'
        
        return None
    
    def _extract_title(self, element) -> Optional[str]:
        """Enhanced title extraction."""
        # Try multiple title sources
        title_sources = [
            element.get('title'),
            element.get('alt'),
            element.get('aria-label'),
            element.get_text(strip=True)
        ]
        
        for title in title_sources:
            if title and len(title.strip()) > 5:  # Minimum meaningful length
                # Clean up title
                clean_title = re.sub(r'\s+', ' ', title.strip())
                clean_title = re.sub(r'[^\w\s\-\(\)\[\]\.]', '', clean_title)  # Remove special chars
                clean_title = clean_title[:200]  # Limit length
                
                # Skip navigation-like titles
                skip_words = ['home', 'back', 'next', 'previous', 'menu', 'navigation']
                if not any(word in clean_title.lower() for word in skip_words):
                    return clean_title
        
        return None
    
    def _is_guideline_related(self, title: str, url: str) -> bool:
        """Check if content is likely guideline-related."""
        if not title:
            return False
        
        title_lower = title.lower()
        url_lower = url.lower()
        
        # Keywords that suggest guidelines
        guideline_keywords = [
            'guideline', 'guidance', 'regulation', 'policy', 'standard',
            'procedure', 'protocol', 'requirement', 'specification',
            'document', 'manual', 'handbook', 'framework'
        ]
        
        # Check if title contains guideline-related keywords
        if any(keyword in title_lower for keyword in guideline_keywords):
            return True
        
        # Check if URL contains guideline-related patterns
        if any(keyword in url_lower for keyword in guideline_keywords):
            return True
        
        return False
    
    def save_results(self, filename: str = None):
        """Save results to JSON file."""
        if not filename:
            filename = f"{self.name.lower()}_guidelines.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.guidelines, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved {len(self.guidelines)} guidelines to {filename}")


class EnhancedCDSCOCrawler(EnhancedHealthAuthorityCrawler):
    """Enhanced crawler for CDSCO website."""
    
    def __init__(self):
        super().__init__(
            "https://cdsco.gov.in/opencms/opencms/en/Guidelines/",
            "CDSCO"
        )
    
    def crawl(self) -> List[Dict]:
        """Enhanced crawling for CDSCO."""
        logger.info(f"Starting enhanced crawl of {self.name} website")
        
        try:
            # Crawl main guidelines page
            self._crawl_main_page()
            
            # Look for additional guideline pages
            self._crawl_related_pages()
            
            logger.info(f"Found {len(self.guidelines)} guidelines from {self.name}")
            
        except Exception as e:
            logger.error(f"Error crawling {self.name}: {e}")
        
        return self.guidelines
    
    def _crawl_main_page(self):
        """Crawl the main guidelines page."""
        try:
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for links in various containers
            containers = soup.find_all(['div', 'section', 'article'], class_=re.compile(r'content|guideline|document'))
            
            for container in containers:
                links = container.find_all('a', href=True)
                for link in links:
                    guideline_info = self.extract_guideline_info(link, self.base_url)
                    if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                        self.guidelines.append(guideline_info)
            
        except Exception as e:
            logger.warning(f"Error crawling main page: {e}")
    
    def _crawl_related_pages(self):
        """Crawl related guideline pages."""
        # CDSCO specific patterns
        related_patterns = [
            'https://cdsco.gov.in/opencms/opencms/en/Notices/',
            'https://cdsco.gov.in/opencms/opencms/en/Regulations/',
            'https://cdsco.gov.in/opencms/opencms/en/Publications/'
        ]
        
        for pattern in related_patterns:
            try:
                response = self.session.get(pattern, timeout=30)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    links = soup.find_all('a', href=True)
                    
                    for link in links:
                        guideline_info = self.extract_guideline_info(link, pattern)
                        if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                            self.guidelines.append(guideline_info)
                
                time.sleep(1)  # Be respectful
                
            except Exception as e:
                logger.warning(f"Error crawling related page {pattern}: {e}")


class EnhancedFDACrawler(EnhancedHealthAuthorityCrawler):
    """Enhanced crawler for FDA website."""
    
    def __init__(self):
        super().__init__(
            "https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs",
            "FDA"
        )
    
    def crawl(self) -> List[Dict]:
        """Enhanced crawling for FDA."""
        logger.info(f"Starting enhanced crawl of {self.name} website")
        
        try:
            # Crawl main guidance page
            self._crawl_main_page()
            
            # Look for additional guidance categories
            self._crawl_guidance_categories()
            
            logger.info(f"Found {len(self.guidelines)} guidelines from {self.name}")
            
        except Exception as e:
            logger.error(f"Error crawling {self.name}: {e}")
        
        return self.guidelines
    
    def _crawl_main_page(self):
        """Crawl the main guidance page."""
        try:
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for guidance links in various sections
            guidance_sections = soup.find_all(['div', 'section'], class_=re.compile(r'guidance|document|content'))
            
            for section in guidance_sections:
                links = section.find_all('a', href=True)
                for link in links:
                    guideline_info = self.extract_guideline_info(link, self.base_url)
                    if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                        self.guidelines.append(guideline_info)
            
        except Exception as e:
            logger.warning(f"Error crawling main page: {e}")
    
    def _crawl_guidance_categories(self):
        """Crawl FDA guidance category pages."""
        category_patterns = [
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs',
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs/clinical-pharmacology',
            'https://www.fda.gov/drugs/guidance-compliance-regulatory-information/guidances-drugs/clinical-trials'
        ]
        
        for pattern in category_patterns:
            try:
                response = self.session.get(pattern, timeout=30)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    links = soup.find_all('a', href=True)
                    
                    for link in links:
                        guideline_info = self.extract_guideline_info(link, pattern)
                        if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                            self.guidelines.append(guideline_info)
                
                time.sleep(1)
                
            except Exception as e:
                logger.warning(f"Error crawling category page {pattern}: {e}")


class EnhancedEMACrawler(EnhancedHealthAuthorityCrawler):
    """Enhanced crawler for EMA website."""
    
    def __init__(self):
        super().__init__(
            "https://www.ema.europa.eu/en/documents/guideline",
            "EMA"
        )
    
    def crawl(self) -> List[Dict]:
        """Enhanced crawling for EMA."""
        logger.info(f"Starting enhanced crawl of {self.name} website")
        
        try:
            # Crawl main guideline page
            self._crawl_main_page()
            
            # Look for additional guideline sources
            self._crawl_guideline_sources()
            
            logger.info(f"Found {len(self.guidelines)} guidelines from {self.name}")
            
        except Exception as e:
            logger.error(f"Error crawling {self.name}: {e}")
        
        return self.guidelines
    
    def _crawl_main_page(self):
        """Crawl the main guideline page."""
        try:
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for guideline links in various containers
            guideline_containers = soup.find_all(['div', 'section'], class_=re.compile(r'guideline|document|content'))
            
            for container in guideline_containers:
                links = container.find_all('a', href=True)
                for link in links:
                    guideline_info = self.extract_guideline_info(link, self.base_url)
                    if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                        self.guidelines.append(guideline_info)
            
        except Exception as e:
            logger.warning(f"Error crawling main page: {e}")
    
    def _crawl_guideline_sources(self):
        """Crawl EMA guideline source pages."""
        source_patterns = [
            'https://www.ema.europa.eu/en/documents/scientific-guideline',
            'https://www.ema.europa.eu/en/documents/regulatory-procedural-guideline',
            'https://www.ema.europa.eu/en/documents/quality-guideline'
        ]
        
        for pattern in source_patterns:
            try:
                response = self.session.get(pattern, timeout=30)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    links = soup.find_all('a', href=True)
                    
                    for link in links:
                        guideline_info = self.extract_guideline_info(link, pattern)
                        if guideline_info and self._is_guideline_related(guideline_info['title'], guideline_info['url']):
                            self.guidelines.append(guideline_info)
                
                time.sleep(1)
                
            except Exception as e:
                logger.warning(f"Error crawling source page {pattern}: {e}")


class EnhancedGuidelineCrawlerManager:
    """Enhanced manager class to coordinate multiple crawlers."""
    
    def __init__(self):
        self.crawlers = [
            EnhancedCDSCOCrawler(),
            EnhancedFDACrawler(),
            EnhancedEMACrawler()
        ]
        self.all_guidelines = []
    
    def crawl_all(self) -> List[Dict]:
        """Crawl all health authority websites with enhanced strategies."""
        logger.info("Starting enhanced crawl of all health authority websites")
        
        for crawler in self.crawlers:
            try:
                logger.info(f"Starting {crawler.name} crawler...")
                guidelines = crawler.crawl()
                self.all_guidelines.extend(guidelines)
                
                # Save individual results
                crawler.save_results()
                
                # Be respectful with delays between requests
                time.sleep(3)
                
            except Exception as e:
                logger.error(f"Error with {crawler.name} crawler: {e}")
        
        # Remove duplicates based on URL
        self._remove_duplicates()
        
        logger.info(f"Total unique guidelines found: {len(self.all_guidelines)}")
        return self.all_guidelines
    
    def _remove_duplicates(self):
        """Remove duplicate guidelines based on URL."""
        seen_urls = set()
        unique_guidelines = []
        
        for guideline in self.all_guidelines:
            if guideline['url'] not in seen_urls:
                seen_urls.add(guideline['url'])
                unique_guidelines.append(guideline)
        
        self.all_guidelines = unique_guidelines
        logger.info(f"Removed duplicates. Final count: {len(self.all_guidelines)}")
    
    def save_combined_results(self, filename: str = "enhanced_health_guidelines.json"):
        """Save combined results from all crawlers."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.all_guidelines, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved combined results to {filename}")
    
    def print_summary(self):
        """Print a detailed summary of crawling results."""
        print("\n" + "="*70)
        print("ENHANCED HEALTH AUTHORITY GUIDELINE CRAWLING SUMMARY")
        print("="*70)
        
        for crawler in self.crawlers:
            count = len(crawler.guidelines)
            print(f"{crawler.name:>12}: {count:>3} guidelines")
        
        print("-"*70)
        print(f"{'UNIQUE TOTAL':>12}: {len(self.all_guidelines):>3} guidelines")
        print("="*70)
        
        # Show breakdown by file type
        file_type_counts = {}
        for guideline in self.all_guidelines:
            file_type = guideline['file_type']
            file_type_counts[file_type] = file_type_counts.get(file_type, 0) + 1
        
        print("\nBreakdown by file type:")
        for file_type, count in sorted(file_type_counts.items()):
            print(f"  {file_type}: {count}")
        
        # Show some examples
        if self.all_guidelines:
            print("\nSample guidelines found:")
            for i, guideline in enumerate(self.all_guidelines[:5]):
                print(f"{i+1}. {guideline['title'][:80]}...")
                print(f"   Type: {guideline['file_type']} | Source: {guideline['source']}")
                print(f"   URL: {guideline['url']}")
                print()


def main():
    """Main function to run the enhanced crawler."""
    print("Enhanced Health Authority Guideline Web Crawler")
    print("="*60)
    
    # Create and run enhanced crawler manager
    manager = EnhancedGuidelineCrawlerManager()
    
    try:
        # Crawl all websites with enhanced strategies
        all_guidelines = manager.crawl_all()
        
        # Save combined results
        manager.save_combined_results()
        
        # Print summary
        manager.print_summary()
        
        print(f"\nEnhanced crawling completed successfully!")
        print(f"Individual results saved as: [source]_guidelines.json")
        print(f"Combined results saved as: enhanced_health_guidelines.json")
        
    except KeyboardInterrupt:
        print("\nCrawling interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main() 
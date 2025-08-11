#!/usr/bin/env python3
"""
NLP Pipeline for Regulatory Document Analysis

Advanced NLP module for extracting summaries and topics from health authority guidelines
and regulatory documents. Supports multiple summarization strategies and intelligent
topic extraction.
"""

import re
import logging
from typing import Dict, List, Optional, Tuple, Union
from collections import Counter, defaultdict
import math

# NLP Libraries
try:
    import spacy
    SPACY_AVAILABLE = True
    logging.info("spaCy loaded successfully")
except ImportError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available. Basic NLP features will be limited.")

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
    from transformers import BartTokenizer, BartForConditionalGeneration
    TRANSFORMERS_AVAILABLE = True
    logging.info("Transformers loaded successfully")
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available. Advanced summarization will be limited.")

try:
    import nltk
    from nltk.tokenize import sent_tokenize, word_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
    logging.info("NLTK loaded successfully")
except ImportError:
    NLTK_AVAILABLE = False
    logging.warning("NLTK not available. Basic NLP features will be limited.")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RegulatoryNLPPipeline:
    """
    Advanced NLP pipeline for regulatory document analysis.
    
    Features:
    - Multi-strategy summarization (Transformers → spaCy → Rule-based)
    - Intelligent topic extraction from headers and content
    - Regulatory domain optimization
    - Configurable processing parameters
    """
    
    def __init__(self, 
                 max_summary_length: int = 300,
                 min_summary_length: int = 100,
                 max_topics: int = 10,
                 min_topics: int = 5,
                 use_transformers: bool = True,
                 use_spacy: bool = True,
                 use_nltk: bool = True):
        
        self.max_summary_length = max_summary_length
        self.min_summary_length = min_summary_length
        self.max_topics = max_topics
        self.min_topics = min_topics
        self.use_transformers = use_transformers and TRANSFORMERS_AVAILABLE
        self.use_spacy = use_spacy and SPACY_AVAILABLE
        self.use_nltk = use_nltk and NLTK_AVAILABLE
        
        # Initialize NLP components
        self.nlp = None
        self.summarizer = None
        self.tokenizer = None
        self.model = None
        self.stop_words = set()
        self.lemmatizer = None
        
        self._initialize_nlp_components()
        self._setup_regulatory_patterns()
    
    def _initialize_nlp_components(self):
        """Initialize available NLP components."""
        
        # Initialize spaCy
        if self.use_spacy:
            try:
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("spaCy English model loaded successfully")
            except OSError:
                logger.info("Downloading spaCy English model...")
                try:
                    import subprocess
                    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], 
                                 check=True, capture_output=True)
                    self.nlp = spacy.load("en_core_web_sm")
                    logger.info("spaCy English model downloaded and loaded")
                except Exception as e:
                    logger.warning(f"Could not load spaCy model: {e}")
                    self.use_spacy = False
        
        # Initialize Transformers
        if self.use_transformers:
            try:
                # Try to load BART model for summarization
                model_name = "facebook/bart-large-cnn"
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
                logger.info("BART summarization model loaded successfully")
            except Exception as e:
                logger.warning(f"Could not load BART model: {e}")
                self.use_transformers = False
        
        # Initialize NLTK
        if self.use_nltk:
            try:
                nltk.download('punkt', quiet=True)
                nltk.download('stopwords', quiet=True)
                nltk.download('wordnet', quiet=True)
                nltk.download('averaged_perceptron_tagger', quiet=True)
                
                self.stop_words = set(stopwords.words('english'))
                self.lemmatizer = WordNetLemmatizer()
                logger.info("NLTK components initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize NLTK: {e}")
                self.use_nltk = False
    
    def _setup_regulatory_patterns(self):
        """Setup patterns for regulatory document analysis."""
        
        # Section header patterns
        self.header_patterns = [
            # Numbered sections
            r'^\d+\.\s+([A-Z][^.!?]*[.!?]?)',
            r'^\d+\.\d+\s+([A-Z][^.!?]*[.!?]?)',
            r'^\d+\.\d+\.\d+\s+([A-Z][^.!?]*[.!?]?)',
            
            # Lettered sections
            r'^[A-Z]\.\s+([A-Z][^.!?]*[.!?]?)',
            r'^[A-Z]\.\d+\s+([A-Z][^.!?]*[.!?]?)',
            
            # Bold/emphasized headers
            r'\*\*([^*]+)\*\*',
            r'__([^_]+)__',
            r'<strong>([^<]+)</strong>',
            r'<b>([^<]+)</b>',
            
            # All caps headers
            r'^[A-Z\s]{3,}[.!?]?$',
            
            # Common regulatory section headers
            r'^(Introduction|Background|Scope|Objective|Purpose|Definitions?|Abbreviations?|General Principles?|Requirements?|Procedures?|Methods?|Criteria|Standards?|Specifications?|Documentation|Reporting|Monitoring|Evaluation|Conclusion|References?|Appendices?|Annex)[:\s]',
            
            # Health domain specific headers
            r'^(Clinical Trial|Study Design|Patient Safety|Data Management|Quality Control|Manufacturing|Regulatory|Compliance|Risk Assessment|Pharmacovigilance)[:\s]'
        ]
        
        # Table of contents patterns
        self.toc_patterns = [
            r'Table of Contents?',
            r'Contents?',
            r'Index',
            r'Outline'
        ]
        
        # Regulatory keywords for relevance scoring
        self.regulatory_keywords = {
            'high_relevance': [
                'guideline', 'guidance', 'regulation', 'policy', 'standard',
                'procedure', 'protocol', 'requirement', 'specification',
                'clinical trial', 'manufacturing', 'quality control', 'safety'
            ],
            'medium_relevance': [
                'document', 'manual', 'handbook', 'framework', 'process',
                'method', 'approach', 'strategy', 'plan', 'system'
            ],
            'low_relevance': [
                'introduction', 'background', 'overview', 'summary',
                'conclusion', 'reference', 'appendix', 'annex'
            ]
        }
    
    def extract_summary_and_topics(self, text: str) -> Dict[str, Union[str, List[str]]]:
        """
        Extract summary and topics from regulatory document text.
        
        Args:
            text: Full text of the regulatory document
            
        Returns:
            Dictionary with 'summary' and 'topics' keys
        """
        if not text or len(text.strip()) < 100:
            return {
                "summary": "Document too short for meaningful summary.",
                "topics": []
            }
        
        # Clean and preprocess text
        cleaned_text = self._preprocess_text(text)
        
        # Extract summary
        summary = self._generate_summary(cleaned_text)
        
        # Extract topics
        topics = self._extract_topics(cleaned_text)
        
        return {
            "summary": summary,
            "topics": topics
        }
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess text for analysis."""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\n]', ' ', text)
        
        # Normalize line breaks
        text = re.sub(r'\n+', '\n', text)
        
        # Remove excessive punctuation
        text = re.sub(r'[.!?]{2,}', '.', text)
        
        return text.strip()
    
    def _generate_summary(self, text: str) -> str:
        """
        Generate summary using multiple strategies.
        
        Priority: Transformers → spaCy → Rule-based
        """
        
        # Strategy 1: Transformers (BART)
        if self.use_transformers and len(text) > 200:
            try:
                summary = self._transformers_summarization(text)
                if self._validate_summary(summary):
                    logger.info("Generated summary using Transformers")
                    return summary
            except Exception as e:
                logger.warning(f"Transformers summarization failed: {e}")
        
        # Strategy 2: spaCy
        if self.use_spacy and len(text) > 100:
            try:
                summary = self._spacy_summarization(text)
                if self._validate_summary(summary):
                    logger.info("Generated summary using spaCy")
                    return summary
            except Exception as e:
                logger.warning(f"spaCy summarization failed: {e}")
        
        # Strategy 3: NLTK
        if self.use_nltk and len(text) > 100:
            try:
                summary = self._nltk_summarization(text)
                if self._validate_summary(summary):
                    logger.info("Generated summary using NLTK")
                    return summary
            except Exception as e:
                logger.warning(f"NLTK summarization failed: {e}")
        
        # Strategy 4: Rule-based fallback
        summary = self._rule_based_summarization(text)
        logger.info("Generated summary using rule-based approach")
        return summary
    
    def _transformers_summarization(self, text: str) -> str:
        """Generate summary using BART transformer."""
        
        if not self.tokenizer or not self.model:
            raise Exception("BART model not loaded")
        
        # Truncate text if too long for model
        max_input_length = 1024
        if len(text) > max_input_length:
            text = text[:max_input_length]
        
        # Tokenize and generate summary
        inputs = self.tokenizer(text, return_tensors="pt", max_length=max_input_length, truncation=True)
        
        # Generate summary with length constraints
        summary_ids = self.model.generate(
            inputs["input_ids"],
            max_length=self.max_summary_length,
            min_length=self.min_summary_length,
            length_penalty=2.0,
            early_stopping=True,
            num_beams=4
        )
        
        summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        
        return summary.strip()
    
    def _spacy_summarization(self, text: str) -> str:
        """Generate summary using spaCy."""
        
        if not self.nlp:
            raise Exception("spaCy model not loaded")
        
        doc = self.nlp(text)
        
        # Extract sentences and score them
        sentences = list(doc.sents)
        sentence_scores = {}
        
        for i, sent in enumerate(sentences):
            score = 0
            
            # Position score (first sentences are often important)
            if i < 3:
                score += 2
            
            # Length score (medium length sentences are often best)
            sent_length = len(sent.text.split())
            if 10 <= sent_length <= 25:
                score += 1
            
            # Keyword score
            sent_text_lower = sent.text.lower()
            for keyword_list in self.regulatory_keywords.values():
                for keyword in keyword_list:
                    if keyword in sent_text_lower:
                        score += 1
            
            # Named entity score
            entities = [ent.text for ent in sent.ents]
            score += len(entities) * 0.5
            
            sentence_scores[sent.text] = score
        
        # Select top-scoring sentences
        sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build summary
        summary_sentences = []
        current_length = 0
        
        for sent_text, _ in sorted_sentences:
            sent_length = len(sent_text.split())
            if current_length + sent_length <= self.max_summary_length:
                summary_sentences.append(sent_text)
                current_length += sent_length
                
                if current_length >= self.min_summary_length:
                    break
        
        summary = ' '.join(summary_sentences)
        
        # Ensure minimum length
        if len(summary.split()) < self.min_summary_length // 5:  # Approximate words per sentence
            # Add more sentences if too short
            for sent_text, _ in sorted_sentences[len(summary_sentences):]:
                sent_length = len(sent_text.split())
                if current_length + sent_length <= self.max_summary_length:
                    summary_sentences.append(sent_text)
                    current_length += sent_length
                    break
        
        return ' '.join(summary_sentences)
    
    def _nltk_summarization(self, text: str) -> str:
        """Generate summary using NLTK."""
        
        if not self.stop_words or not self.lemmatizer:
            raise Exception("NLTK components not loaded")
        
        # Tokenize into sentences
        sentences = sent_tokenize(text)
        
        # Calculate word frequencies
        words = word_tokenize(text.lower())
        words = [self.lemmatizer.lemmatize(word) for word in words if word.isalnum() and word not in self.stop_words]
        
        word_freq = Counter(words)
        
        # Score sentences based on word frequency
        sentence_scores = {}
        for sent in sentences:
            sent_words = word_tokenize(sent.lower())
            sent_words = [self.lemmatizer.lemmatize(word) for word in sent_words if word.isalnum() and word not in self.stop_words]
            
            score = sum(word_freq[word] for word in sent_words)
            sentence_scores[sent] = score
        
        # Select top-scoring sentences
        sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build summary
        summary_sentences = []
        current_length = 0
        
        for sent_text, _ in sorted_sentences:
            sent_length = len(sent_text.split())
            if current_length + sent_length <= self.max_summary_length:
                summary_sentences.append(sent_text)
                current_length += sent_length
                
                if current_length >= self.min_summary_length:
                    break
        
        summary = ' '.join(summary_sentences)
        
        # Ensure minimum length
        if len(summary.split()) < self.min_summary_length // 5:
            for sent_text, _ in sorted_sentences[len(summary_sentences):]:
                sent_length = len(sent_text.split())
                if current_length + sent_length <= self.max_summary_length:
                    summary_sentences.append(sent_text)
                    current_length += sent_length
                    break
        
        return ' '.join(summary_sentences)
    
    def _rule_based_summarization(self, text: str) -> str:
        """Generate summary using rule-based approach."""
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Score sentences based on simple heuristics
        sentence_scores = {}
        for i, sent in enumerate(sentences):
            score = 0
            
            # Position score
            if i < 3:
                score += 2
            
            # Length score
            words = sent.split()
            if 8 <= len(words) <= 30:
                score += 1
            
            # Keyword score
            sent_lower = sent.lower()
            for keyword_list in self.regulatory_keywords.values():
                for keyword in keyword_list:
                    if keyword in sent_lower:
                        score += 1
            
            sentence_scores[sent] = score
        
        # Select top sentences
        sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build summary
        summary_sentences = []
        current_length = 0
        
        for sent_text, _ in sorted_sentences:
            sent_length = len(sent_text.split())
            if current_length + sent_length <= self.max_summary_length:
                summary_sentences.append(sent_text)
                current_length += sent_length
                
                if current_length >= self.min_summary_length:
                    break
        
        summary = '. '.join(summary_sentences) + '.'
        
        return summary
    
    def _extract_topics(self, text: str) -> List[str]:
        """
        Extract relevant topics from document text.
        
        Strategies:
        1. Section header detection
        2. Table of contents parsing
        3. Semantic clustering
        4. Keyword extraction
        """
        
        topics = []
        
        # Strategy 1: Extract section headers
        header_topics = self._extract_section_headers(text)
        topics.extend(header_topics)
        
        # Strategy 2: Parse table of contents
        toc_topics = self._extract_toc_topics(text)
        topics.extend(toc_topics)
        
        # Strategy 3: Extract keywords and phrases
        keyword_topics = self._extract_keyword_topics(text)
        topics.extend(keyword_topics)
        
        # Strategy 4: Semantic clustering (if spaCy available)
        if self.use_spacy:
            semantic_topics = self._extract_semantic_topics(text)
            topics.extend(semantic_topics)
        
        # Clean and rank topics
        cleaned_topics = self._clean_and_rank_topics(topics)
        
        # Ensure we have the right number of topics
        if len(cleaned_topics) < self.min_topics:
            # Add generic topics if we don't have enough
            generic_topics = self._generate_generic_topics(text)
            cleaned_topics.extend(generic_topics)
        
        # Limit to max topics
        return cleaned_topics[:self.max_topics]
    
    def _extract_section_headers(self, text: str) -> List[str]:
        """Extract topics from section headers using regex patterns."""
        
        topics = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            for pattern in self.header_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    topic = match.group(1) if match.groups() else line
                    topic = self._clean_topic(topic)
                    if topic and len(topic) > 3:
                        topics.append(topic)
                    break
        
        return topics
    
    def _extract_toc_topics(self, text: str) -> List[str]:
        """Extract topics from table of contents."""
        
        topics = []
        lines = text.split('\n')
        
        in_toc = False
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if we're entering TOC
            for pattern in self.toc_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    in_toc = True
                    break
            
            if in_toc:
                # Look for TOC entries (usually have page numbers or dots)
                if re.search(r'\.{2,}|\.\s*\d+$', line):
                    # Extract topic from TOC line
                    topic = re.sub(r'\.{2,}.*$|\.\s*\d+$', '', line).strip()
                    topic = self._clean_topic(topic)
                    if topic and len(topic) > 3:
                        topics.append(topic)
                
                # Exit TOC if we hit a major section
                elif re.search(r'^(References?|Appendices?|Annex|Index)', line, re.IGNORECASE):
                    break
        
        return topics
    
    def _extract_keyword_topics(self, text: str) -> List[str]:
        """Extract topics using keyword-based approach."""
        
        topics = []
        
        # Extract noun phrases and important terms
        if self.use_spacy:
            doc = self.nlp(text)
            
            # Extract noun chunks
            noun_chunks = [chunk.text for chunk in doc.noun_chunks]
            topics.extend(noun_chunks[:10])
            
            # Extract named entities
            entities = [ent.text for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT', 'DISEASE', 'CHEMICAL']]
            topics.extend(entities[:5])
        
        elif self.use_nltk:
            # Basic keyword extraction using NLTK
            words = word_tokenize(text.lower())
            words = [word for word in words if word.isalnum() and word not in self.stop_words and len(word) > 3]
            
            # Find frequent words
            word_freq = Counter(words)
            frequent_words = [word for word, freq in word_freq.most_common(10) if freq > 1]
            topics.extend(frequent_words)
        
        return topics
    
    def _extract_semantic_topics(self, text: str) -> List[str]:
        """Extract topics using semantic clustering with spaCy."""
        
        if not self.nlp:
            return []
        
        doc = self.nlp(text)
        
        # Extract sentences and their vectors
        sentences = list(doc.sents)
        if len(sentences) < 3:
            return []
        
        # Group similar sentences
        topic_groups = []
        used_sentences = set()
        
        for i, sent1 in enumerate(sentences):
            if i in used_sentences:
                continue
            
            group = [sent1.text]
            used_sentences.add(i)
            
            for j, sent2 in enumerate(sentences[i+1:], i+1):
                if j in used_sentences:
                    continue
                
                # Calculate similarity
                similarity = sent1.similarity(sent2)
                if similarity > 0.7:  # High similarity threshold
                    group.append(sent2.text)
                    used_sentences.add(j)
            
            if len(group) > 1:  # Only keep groups with multiple sentences
                topic_groups.append(group)
        
        # Extract topics from groups
        topics = []
        for group in topic_groups:
            # Find common keywords in the group
            group_text = ' '.join(group)
            group_doc = self.nlp(group_text)
            
            # Extract noun chunks as potential topics
            noun_chunks = [chunk.text for chunk in group_doc.noun_chunks]
            if noun_chunks:
                topics.append(noun_chunks[0])
        
        return topics[:5]
    
    def _clean_topic(self, topic: str) -> str:
        """Clean and normalize a topic string."""
        
        # Remove extra whitespace
        topic = re.sub(r'\s+', ' ', topic.strip())
        
        # Remove common prefixes
        topic = re.sub(r'^(Section|Chapter|Part|Appendix|Annex)\s+\d*[.:]?\s*', '', topic, flags=re.IGNORECASE)
        
        # Remove numbering
        topic = re.sub(r'^\d+[\.\d]*\s*', '', topic)
        
        # Remove trailing punctuation
        topic = re.sub(r'[.!?;:]+$', '', topic)
        
        # Capitalize first letter
        if topic:
            topic = topic[0].upper() + topic[1:]
        
        return topic
    
    def _clean_and_rank_topics(self, topics: List[str]) -> List[str]:
        """Clean topics and rank them by relevance."""
        
        # Clean topics
        cleaned_topics = []
        for topic in topics:
            clean_topic = self._clean_topic(topic)
            if clean_topic and len(clean_topic) > 3 and len(clean_topic) < 100:
                cleaned_topics.append(clean_topic)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_topics = []
        for topic in cleaned_topics:
            if topic.lower() not in seen:
                seen.add(topic.lower())
                unique_topics.append(topic)
        
        # Rank topics by relevance
        topic_scores = {}
        for topic in unique_topics:
            score = 0
            topic_lower = topic.lower()
            
            # Score based on regulatory keywords
            for relevance, keywords in self.regulatory_keywords.items():
                for keyword in keywords:
                    if keyword in topic_lower:
                        if relevance == 'high_relevance':
                            score += 3
                        elif relevance == 'medium_relevance':
                            score += 2
                        else:
                            score += 1
            
            # Score based on length (prefer medium length)
            topic_length = len(topic.split())
            if 2 <= topic_length <= 5:
                score += 1
            
            # Score based on capitalization (proper nouns are often important)
            if topic[0].isupper() and not topic.isupper():
                score += 1
            
            topic_scores[topic] = score
        
        # Sort by score and return top topics
        sorted_topics = sorted(topic_scores.items(), key=lambda x: x[1], reverse=True)
        return [topic for topic, _ in sorted_topics]
    
    def _generate_generic_topics(self, text: str) -> List[str]:
        """Generate generic topics when specific ones are insufficient."""
        
        generic_topics = []
        text_lower = text.lower()
        
        # Check for common regulatory areas
        if any(word in text_lower for word in ['clinical', 'trial', 'study']):
            generic_topics.append('Clinical Trials')
        
        if any(word in text_lower for word in ['manufacturing', 'production', 'quality']):
            generic_topics.append('Manufacturing')
        
        if any(word in text_lower for word in ['safety', 'pharmacovigilance', 'adverse']):
            generic_topics.append('Safety')
        
        if any(word in text_lower for word in ['regulatory', 'approval', 'compliance']):
            generic_topics.append('Regulatory')
        
        if any(word in text_lower for word in ['documentation', 'reporting', 'data']):
            generic_topics.append('Documentation')
        
        return generic_topics
    
    def _validate_summary(self, summary: str) -> bool:
        """Validate that summary meets requirements."""
        
        if not summary or len(summary.strip()) < 10:
            return False
        
        word_count = len(summary.split())
        if word_count < self.min_summary_length // 5 or word_count > self.max_summary_length:
            return False
        
        return True
    
    def get_pipeline_status(self) -> Dict[str, bool]:
        """Get status of available NLP components."""
        
        return {
            'transformers': self.use_transformers and TRANSFORMERS_AVAILABLE,
            'spacy': self.use_spacy and SPACY_AVAILABLE,
            'nltk': self.use_nltk and NLTK_AVAILABLE,
            'full_pipeline': any([self.use_transformers, self.use_spacy, self.use_nltk])
        }


def main():
    """Example usage of the RegulatoryNLPPipeline."""
    
    print("🏥 Regulatory NLP Pipeline")
    print("=" * 50)
    
    # Initialize pipeline
    pipeline = RegulatoryNLPPipeline()
    
    # Check pipeline status
    status = pipeline.get_pipeline_status()
    print("\nPipeline Status:")
    for component, available in status.items():
        print(f"  {component}: {'✅' if available else '❌'}")
    
    # Example text
    example_text = """
    Clinical Trial Guidelines for Drug Development
    
    1. Introduction
    These guidelines provide comprehensive information for conducting clinical trials in accordance with regulatory requirements.
    
    2. Study Design
    Clinical trials must follow established protocols and meet statistical requirements. Study design should consider patient safety and data quality.
    
    3. Patient Safety
    Patient safety is paramount in all clinical research activities. Regular monitoring and reporting procedures must be established.
    
    4. Data Management
    Proper data collection and management procedures must be followed. Electronic systems should be validated and secure.
    
    5. Quality Control
    Quality control measures should be implemented throughout the trial process to ensure data integrity and compliance.
    
    6. Regulatory Compliance
    All trials must comply with applicable regulations and guidelines. Regular audits and inspections may be conducted.
    
    7. Reporting Requirements
    Timely reporting of results and adverse events is mandatory. Reports should be submitted according to established timelines.
    
    8. Conclusion
    Following these guidelines ensures the conduct of safe and effective clinical trials that meet regulatory standards.
    """
    
    print(f"\nProcessing example text ({len(example_text)} characters)...")
    
    # Extract summary and topics
    result = pipeline.extract_summary_and_topics(example_text)
    
    print("\n📋 Extracted Summary:")
    print(f"Length: {len(result['summary'].split())} words")
    print(result['summary'])
    
    print(f"\n🏷️ Extracted Topics ({len(result['topics'])}):")
    for i, topic in enumerate(result['topics'], 1):
        print(f"  {i}. {topic}")
    
    print("\n🎉 NLP Pipeline test completed successfully!")


if __name__ == "__main__":
    main() 
"""
Context Processor: Handles multi-format input parsing and entity extraction
"""
import spacy
from typing import List, Dict, Any, Optional
from pathlib import Path
import PyPDF2
import docx
import json
import csv
import markdown
from bs4 import BeautifulSoup
import requests
from app.models.context import ContextInput, ParsedContext, FileType, ContextSource
import logging

logger = logging.getLogger(__name__)

class ContextProcessor:
    def __init__(self):
        # Load spaCy model (fallback to en_core_web_sm if available)
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def process_input(self, user_input: str, files: Optional[List[str]] = None) -> ParsedContext:
        """Process user input and optional files into parsed context"""
        all_text = [user_input]
        
        # Process files if provided
        if files:
            for file_path in files:
                try:
                    file_text = self._process_file(file_path)
                    if file_text:
                        all_text.append(file_text)
                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {e}")
        
        combined_text = "\n\n".join(all_text)
        
        # Extract entities and concepts
        entities = self._extract_entities(combined_text)
        concepts = self._extract_concepts(combined_text)
        
        # Chunk text for processing
        chunks = self._chunk_text(combined_text)
        
        return ParsedContext(
            text_content=combined_text,
            chunks=chunks,
            entities=entities,
            concepts=concepts,
            metadata={"source_count": len(all_text)}
        )
    
    def _process_file(self, file_path: str) -> Optional[str]:
        """Process a file based on its type"""
        path = Path(file_path)
        
        # Check if it's a URL
        if file_path.startswith("http://") or file_path.startswith("https://"):
            return self._process_url(file_path)
        
        if not path.exists():
            logger.warning(f"File not found: {file_path}")
            return None
        
        suffix = path.suffix.lower()
        
        if suffix == ".pdf":
            return self._process_pdf(file_path)
        elif suffix == ".docx":
            return self._process_docx(file_path)
        elif suffix == ".txt":
            return self._process_txt(file_path)
        elif suffix == ".md" or suffix == ".markdown":
            return self._process_markdown(file_path)
        elif suffix == ".json":
            return self._process_json(file_path)
        elif suffix == ".csv":
            return self._process_csv(file_path)
        else:
            logger.warning(f"Unsupported file type: {suffix}")
            return None
    
    def _process_url(self, url: str) -> Optional[str]:
        """Fetch and process content from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            return soup.get_text()
        except Exception as e:
            logger.error(f"Error processing URL {url}: {e}")
            return None
    
    def _process_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        text_parts = []
        with open(file_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text_parts.append(page.extract_text())
        return "\n".join(text_parts)
    
    def _process_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        doc = docx.Document(file_path)
        return "\n".join([paragraph.text for paragraph in doc.paragraphs])
    
    def _process_txt(self, file_path: str) -> str:
        """Read text file"""
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    
    def _process_markdown(self, file_path: str) -> str:
        """Process markdown file"""
        with open(file_path, "r", encoding="utf-8") as file:
            md_content = file.read()
        html = markdown.markdown(md_content)
        soup = BeautifulSoup(html, "html.parser")
        return soup.get_text()
    
    def _process_json(self, file_path: str) -> str:
        """Process JSON file into readable text"""
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return json.dumps(data, indent=2)
    
    def _process_csv(self, file_path: str) -> str:
        """Process CSV file into readable text"""
        text_parts = []
        with open(file_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                text_parts.append(" | ".join([f"{k}: {v}" for k, v in row.items()]))
        return "\n".join(text_parts)
    
    def _extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract named entities using spaCy"""
        if not self.nlp:
            return []
        
        doc = self.nlp(text)
        entities = []
        
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char,
                "confidence": 0.8  # spaCy doesn't provide confidence, use default
            })
        
        return entities
    
    def _extract_concepts(self, text: str) -> List[str]:
        """Extract key concepts from text"""
        if not self.nlp:
            # Fallback: extract noun phrases using simple heuristics
            return []
        
        doc = self.nlp(text)
        concepts = []
        
        # Extract noun phrases
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) <= 4:  # Limit to reasonable length
                concepts.append(chunk.text.lower())
        
        # Extract important keywords (nouns and proper nouns)
        for token in doc:
            if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop:
                concepts.append(token.lemma_.lower())
        
        # Remove duplicates and return
        return list(set(concepts))
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
        
        return chunks


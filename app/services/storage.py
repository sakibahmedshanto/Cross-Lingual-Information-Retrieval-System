"""
Storage service for saving scraped documents to CSV
"""
import csv
import os
from pathlib import Path
from typing import List
from datetime import datetime

from app.models import DocumentCreate
from app.utils import get_logger

logger = get_logger()


class CSVStorage:
    """Store documents in CSV format"""
    
    def __init__(self, output_dir: str = "./data/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # CSV files for each language
        self.en_file = self.output_dir / "english_documents.csv"
        self.bn_file = self.output_dir / "bangla_documents.csv"
        
        # Initialize CSV files with headers if they don't exist
        self._initialize_csv_files()
    
    def _initialize_csv_files(self):
        """Create CSV files with headers if they don't exist"""
        headers = ['id', 'title', 'body', 'url', 'date', 'language', 'source', 'tokens_count']
        
        for file_path in [self.en_file, self.bn_file]:
            if not file_path.exists():
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=headers)
                    writer.writeheader()
                logger.info(f"Created CSV file: {file_path}")
    
    def save_documents(self, documents: List[DocumentCreate]) -> int:
        """
        Save documents to appropriate CSV file
        
        Returns:
            Number of documents saved
        """
        if not documents:
            return 0
        
        # Group by language
        en_docs = [doc for doc in documents if doc.language == 'en']
        bn_docs = [doc for doc in documents if doc.language == 'bn']
        
        saved_count = 0
        
        if en_docs:
            saved_count += self._append_to_csv(self.en_file, en_docs)
        
        if bn_docs:
            saved_count += self._append_to_csv(self.bn_file, bn_docs)
        
        return saved_count
    
    def _append_to_csv(self, file_path: Path, documents: List[DocumentCreate]) -> int:
        """Append documents to CSV file"""
        try:
            with open(file_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                for doc in documents:
                    # Generate unique ID
                    doc_id = f"{doc.metadata.source}_{doc.url.split('/')[-1]}_{int(doc.date.timestamp())}"
                    
                    row = [
                        doc_id,
                        doc.title,
                        doc.body,
                        doc.url,
                        doc.date.isoformat(),
                        doc.language,
                        doc.metadata.source if doc.metadata else '',
                        doc.metadata.tokens_count if doc.metadata else 0
                    ]
                    
                    writer.writerow(row)
            
            logger.info(f"Saved {len(documents)} documents to {file_path}")
            return len(documents)
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            return 0
    
    def get_document_count(self, language: str = None) -> dict:
        """Get count of documents in CSV files"""
        counts = {}
        
        if language is None or language == 'en':
            counts['en'] = self._count_lines(self.en_file)
        
        if language is None or language == 'bn':
            counts['bn'] = self._count_lines(self.bn_file)
        
        return counts
    
    def _count_lines(self, file_path: Path) -> int:
        """Count lines in CSV (excluding header)"""
        if not file_path.exists():
            return 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return sum(1 for _ in f) - 1  # Exclude header
        except Exception as e:
            logger.error(f"Error counting lines in {file_path}: {e}")
            return 0
    
    def clear_data(self, language: str = None):
        """Clear CSV files"""
        if language is None or language == 'en':
            if self.en_file.exists():
                self.en_file.unlink()
                logger.info(f"Deleted {self.en_file}")
        
        if language is None or language == 'bn':
            if self.bn_file.exists():
                self.bn_file.unlink()
                logger.info(f"Deleted {self.bn_file}")
        
        self._initialize_csv_files()

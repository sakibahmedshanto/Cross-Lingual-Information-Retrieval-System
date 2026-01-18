from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, validator


class DocumentBase(BaseModel):
    """Base document model with required fields"""
    title: str = Field(..., description="Document title")
    body: str = Field(..., description="Document body/content")
    url: str = Field(..., description="Document URL")
    date: datetime = Field(..., description="Publication date")
    language: str = Field(..., description="Document language (en/bn)")


class DocumentMetadata(BaseModel):
    """Optional document metadata"""
    tokens_count: Optional[int] = Field(None, description="Number of tokens in document")
    named_entities: Optional[List[str]] = Field(default_factory=list, description="Named entities found in document")
    source: Optional[str] = Field(None, description="Source website name")
    category: Optional[str] = Field(None, description="Article category")
    author: Optional[str] = Field(None, description="Article author")


class DocumentCreate(DocumentBase):
    """Model for creating a new document"""
    metadata: Optional[DocumentMetadata] = Field(default_factory=DocumentMetadata)
    
    @validator('language')
    def validate_language(cls, v):
        """Ensure language is either 'en' or 'bn'"""
        if v not in ['en', 'bn']:
            raise ValueError('Language must be either "en" (English) or "bn" (Bangla)')
        return v


class DocumentInDB(DocumentCreate):
    """Model for document stored in database"""
    id: str = Field(..., description="Unique document identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    indexed: bool = Field(default=False, description="Whether document is indexed")
    
    class Config:
        from_attributes = True


class DocumentResponse(DocumentInDB):
    """Model for document API response"""
    pass


class DocumentStats(BaseModel):
    """Statistics about documents in the system"""
    total_documents: int
    documents_by_language: Dict[str, int]
    documents_by_source: Dict[str, int]
    indexed_count: int
    date_range: Dict[str, Optional[datetime]]

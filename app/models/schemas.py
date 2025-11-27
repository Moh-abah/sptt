from pydantic import BaseModel
from typing import Optional, List

class DocumentRequest(BaseModel):
    file_id: str
    document_type: str = "pdf"  # pdf, docx
    include_timestamps: bool = False
    include_speaker_diarization: bool = False


# class DocumentRequest(BaseModel):
#     file_id: str
#     document_type: Literal["pdf", "docx"] = "pdf"  # pdf أو docx فقط
#     include_timestamps: bool = False
#     include_speaker_diarization: bool = False


class DocumentResponse(BaseModel):
    message: str
    file_id: str
    document_type: str
    status: str
    estimated_time: Optional[str] = None

class DocumentStatusResponse(BaseModel):
    status: str
    file_id: str
    result: Optional[dict] = None
    document_type: Optional[str] = None
    error: Optional[str] = None
    progress: Optional[int] = None

class AvailableDocumentsResponse(BaseModel):
    file_id: str
    available_documents: List[dict]
    total_count: int


class TranscriptionResult(BaseModel):
    text: str
    language: str
    language_name: str
    segments: Optional[List[dict]] = None
    duration: float
    confidence: float
    word_timestamps: Optional[List[dict]] = None

class LanguageDetectionResponse(BaseModel):
    file_id: str
    detection_result: dict

class SupportedLanguagesResponse(BaseModel):
    supported_languages: dict
    auto_detection: bool

class HealthResponse(BaseModel):
    status: str
    service: str
    model_loaded: bool = False

class TranscriptionRequest(BaseModel):
    file_id: str
    language: Optional[str] = "auto"
    enable_formatting: bool = True

class TranscriptionResponse(BaseModel):
    file_id: str
    text: str
    language: str
    confidence: float
    formatted_text: Optional[str] = None

class DocumentRequest(BaseModel):
    file_id: str
    document_type: str = "pdf"  # pdf, docx
    include_timestamps: bool = False
    include_speaker_diarization: bool = False


class TextFormattingRequest(BaseModel):
    text: str
    language: str = "auto"

class TermCorrectionRequest(BaseModel):
    text: str
    language: str = "auto"

class TermExtractionRequest(BaseModel):
    text: str
    language: str = "auto"

class FormattingResponse(BaseModel):
    original_text: str
    formatted_text: str
    language: str
    paragraphs: List[str]
    paragraph_count: int
    formatting_applied: List[str]

class CorrectionResponse(BaseModel):
    original_text: str
    corrected_text: str
    enhanced_text: str
    language: str
    corrections_applied: List[str]

class TermExtractionResponse(BaseModel):
    extracted_terms: List[dict]
    total_count: int



class AudioUploadResponse(BaseModel):
    file_id: str
    filename: str
    message: str
    status: str
    estimated_time: Optional[str] = None

class ProcessingStatusResponse(BaseModel):
    status: str
    file_id: str
    details: Optional[dict] = None


"""
FastAPI application for the Smart Meeting Summarizer & Action Item Extractor.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from typing import Optional, List
import logging
import uvicorn
from pydantic import BaseModel
import json
import tempfile
import os

from ..services.meeting_analyzer import MeetingAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Smart Meeting Summarizer & Action Item Extractor",
    description="AI-powered meeting analysis service",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the meeting analyzer
meeting_analyzer = MeetingAnalyzer()

# Pydantic models for request/response
class MeetingAnalysisRequest(BaseModel):
    meeting_type: str = "general"
    meeting_title: Optional[str] = None
    participants: Optional[List[str]] = None

class MeetingAnalysisResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    message: Optional[str] = None

class HealthCheckResponse(BaseModel):
    status: str
    models_loaded: bool
    available_models: dict

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Smart Meeting Summarizer & Action Item Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "models": "/models",
            "analyze_audio": "/analyze/audio",
            "analyze_transcript": "/analyze/transcript",
            "export": "/export"
        }
    }

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    try:
        available_models = meeting_analyzer.get_available_models()
        
        # Check if at least transcription is available
        transcription_available = available_models.get("transcription", {}).get("available", False)
        
        if transcription_available:
            status = "healthy"
            models_loaded = True
        else:
            status = "degraded"
            models_loaded = False
            
        return HealthCheckResponse(
            status=status,
            models_loaded=models_loaded,
            available_models=available_models
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthCheckResponse(
            status="unhealthy",
            models_loaded=False,
            available_models={}
        )

@app.get("/models", response_model=dict)
async def get_available_models():
    """Get information about available AI models."""
    try:
        models = meeting_analyzer.get_available_models()
        return {
            "success": True,
            "data": models
        }
    except Exception as e:
        logger.error(f"Failed to get available models: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/audio", response_model=MeetingAnalysisResponse)
async def analyze_audio(
    audio_file: UploadFile = File(...),
    meeting_type: str = Form("general"),
    meeting_title: Optional[str] = Form(None),
    participants: Optional[str] = Form("")
):
    """Analyze audio file and extract meeting insights."""
    try:
        logger.info(f"Received audio analysis request: file={audio_file.filename}, type={meeting_type}, title={meeting_title}, participants={participants}")
        logger.info(f"File details: content_type={audio_file.content_type}, size={audio_file.size if hasattr(audio_file, 'size') else 'unknown'}")
        
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith('audio/'):
            # Check file extension as fallback for M4A and other formats
            file_extension = audio_file.filename.split('.')[-1].lower() if audio_file.filename else ''
            audio_extensions = ['wav', 'mp3', 'm4a', 'flac', 'ogg', 'aac', 'wma']
            
            if file_extension in audio_extensions:
                logger.info(f"File type validation passed via extension: {file_extension}")
            else:
                logger.warning(f"Invalid file type: {audio_file.content_type}, extension: {file_extension}")
                raise HTTPException(
                    status_code=400, 
                    detail="Invalid file type. Please upload an audio file (WAV, MP3, M4A, FLAC, OGG, AAC, WMA)."
                )
        else:
            logger.info(f"File validation passed: {audio_file.content_type}")
        
        # Check if transcription service is available
        available_models = meeting_analyzer.get_available_models()
        if not available_models.get("transcription", {}).get("available", False):
            logger.error("Transcription service not available")
            raise HTTPException(
                status_code=503,
                detail="Transcription service is currently unavailable. Please try again later."
            )
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{audio_file.filename.split('.')[-1]}") as temp_file:
            content = await audio_file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
            logger.info(f"Created temporary file: {temp_file_path}, size: {len(content)} bytes")
        
        try:
            # Parse participants
            participant_list = [p.strip() for p in participants.split(',') if p.strip()] if participants else []
            logger.info(f"Parsed participants: {participant_list}")
            
            # Analyze meeting
            logger.info("Starting meeting analysis...")
            result = meeting_analyzer.analyze_meeting_audio(
                temp_file_path,
                meeting_type=meeting_type,
                meeting_title=meeting_title,
                participants=participant_list
            )
            
            logger.info("Meeting analysis completed successfully")
            return MeetingAnalysisResponse(
                success=True,
                data=result,
                message="Meeting analysis completed successfully"
            )
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            logger.info(f"Cleaned up temporary file: {temp_file_path}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio analysis failed: {e}")
        return MeetingAnalysisResponse(
            success=False,
            error=f"Failed to analyze audio: {str(e)}",
            message="Please check your audio file and try again"
        )

@app.post("/analyze/transcript", response_model=MeetingAnalysisResponse)
async def analyze_meeting_transcript(
    request: MeetingAnalysisRequest,
    transcript: str = Form(...)
):
    """
    Analyze meeting from text transcript.
    
    Args:
        request: Meeting analysis request parameters
        transcript: Meeting transcript text
    """
    try:
        logger.info("Analyzing meeting transcript")
        
        analysis_result = meeting_analyzer.analyze_meeting_transcript(
            transcript=transcript,
            meeting_type=request.meeting_type,
            meeting_title=request.meeting_title,
            participants=request.participants
        )
        
        return MeetingAnalysisResponse(
            success=True,
            data=analysis_result,
            message="Meeting analysis completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Transcript analysis failed: {e}")
        return MeetingAnalysisResponse(
            success=False,
            error=str(e),
            message="Failed to analyze meeting transcript"
        )

@app.post("/export")
async def export_analysis(
    analysis_data: str = Form(...),
    format: str = Form("json")
):
    """
    Export analysis results in specified format.
    
    Args:
        analysis_data: Analysis results to export (JSON string)
        format: Export format (json, txt, md)
    """
    try:
        logger.info(f"Export request received: format={format}")
        
        if format not in ["json", "txt", "md"]:
            raise HTTPException(status_code=400, detail="Unsupported format. Use: json, txt, or md")
        
        # Parse the JSON string back to dict
        try:
            analysis_dict = json.loads(analysis_data)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse analysis_data JSON: {e}")
            raise HTTPException(status_code=400, detail="Invalid analysis data format")
        
        logger.info(f"Exporting analysis in {format} format")
        exported_content = meeting_analyzer.export_analysis(analysis_dict, format)
        
        if format == "json":
            return JSONResponse(content=json.loads(exported_content))
        else:
            return PlainTextResponse(content=exported_content)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/models/change")
async def change_models(
    whisper_model: Optional[str] = Form(None),
    t5_model: Optional[str] = Form(None)
):
    """Change AI models used by the analyzer."""
    try:
        meeting_analyzer.change_models(whisper_model, t5_model)
        return {
            "success": True,
            "message": "Models changed successfully",
            "current_models": meeting_analyzer.get_available_models()
        }
    except Exception as e:
        logger.error(f"Model change failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "message": str(exc)
        }
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

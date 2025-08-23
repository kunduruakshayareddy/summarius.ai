"""
Main meeting analysis service that orchestrates transcription, summarization, and action item extraction.
"""
import os
import tempfile
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import json

from ..models.transcription import WhisperTranscriber
from ..models.summarizer import MeetingSummarizer
from ..models.action_extractor import ActionItemExtractor

logger = logging.getLogger(__name__)

class MeetingAnalyzer:
    """
    Main service that coordinates all meeting analysis components.
    """
    
    def __init__(self, 
                 whisper_model: str = "base",
                 t5_model: str = "t5-base",
                 action_model_path: Optional[str] = None):
        """
        Initialize the meeting analyzer with all components.
        
        Args:
            whisper_model: Whisper model size
            t5_model: T5 model name
            action_model_path: Path to pre-trained action extraction model
        """
        try:
            self.transcriber = WhisperTranscriber(model_size=whisper_model)
            logger.info("WhisperTranscriber initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize WhisperTranscriber: {e}")
            self.transcriber = None
        
        try:
            self.summarizer = MeetingSummarizer(model_name=t5_model)
            logger.info("MeetingSummarizer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize MeetingSummarizer: {e}")
            self.summarizer = None
        
        try:
            self.action_extractor = ActionItemExtractor(model_path=action_model_path)
            logger.info("ActionItemExtractor initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ActionItemExtractor: {e}")
            self.action_extractor = None
        
        logger.info("MeetingAnalyzer initialized successfully")
    
    def _basic_summary(self, text: str, meeting_type: str = "general") -> Dict[str, Any]:
        """Basic text summarization when AI models are not available."""
        try:
            # Simple rule-based summarization
            sentences = text.split('.')
            sentences = [s.strip() for s in sentences if s.strip()]
            
            # Take first few sentences as summary
            summary_text = '. '.join(sentences[:3])
            if len(summary_text) > 200:
                summary_text = summary_text[:200] + '...'
            
            return {
                "main_summary": summary_text,
                "key_points": sentences[:5],
                "action_items": [],
                "metadata": {
                    "compression_ratio": len(summary_text) / len(text) if len(text) > 0 else 0,
                    "method": "basic-rule-based"
                }
            }
        except Exception as e:
            logger.error(f"Basic summary failed: {e}")
            return {
                "main_summary": text[:200] + '...' if len(text) > 200 else text,
                "key_points": [],
                "action_items": [],
                "metadata": {
                    "compression_ratio": 0.5,
                    "method": "basic-fallback"
                }
            }
    
    def _basic_action_extraction(self, text: str) -> List[Dict[str, Any]]:
        """Basic action item extraction using pattern matching when AI models are not available."""
        try:
            action_items = []
            
            # Simple pattern matching for action items
            action_patterns = [
                r'(\w+)\s+(?:will|should|must|needs? to|has to)\s+([^.!?]+)',
                r'(\w+)\s+is\s+(?:responsible|accountable)\s+for\s+([^.!?]+)',
                r'(\w+)\s+take[s]?\s+(?:on|over)\s+([^.!?]+)',
                r'(\w+)\s+handle[s]?\s+([^.!?]+)'
            ]
            
            import re
            for pattern in action_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for assignee, action in matches:
                    action_items.append({
                        "assignee": assignee.strip(),
                        "action": action.strip(),
                        "priority": "medium",
                        "type": "task_assignment"
                    })
            
            return action_items[:10]  # Limit to 10 items
            
        except Exception as e:
            logger.error(f"Basic action extraction failed: {e}")
            return []
    
    def analyze_meeting_audio(self, 
                             audio_file_path: str,
                             meeting_type: str = "general",
                             meeting_title: Optional[str] = None,
                             participants: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Complete meeting analysis from audio file.
        
        Args:
            audio_file_path: Path to audio file
            meeting_type: Type of meeting
            meeting_title: Optional meeting title
            participants: Optional list of participants
            
        Returns:
            Complete meeting analysis results
        """
        try:
            logger.info(f"Starting complete meeting analysis for: {audio_file_path}")
            
            # Step 1: Transcribe audio
            if self.transcriber is None:
                raise Exception("Transcription service not available")
                
            logger.info("Step 1: Transcribing audio...")
            transcription_result = self.transcriber.transcribe_audio_file(audio_file_path)
            
            # Step 2: Generate summary
            if self.summarizer is None:
                logger.warning("Summarizer not available, using basic text processing")
                summary_result = self._basic_summary(transcription_result["text"], meeting_type)
            else:
                logger.info("Step 2: Generating meeting summary...")
                summary_result = self.summarizer.summarize_meeting_transcript(
                    transcription_result["text"], 
                    meeting_type
                )
            
            # Step 3: Extract action items
            if self.action_extractor is None:
                logger.warning("Action extractor not available, using basic pattern matching")
                action_items = self._basic_action_extraction(transcription_result["text"])
            else:
                logger.info("Step 3: Extracting action items...")
                action_items = self.action_extractor.extract_action_items(transcription_result["text"])
            
            # Step 4: Compile final results
            analysis_result = {
                "meeting_info": {
                    "title": meeting_title or f"Meeting on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    "type": meeting_type,
                    "participants": participants or [],
                    "duration": transcription_result.get("duration", 0),
                    "analyzed_at": datetime.now().isoformat()
                },
                "transcription": {
                    "text": transcription_result["text"],
                    "language": transcription_result.get("language", "en"),
                    "confidence": transcription_result.get("confidence", 0),
                    "segments": transcription_result.get("segments", [])
                },
                "summary": summary_result,
                "action_items": action_items,
                "statistics": {
                    "transcription_confidence": transcription_result.get("confidence", 0),
                    "summary_compression_ratio": summary_result.get("metadata", {}).get("compression_ratio", 0),
                    "action_items_count": len(action_items),
                    "high_priority_actions": len([item for item in action_items if item.get("priority") == "high"]),
                    "medium_priority_actions": len([item for item in action_items if item.get("priority") == "medium"]),
                    "low_priority_actions": len([item for item in action_items if item.get("priority") == "low"])
                }
            }
            
            logger.info("Meeting analysis completed successfully")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Meeting analysis failed: {e}")
            raise
    
    def analyze_meeting_transcript(self, 
                                  transcript: str,
                                  meeting_type: str = "general",
                                  meeting_title: Optional[str] = None,
                                  participants: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Analyze meeting from existing transcript (skip transcription step).
        
        Args:
            transcript: Meeting transcript text
            meeting_type: Type of meeting
            meeting_title: Optional meeting title
            participants: Optional list of participants
            
        Returns:
            Meeting analysis results
        """
        try:
            logger.info("Starting meeting analysis from transcript")
            
            # Generate summary
            summary_result = self.summarizer.summarize_meeting_transcript(transcript, meeting_type)
            
            # Extract action items
            action_items = self.action_extractor.extract_action_items(transcript)
            
            # Compile results
            analysis_result = {
                "meeting_info": {
                    "title": meeting_title or f"Meeting on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    "type": meeting_type,
                    "participants": participants or [],
                    "analyzed_at": datetime.now().isoformat()
                },
                "transcript": transcript,
                "summary": summary_result,
                "action_items": action_items,
                "statistics": {
                    "summary_compression_ratio": summary_result.get("metadata", {}).get("compression_ratio", 0),
                    "action_items_count": len(action_items),
                    "high_priority_actions": len([item for item in action_items if item.get("priority") == "high"]),
                    "medium_priority_actions": len([item for item in action_items if item.get("priority") == "medium"]),
                    "low_priority_actions": len([item for item in action_items if item.get("priority") == "low"])
                }
            }
            
            logger.info("Meeting analysis from transcript completed")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Meeting analysis from transcript failed: {e}")
            raise
    
    def analyze_audio_bytes(self, 
                           audio_bytes: bytes,
                           file_extension: str = "wav",
                           meeting_type: str = "general",
                           meeting_title: Optional[str] = None,
                           participants: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Analyze meeting from audio bytes (e.g., from web upload).
        
        Args:
            audio_bytes: Raw audio data
            file_extension: Audio file extension
            meeting_type: Type of meeting
            meeting_title: Optional meeting title
            participants: Optional list of participants
            
        Returns:
            Complete meeting analysis results
        """
        try:
            logger.info("Starting meeting analysis from audio bytes")
            
            # Transcribe audio bytes
            transcription_result = self.transcriber.transcribe_audio_bytes(audio_bytes, file_extension)
            
            # Generate summary
            summary_result = self.summarizer.summarize_meeting_transcript(
                transcription_result["text"], 
                meeting_type
            )
            
            # Extract action items
            action_items = self.action_extractor.extract_action_items(transcription_result["text"])
            
            # Compile results
            analysis_result = {
                "meeting_info": {
                    "title": meeting_title or f"Meeting on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    "type": meeting_type,
                    "participants": participants or [],
                    "duration": transcription_result.get("duration", 0),
                    "analyzed_at": datetime.now().isoformat()
                },
                "transcription": {
                    "text": transcription_result["text"],
                    "language": transcription_result.get("language", "en"),
                    "confidence": transcription_result.get("confidence", 0),
                    "segments": transcription_result.get("segments", [])
                },
                "summary": summary_result,
                "action_items": action_items,
                "statistics": {
                    "transcription_confidence": transcription_result.get("confidence", 0),
                    "summary_compression_ratio": summary_result.get("metadata", {}).get("compression_ratio", 0),
                    "action_items_count": len(action_items),
                    "high_priority_actions": len([item for item in action_items if item.get("priority") == "high"]),
                    "medium_priority_actions": len([item for item in action_items if item.get("priority") == "medium"]),
                    "low_priority_actions": len([item for item in action_items if item.get("priority") == "low"])
                }
            }
            
            logger.info("Meeting analysis from audio bytes completed")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Meeting analysis from audio bytes failed: {e}")
            raise
    
    def export_analysis(self, analysis_result: Dict[str, Any], format: str = "json") -> str:
        """
        Export analysis results in specified format.
        
        Args:
            analysis_result: Analysis results to export
            format: Export format ('json', 'txt', 'md')
            
        Returns:
            Exported content as string
        """
        try:
            if format.lower() == "json":
                return json.dumps(analysis_result, indent=2, ensure_ascii=False)
            
            elif format.lower() == "txt":
                return self._export_as_text(analysis_result)
            
            elif format.lower() == "md":
                return self._export_as_markdown(analysis_result)
            
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            logger.error(f"Export failed: {e}")
            raise
    
    def _export_as_text(self, analysis_result: Dict[str, Any]) -> str:
        """Export analysis results as plain text."""
        lines = []
        
        # Meeting info
        meeting_info = analysis_result.get("meeting_info", {})
        lines.append(f"MEETING ANALYSIS REPORT")
        lines.append("=" * 50)
        lines.append(f"Title: {meeting_info.get('title', 'N/A')}")
        lines.append(f"Type: {meeting_info.get('type', 'N/A')}")
        lines.append(f"Date: {meeting_info.get('analyzed_at', 'N/A')}")
        lines.append(f"Participants: {', '.join(meeting_info.get('participants', []))}")
        lines.append("")
        
        # Summary
        summary = analysis_result.get("summary", {})
        lines.append("SUMMARY")
        lines.append("-" * 20)
        lines.append(summary.get("main_summary", "No summary available"))
        lines.append("")
        
        # Key points
        key_points = summary.get("key_points", [])
        if key_points:
            lines.append("KEY POINTS")
            lines.append("-" * 20)
            for i, point in enumerate(key_points, 1):
                lines.append(f"{i}. {point}")
            lines.append("")
        
        # Action items
        action_items = analysis_result.get("action_items", [])
        if action_items:
            lines.append("ACTION ITEMS")
            lines.append("-" * 20)
            for i, item in enumerate(action_items, 1):
                lines.append(f"{i}. {item.get('assignee', 'Unknown')}: {item.get('action', 'N/A')}")
                lines.append(f"   Priority: {item.get('priority', 'N/A')}, Status: {item.get('status', 'N/A')}")
            lines.append("")
        
        # Statistics
        stats = analysis_result.get("statistics", {})
        lines.append("STATISTICS")
        lines.append("-" * 20)
        lines.append(f"Action items found: {stats.get('action_items_count', 0)}")
        lines.append(f"High priority: {stats.get('high_priority_actions', 0)}")
        lines.append(f"Medium priority: {stats.get('medium_priority_actions', 0)}")
        lines.append(f"Low priority: {stats.get('low_priority_actions', 0)}")
        
        return "\n".join(lines)
    
    def _export_as_markdown(self, analysis_result: Dict[str, Any]) -> str:
        """Export analysis results as markdown."""
        lines = []
        
        # Meeting info
        meeting_info = analysis_result.get("meeting_info", {})
        lines.append(f"# Meeting Analysis Report")
        lines.append("")
        lines.append(f"**Title:** {meeting_info.get('title', 'N/A')}  ")
        lines.append(f"**Type:** {meeting_info.get('type', 'N/A')}  ")
        lines.append(f"**Date:** {meeting_info.get('analyzed_at', 'N/A')}  ")
        lines.append(f"**Participants:** {', '.join(meeting_info.get('participants', []))}  ")
        lines.append("")
        
        # Summary
        summary = analysis_result.get("summary", {})
        lines.append("## Summary")
        lines.append("")
        lines.append(summary.get("main_summary", "No summary available"))
        lines.append("")
        
        # Key points
        key_points = summary.get("key_points", [])
        if key_points:
            lines.append("## Key Points")
            lines.append("")
            for point in key_points:
                lines.append(f"- {point}")
            lines.append("")
        
        # Action items
        action_items = analysis_result.get("action_items", [])
        if action_items:
            lines.append("## Action Items")
            lines.append("")
            for item in action_items:
                lines.append(f"### {item.get('assignee', 'Unknown')}")
                lines.append(f"**Action:** {item.get('action', 'N/A')}  ")
                lines.append(f"**Priority:** {item.get('priority', 'N/A')}  ")
                lines.append(f"**Status:** {item.get('status', 'N/A')}  ")
                lines.append("")
        
        # Statistics
        stats = analysis_result.get("statistics", {})
        lines.append("## Statistics")
        lines.append("")
        lines.append(f"- **Action items found:** {stats.get('action_items_count', 0)}")
        lines.append(f"- **High priority:** {stats.get('high_priority_actions', 0)}")
        lines.append(f"- **Medium priority:** {stats.get('medium_priority_actions', 0)}")
        lines.append(f"- **Low priority:** {stats.get('low_priority_actions', 0)}")
        
        return "\n".join(lines)
    
    def get_available_models(self) -> Dict[str, Any]:
        """Get information about available AI models."""
        models_info = {
            "transcription": {
                "available": self.transcriber is not None,
                "model": "whisper-base" if self.transcriber else "not available",
                "status": "ready" if self.transcriber else "failed"
            },
            "summarization": {
                "available": self.summarizer is not None,
                "model": "t5-base" if self.summarizer else "fallback-rule-based",
                "status": "ready" if self.summarizer else "fallback"
            },
            "action_extraction": {
                "available": self.action_extractor is not None,
                "model": "custom-ml" if self.action_extractor else "fallback-patterns",
                "status": "ready" if self.action_extractor else "fallback"
            }
        }
        
        return models_info
    
    def change_models(self, whisper_model: Optional[str] = None, t5_model: Optional[str] = None):
        """
        Change models used by the analyzer.
        
        Args:
            whisper_model: New Whisper model size
            t5_model: New T5 model name
        """
        if whisper_model:
            self.transcriber.change_model(whisper_model)
        
        if t5_model:
            self.summarizer.change_model(t5_model)
        
        logger.info("Models changed successfully")

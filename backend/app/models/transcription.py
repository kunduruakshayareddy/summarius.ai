"""
Transcription service using OpenAI Whisper for speech-to-text conversion.
"""
import os
import tempfile
import whisper
from typing import Optional, Dict, Any
from pydub import AudioSegment
import logging

logger = logging.getLogger(__name__)

class WhisperTranscriber:
    """
    Speech-to-text transcription using OpenAI Whisper models.
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the Whisper transcriber.
        
        Args:
            model_size: Size of the Whisper model ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model_size = model_size
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe_audio_file(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Transcribe an audio file to text.
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            Dictionary containing transcription results
        """
        try:
            logger.info(f"Transcribing audio file: {audio_file_path}")
            
            # Check if we need to convert the audio format
            file_extension = audio_file_path.split('.')[-1].lower()
            if file_extension in ['m4a', 'aac', 'mp4']:
                logger.info(f"Converting {file_extension} file to WAV format for Whisper")
                converted_path = self._convert_audio_to_wav(audio_file_path)
                try:
                    result = self.model.transcribe(converted_path)
                finally:
                    # Clean up converted file
                    if os.path.exists(converted_path):
                        os.unlink(converted_path)
            else:
                # Load and preprocess audio
                audio = self._load_audio(audio_file_path)
                
                # Transcribe using Whisper
                result = self.model.transcribe(audio_file_path)
            
            # Process and format results
            transcription_data = {
                "text": result["text"],
                "segments": result.get("segments", []),
                "language": result.get("language", "en"),
                "confidence": self._calculate_confidence(result.get("segments", [])),
                "duration": self._get_audio_duration(audio_file_path)
            }
            
            logger.info(f"Transcription completed. Text length: {len(result['text'])}")
            return transcription_data
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise
    
    def transcribe_audio_bytes(self, audio_bytes: bytes, file_extension: str = "wav") -> Dict[str, Any]:
        """
        Transcribe audio from bytes (e.g., from web upload).
        
        Args:
            audio_bytes: Raw audio data
            file_extension: Audio file extension
            
        Returns:
            Dictionary containing transcription results
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=f".{file_extension}", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_file_path = temp_file.name
            
            try:
                return self.transcribe_audio_file(temp_file_path)
            finally:
                # Clean up temporary file
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"Transcription from bytes failed: {e}")
            raise
    
    def _load_audio(self, audio_file_path: str) -> AudioSegment:
        """
        Load audio file and convert to appropriate format.
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            AudioSegment object
        """
        try:
            audio = AudioSegment.from_file(audio_file_path)
            
            # Convert to mono if stereo
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Convert to 16kHz sample rate (Whisper works best with this)
            if audio.frame_rate != 16000:
                audio = audio.set_frame_rate(16000)
            
            return audio
            
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            raise
    
    def _convert_audio_to_wav(self, audio_file_path: str) -> str:
        """Convert audio file to WAV format for Whisper processing."""
        try:
            from pydub import AudioSegment
            
            # Load audio file
            if audio_file_path.endswith('.m4a'):
                audio = AudioSegment.from_file(audio_file_path, format="m4a")
            elif audio_file_path.endswith('.aac'):
                audio = AudioSegment.from_file(audio_file_path, format="aac")
            elif audio_file_path.endswith('.mp4'):
                audio = AudioSegment.from_file(audio_file_path, format="mp4")
            else:
                raise ValueError(f"Unsupported audio format: {audio_file_path}")
            
            # Convert to WAV
            wav_path = audio_file_path.rsplit('.', 1)[0] + '_converted.wav'
            audio.export(wav_path, format="wav")
            
            logger.info(f"Converted audio to WAV: {wav_path}")
            return wav_path
            
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            # Fallback: try to use original file
            return audio_file_path
    
    def _calculate_confidence(self, segments: list) -> float:
        """
        Calculate overall confidence score from segments.
        
        Args:
            segments: List of transcription segments
            
        Returns:
            Average confidence score
        """
        if not segments:
            return 0.0
        
        # Extract confidence scores if available
        confidence_scores = []
        for segment in segments:
            if "avg_logprob" in segment:
                # Convert log probability to confidence (0-1)
                confidence = min(1.0, max(0.0, (segment["avg_logprob"] + 1) / 2))
                confidence_scores.append(confidence)
        
        if confidence_scores:
            return sum(confidence_scores) / len(confidence_scores)
        
        return 0.5  # Default confidence if scores not available
    
    def _get_audio_duration(self, audio_file_path: str) -> float:
        """
        Get audio duration in seconds.
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            Duration in seconds
        """
        try:
            audio = AudioSegment.from_file(audio_file_path)
            return len(audio) / 1000.0  # Convert milliseconds to seconds
        except Exception as e:
            logger.warning(f"Could not determine audio duration: {e}")
            return 0.0
    
    def get_available_models(self) -> list:
        """Get list of available Whisper model sizes."""
        return ["tiny", "base", "small", "medium", "large"]
    
    def change_model(self, model_size: str):
        """
        Change to a different Whisper model size.
        
        Args:
            model_size: New model size
        """
        if model_size not in self.get_available_models():
            raise ValueError(f"Invalid model size: {model_size}")
        
        logger.info(f"Changing Whisper model to: {model_size}")
        self.model_size = model_size
        self._load_model()

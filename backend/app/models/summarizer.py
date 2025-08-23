"""
Text summarization service using T5 models for meeting content summarization.
"""
import torch
from transformers import T5Tokenizer, T5ForConditionalGeneration
from typing import Dict, Any, List, Optional
import logging
import re

logger = logging.getLogger(__name__)

class MeetingSummarizer:
    """
    Text summarization using T5 models, specifically fine-tuned for meeting content.
    """
    
    def __init__(self, model_name: str = "t5-base"):
        """
        Initialize the summarizer with a T5 model.
        
        Args:
            model_name: Name of the T5 model to use
        """
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.use_fallback = False
        self._load_model()
    
    def _load_model(self):
        """Load the T5 model and tokenizer."""
        try:
            logger.info(f"Loading T5 model: {self.model_name}")
            from transformers import T5Tokenizer, T5ForConditionalGeneration
            
            self.tokenizer = T5Tokenizer.from_pretrained(self.model_name)
            self.model = T5ForConditionalGeneration.from_pretrained(self.model_name)
            
            # Set model to evaluation mode
            self.model.eval()
            
            logger.info("T5 model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load T5 model: {e}")
            logger.info("Falling back to rule-based summarization")
            self.use_fallback = True
    
    def summarize_text(self, text: str, max_length: int = 150, min_length: int = 50) -> Dict[str, Any]:
        """
        Generate a summary of the input text.
        
        Args:
            text: Input text to summarize
            max_length: Maximum length of the summary
            min_length: Minimum length of the summary
            
        Returns:
            Dictionary containing the summary and metadata
        """
        try:
            logger.info(f"Generating summary for text of length: {len(text)}")
            
            if self.use_fallback:
                return self._fallback_summarize(text, max_length, min_length)
            
            # Preprocess text
            processed_text = self._preprocess_text(text)
            
            # Tokenize input
            inputs = self.tokenizer.encode(
                processed_text,
                max_length=512,
                truncation=True,
                return_tensors="pt"
            )
            
            # Generate summary
            with torch.no_grad():
                summary_ids = self.model.generate(
                    inputs,
                    max_length=max_length,
                    min_length=min_length,
                    length_penalty=2.0,
                    num_beams=4,
                    early_stopping=True,
                    no_repeat_ngram_size=3
                )
            
            # Decode summary
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Post-process summary
            summary = self._postprocess_summary(summary)
            
            result = {
                "summary": summary,
                "original_length": len(text),
                "summary_length": len(summary),
                "compression_ratio": len(summary) / len(text) if len(text) > 0 else 0,
                "model_used": self.model_name
            }
            
            logger.info(f"Summary generated successfully. Length: {len(summary)}")
            return result
            
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            logger.info("Falling back to rule-based summarization")
            return self._fallback_summarize(text, max_length, min_length)
    
    def _fallback_summarize(self, text: str, max_length: int = 150, min_length: int = 50) -> Dict[str, Any]:
        """
        Fallback summarization using rule-based approach when T5 model is not available.
        
        Args:
            text: Input text to summarize
            max_length: Maximum length of the summary
            min_length: Minimum length of the summary
            
        Returns:
            Dictionary containing the summary and metadata
        """
        try:
            logger.info("Using fallback rule-based summarization")
            
            # Split text into sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            # Simple rule-based summarization
            # Take first few sentences and key phrases
            summary_sentences = sentences[:3]  # Take first 3 sentences
            
            # Add some key phrases if available
            key_phrases = self._extract_key_phrases(text)
            if key_phrases:
                summary_sentences.extend(key_phrases[:2])
            
            # Join and limit length
            summary = '. '.join(summary_sentences)
            if len(summary) > max_length:
                summary = summary[:max_length] + '...'
            
            result = {
                "summary": summary,
                "original_length": len(text),
                "summary_length": len(summary),
                "compression_ratio": len(summary) / len(text) if len(text) > 0 else 0,
                "model_used": "fallback-rule-based"
            }
            
            logger.info(f"Fallback summary generated successfully. Length: {len(summary)}")
            return result
            
        except Exception as e:
            logger.error(f"Fallback summarization failed: {e}")
            # Return a basic summary
            basic_summary = text[:max_length] + '...' if len(text) > max_length else text
            return {
                "summary": basic_summary,
                "original_length": len(text),
                "summary_length": len(basic_summary),
                "compression_ratio": len(basic_summary) / len(text) if len(text) > 0 else 0,
                "model_used": "basic-fallback"
            }
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text using simple heuristics."""
        phrases = []
        
        # Look for action words and important phrases
        action_words = ['will', 'should', 'must', 'need to', 'going to', 'plan to', 'decided', 'agreed']
        
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if any(word in sentence.lower() for word in action_words):
                # Extract the phrase around the action word
                for word in action_words:
                    if word in sentence.lower():
                        start = sentence.lower().find(word)
                        if start >= 0:
                            phrase = sentence[max(0, start-20):start+50]
                            if len(phrase) > 10:
                                phrases.append(phrase.strip())
                        break
        
        return phrases[:3]  # Return top 3 phrases
    
    def summarize_meeting_transcript(self, transcript: str, meeting_type: str = "general") -> Dict[str, Any]:
        """
        Generate a structured meeting summary with key points.
        
        Args:
            transcript: Meeting transcript text
            meeting_type: Type of meeting (e.g., 'standup', 'planning', 'review')
            
        Returns:
            Dictionary containing structured meeting summary
        """
        try:
            # Generate main summary
            main_summary = self.summarize_text(transcript, max_length=200, min_length=100)
            
            # Extract key points based on meeting type
            key_points = self._extract_key_points(transcript, meeting_type)
            
            # Generate action items summary
            action_items_summary = self._extract_action_items(transcript)
            
            result = {
                "main_summary": main_summary["summary"],
                "key_points": key_points,
                "action_items": action_items_summary,
                "meeting_type": meeting_type,
                "metadata": {
                    "original_length": len(transcript),
                    "summary_length": len(main_summary["summary"]),
                    "compression_ratio": main_summary["compression_ratio"],
                    "model_used": self.model_name
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Meeting summary generation failed: {e}")
            raise
    
    def _preprocess_text(self, text: str) -> str:
        """
        Preprocess text for summarization.
        
        Args:
            text: Raw input text
            
        Returns:
            Preprocessed text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove special characters that might interfere with summarization
        text = re.sub(r'[^\w\s\.\,\!\?\-\:]', '', text)
        
        # Ensure text starts with a proper prefix for T5
        if not text.startswith("summarize:"):
            text = f"summarize: {text}"
        
        return text
    
    def _postprocess_summary(self, summary: str) -> str:
        """
        Post-process the generated summary.
        
        Args:
            summary: Raw generated summary
            
        Returns:
            Processed summary
        """
        # Remove the "summarize:" prefix if present
        summary = re.sub(r'^summarize:\s*', '', summary)
        
        # Capitalize first letter
        if summary:
            summary = summary[0].upper() + summary[1:]
        
        # Ensure proper sentence ending
        if summary and not summary.endswith(('.', '!', '?')):
            summary += '.'
        
        return summary
    
    def _extract_key_points(self, transcript: str, meeting_type: str) -> List[str]:
        """
        Extract key points from the transcript based on meeting type.
        
        Args:
            transcript: Meeting transcript
            meeting_type: Type of meeting
            
        Returns:
            List of key points
        """
        key_points = []
        
        # Simple rule-based extraction (can be enhanced with ML later)
        sentences = re.split(r'[.!?]+', transcript)
        
        # Look for sentences with key phrases
        key_phrases = [
            "decided", "agreed", "concluded", "important", "key", "critical",
            "blocked", "issue", "problem", "solution", "next steps", "deadline"
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:  # Filter out very short sentences
                for phrase in key_phrases:
                    if phrase.lower() in sentence.lower():
                        key_points.append(sentence)
                        break
        
        # Limit to top 5 key points
        return key_points[:5]
    
    def _extract_action_items(self, transcript: str) -> List[Dict[str, str]]:
        """
        Extract action items from the transcript.
        
        Args:
            transcript: Meeting transcript
            
        Returns:
            List of action items with assignee and description
        """
        action_items = []
        
        # Look for action item patterns
        action_patterns = [
            r'(\w+)\s+will\s+([^.!?]+)',
            r'(\w+)\s+to\s+([^.!?]+)',
            r'(\w+)\s+needs\s+to\s+([^.!?]+)',
            r'(\w+)\s+should\s+([^.!?]+)',
            r'(\w+)\s+must\s+([^.!?]+)'
        ]
        
        for pattern in action_patterns:
            matches = re.finditer(pattern, transcript, re.IGNORECASE)
            for match in matches:
                assignee = match.group(1).strip()
                action = match.group(2).strip()
                
                # Clean up the action description
                action = re.sub(r'^(to|will|needs to|should|must)\s+', '', action, flags=re.IGNORECASE)
                
                if len(action) > 10:  # Filter out very short actions
                    action_items.append({
                        "assignee": assignee,
                        "action": action,
                        "status": "pending"
                    })
        
        return action_items
    
    def get_available_models(self) -> List[str]:
        """Get list of available T5 models."""
        return [
            "t5-small",
            "t5-base", 
            "t5-large",
            "t5-3b",
            "t5-11b"
        ]
    
    def change_model(self, model_name: str):
        """
        Change to a different T5 model.
        
        Args:
            model_name: New model name
        """
        if model_name not in self.get_available_models():
            raise ValueError(f"Invalid model name: {model_name}")
        
        logger.info(f"Changing T5 model to: {model_name}")
        self.model_name = model_name
        self._load_model()

"""
Action Item Extraction service using custom ML models to identify and classify action items.
"""
import re
import spacy
from typing import Dict, Any, List, Optional, Tuple
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import pickle
import os
import json

logger = logging.getLogger(__name__)

class ActionItemExtractor:
    """
    ML-powered action item extraction from meeting transcripts.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize the action item extractor.
        
        Args:
            model_path: Path to pre-trained model (optional)
        """
        self.nlp = None
        self.classifier = None
        self.vectorizer = None
        self.action_patterns = self._load_action_patterns()
        self._load_spacy_model()
        self._load_or_create_classifier(model_path)
    
    def _load_spacy_model(self):
        """Load spaCy NLP model."""
        try:
            # Try to load English model, fallback to basic if not available
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("English spaCy model not found. Using basic model.")
                self.nlp = spacy.load("en_core_web_sm", disable=["ner", "parser"])
            
            logger.info("spaCy model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load spaCy model: {e}")
            logger.info("Using fallback pattern-based extraction only")
            # Create a basic pipeline if spaCy fails
            self.nlp = None
    
    def _load_action_patterns(self) -> List[Dict[str, Any]]:
        """Load predefined action item patterns."""
        return [
            {
                "name": "task_assignment",
                "patterns": [
                    r'(\w+)\s+(?:will|should|must|needs? to|has to)\s+([^.!?]+)',
                    r'(\w+)\s+is\s+(?:responsible|accountable)\s+for\s+([^.!?]+)',
                    r'(\w+)\s+take[s]?\s+(?:on|over)\s+([^.!?]+)',
                    r'(\w+)\s+handle[s]?\s+([^.!?]+)'
                ],
                "priority": "high"
            },
            {
                "name": "deadline_mention",
                "patterns": [
                    r'(\w+)\s+(?:by|before|until)\s+([^.!?]+)',
                    r'(\w+)\s+due\s+(?:on|by)\s+([^.!?]+)',
                    r'(\w+)\s+deadline\s+([^.!?]+)'
                ],
                "priority": "high"
            },
            {
                "name": "follow_up",
                "patterns": [
                    r'(\w+)\s+follow\s+up\s+(?:on|with)\s+([^.!?]+)',
                    r'(\w+)\s+check\s+(?:on|with)\s+([^.!?]+)',
                    r'(\w+)\s+review\s+([^.!?]+)'
                ],
                "priority": "medium"
            },
            {
                "name": "decision_making",
                "patterns": [
                    r'(\w+)\s+decide[s]?\s+(?:on|about)\s+([^.!?]+)',
                    r'(\w+)\s+make[s]?\s+(?:a\s+)?decision\s+(?:on|about)\s+([^.!?]+)',
                    r'(\w+)\s+choose[s]?\s+([^.!?]+)'
                ],
                "priority": "medium"
            }
        ]
    
    def _load_or_create_classifier(self, model_path: Optional[str] = None):
        """Load pre-trained classifier or create a new one."""
        if model_path and os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    model_data = pickle.load(f)
                    self.classifier = model_data['classifier']
                    self.vectorizer = model_data['vectorizer']
                logger.info(f"Loaded pre-trained classifier from {model_path}")
            except Exception as e:
                logger.warning(f"Failed to load pre-trained classifier: {e}")
                self._create_classifier()
        else:
            self._create_classifier()
    
    def _create_classifier(self):
        """Create a new classifier with basic training data."""
        logger.info("Creating new action item classifier")
        
        # Basic training data for action item detection
        training_data = [
            # Positive examples (action items)
            ("John will review the proposal", 1),
            ("Sarah needs to send the email", 1),
            ("Mike should update the documentation", 1),
            ("Team must complete the task by Friday", 1),
            ("Alice is responsible for the report", 1),
            
            # Negative examples (not action items)
            ("The meeting was productive", 0),
            ("We discussed the project timeline", 0),
            ("The team agreed on the approach", 0),
            ("The presentation went well", 0),
            ("We reviewed the budget", 0)
        ]
        
        texts, labels = zip(*training_data)
        
        # Create and train the classifier
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.classifier = MultinomialNB()
        
        # Transform text to features
        X = self.vectorizer.fit_transform(texts)
        
        # Train the classifier
        self.classifier.fit(X, labels)
        
        logger.info("Classifier created and trained with basic data")
    
    def extract_action_items(self, transcript: str) -> List[Dict[str, Any]]:
        """
        Extract action items from meeting transcript.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            List of extracted action items
        """
        try:
            logger.info(f"Extracting action items from transcript of length: {len(transcript)}")
            
            # Split transcript into sentences
            sentences = self._split_into_sentences(transcript)
            
            action_items = []
            
            for sentence in sentences:
                # Check if sentence contains action item patterns
                action_item = self._extract_from_patterns(sentence)
                
                if action_item:
                    # Validate using ML classifier
                    if self._classify_as_action_item(sentence):
                        action_item["confidence"] = self._calculate_confidence(sentence)
                        action_item["sentence"] = sentence
                        action_items.append(action_item)
            
            # Remove duplicates and sort by priority
            action_items = self._deduplicate_and_sort(action_items)
            
            logger.info(f"Extracted {len(action_items)} action items")
            return action_items
            
        except Exception as e:
            logger.error(f"Action item extraction failed: {e}")
            raise
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences using spaCy or regex fallback."""
        if self.nlp:
            doc = self.nlp(text)
            return [sent.text.strip() for sent in doc.sents]
        else:
            # Fallback to regex-based sentence splitting
            sentences = re.split(r'[.!?]+', text)
            return [s.strip() for s in sentences if s.strip()]
    
    def _extract_from_patterns(self, sentence: str) -> Optional[Dict[str, Any]]:
        """Extract action item information using pattern matching."""
        for pattern_group in self.action_patterns:
            for pattern in pattern_group["patterns"]:
                match = re.search(pattern, sentence, re.IGNORECASE)
                if match:
                    assignee = match.group(1).strip()
                    action = match.group(2).strip()
                    
                    # Clean up action description
                    action = self._clean_action_description(action)
                    
                    if len(action) > 5:  # Filter out very short actions
                        return {
                            "assignee": assignee,
                            "action": action,
                            "type": pattern_group["name"],
                            "priority": pattern_group["priority"],
                            "status": "pending"
                        }
        
        return None
    
    def _clean_action_description(self, action: str) -> str:
        """Clean and normalize action description."""
        # Remove common prefixes
        prefixes_to_remove = [
            r'^(to|will|should|must|needs? to|has to|is|are)\s+',
            r'^(responsible|accountable)\s+for\s+',
            r'^(take[s]?\s+(?:on|over)|handle[s]?)\s+'
        ]
        
        for prefix in prefixes_to_remove:
            action = re.sub(prefix, '', action, flags=re.IGNORECASE)
        
        # Clean up extra whitespace
        action = re.sub(r'\s+', ' ', action.strip())
        
        return action
    
    def _classify_as_action_item(self, sentence: str) -> bool:
        """Use ML classifier to determine if sentence contains an action item."""
        try:
            if not self.classifier or not self.vectorizer:
                return True  # Default to True if classifier not available
            
            # Transform sentence to features
            X = self.vectorizer.transform([sentence])
            
            # Predict
            prediction = self.classifier.predict(X)[0]
            probability = self.classifier.predict_proba(X)[0].max()
            
            # Return True if classified as action item with reasonable confidence
            return prediction == 1 and probability > 0.3
            
        except Exception as e:
            logger.warning(f"Classification failed: {e}")
            return True  # Default to True on error
    
    def _calculate_confidence(self, sentence: str) -> float:
        """Calculate confidence score for extracted action item."""
        confidence = 0.5  # Base confidence
        
        # Boost confidence based on pattern strength
        if any(re.search(pattern, sentence, re.IGNORECASE) 
               for pattern in [r'will\s+', r'must\s+', r'needs?\s+to\s+']):
            confidence += 0.2
        
        # Boost confidence for deadline mentions
        if re.search(r'(by|before|until|due|deadline)', sentence, re.IGNORECASE):
            confidence += 0.15
        
        # Boost confidence for specific assignees (names vs pronouns)
        if re.match(r'^[A-Z][a-z]+', sentence):
            confidence += 0.1
        
        # Reduce confidence for very long sentences
        if len(sentence) > 100:
            confidence -= 0.1
        
        return min(1.0, max(0.0, confidence))
    
    def _deduplicate_and_sort(self, action_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicates and sort by priority and confidence."""
        # Remove duplicates based on assignee and action
        seen = set()
        unique_items = []
        
        for item in action_items:
            key = (item["assignee"].lower(), item["action"].lower())
            if key not in seen:
                seen.add(key)
                unique_items.append(item)
        
        # Sort by priority and confidence
        priority_order = {"high": 3, "medium": 2, "low": 1}
        
        unique_items.sort(
            key=lambda x: (priority_order.get(x.get("priority", "low"), 1), 
                          x.get("confidence", 0)),
            reverse=True
        )
        
        return unique_items
    
    def train_on_custom_data(self, training_data: List[Tuple[str, int]], save_path: str):
        """
        Train the classifier on custom data.
        
        Args:
            training_data: List of (text, label) tuples
            save_path: Path to save the trained model
        """
        try:
            texts, labels = zip(*training_data)
            
            # Retrain the classifier
            X = self.vectorizer.fit_transform(texts)
            self.classifier.fit(X, labels)
            
            # Save the model
            model_data = {
                'classifier': self.classifier,
                'vectorizer': self.vectorizer
            }
            
            with open(save_path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Classifier trained and saved to {save_path}")
            
        except Exception as e:
            logger.error(f"Training failed: {e}")
            raise
    
    def get_extraction_stats(self, transcript: str) -> Dict[str, Any]:
        """Get statistics about action item extraction."""
        action_items = self.extract_action_items(transcript)
        
        return {
            "total_sentences": len(self._split_into_sentences(transcript)),
            "action_items_found": len(action_items),
            "high_priority_items": len([item for item in action_items if item.get("priority") == "high"]),
            "medium_priority_items": len([item for item in action_items if item.get("priority") == "medium"]),
            "low_priority_items": len([item for item in action_items if item.get("priority") == "low"]),
            "average_confidence": sum(item.get("confidence", 0) for item in action_items) / len(action_items) if action_items else 0
        }

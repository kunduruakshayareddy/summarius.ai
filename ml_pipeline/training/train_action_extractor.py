"""
Training script for the Action Item Extractor model.
This script demonstrates how to train the custom ML model on your own data.
"""
import os
import sys
import pickle
import json
from typing import List, Tuple, Dict, Any
import logging

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.app.models.action_extractor import ActionItemExtractor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_training_data() -> List[Tuple[str, int]]:
    """
    Create sample training data for action item detection.
    In a real scenario, you would load this from your actual meeting transcripts.
    
    Returns:
        List of (text, label) tuples where 1 = action item, 0 = not action item
    """
    training_data = [
        # Positive examples (action items) - Label: 1
        ("John will review the proposal by Friday", 1),
        ("Sarah needs to send the email to the client", 1),
        ("Mike should update the documentation this week", 1),
        ("Team must complete the task before the deadline", 1),
        ("Alice is responsible for the quarterly report", 1),
        ("Bob will handle the customer support tickets", 1),
        ("Carol needs to schedule the follow-up meeting", 1),
        ("David should prepare the presentation slides", 1),
        ("Emma will coordinate with the external vendors", 1),
        ("Frank must resolve the technical issues", 1),
        ("Grace is accountable for the budget review", 1),
        ("Henry will take over the project management", 1),
        ("Iris needs to check the server logs", 1),
        ("Jack should verify the data accuracy", 1),
        ("Kate will follow up on the pending approvals", 1),
        
        # Negative examples (not action items) - Label: 0
        ("The meeting was very productive today", 0),
        ("We discussed the project timeline in detail", 0),
        ("The team agreed on the technical approach", 0),
        ("The presentation went well overall", 0),
        ("We reviewed the budget and it looks good", 0),
        ("The client was satisfied with our proposal", 0),
        ("The quarterly results exceeded expectations", 0),
        ("We identified several potential risks", 0),
        ("The new process will improve efficiency", 0),
        ("The team collaboration has been excellent", 0),
        ("We covered all the agenda items", 0),
        ("The feedback from stakeholders was positive", 0),
        ("The project is progressing as planned", 0),
        ("We have a clear understanding of the requirements", 0),
        ("The meeting concluded successfully", 0),
        ("The team dynamics are working well", 0),
        ("We have good visibility into the project status", 0),
        ("The technical architecture is solid", 0),
        ("The budget allocation is appropriate", 0),
        ("The timeline is realistic and achievable", 0),
    ]
    
    return training_data

def create_domain_specific_training_data() -> List[Tuple[str, int]]:
    """
    Create domain-specific training data for different meeting types.
    This helps improve accuracy for specific use cases.
    """
    domain_data = [
        # Standup meeting patterns
        ("I'm working on the user authentication feature", 0),
        ("I'll complete the database migration today", 1),
        ("I'm blocked by the API integration issue", 0),
        ("I need to review the pull request by EOD", 1),
        ("I'm planning to start the new module tomorrow", 1),
        
        # Planning meeting patterns
        ("We should allocate 2 weeks for this phase", 0),
        ("The team will need additional resources", 0),
        ("John will lead the development effort", 1),
        ("Sarah should coordinate with the design team", 1),
        ("We need to finalize the requirements by next week", 1),
        
        # Review meeting patterns
        ("The code quality has improved significantly", 0),
        ("We need to address the security vulnerabilities", 1),
        ("The performance metrics are within acceptable ranges", 0),
        ("Mike will fix the identified bugs", 1),
        ("The documentation needs to be updated", 1),
        
        # Retrospective patterns
        ("The sprint velocity was good this time", 0),
        ("We should improve our testing practices", 0),
        ("Alice will create a testing checklist", 1),
        ("Bob needs to set up automated testing", 1),
        ("The team communication was effective", 0),
    ]
    
    return domain_data

def evaluate_model_performance(extractor: ActionItemExtractor, test_data: List[Tuple[str, int]]) -> Dict[str, Any]:
    """
    Evaluate the model performance on test data.
    
    Args:
        extractor: Trained ActionItemExtractor instance
        test_data: Test data for evaluation
        
    Returns:
        Dictionary containing performance metrics
    """
    true_positives = 0
    false_positives = 0
    true_negatives = 0
    false_negatives = 0
    
    for text, true_label in test_data:
        # Extract action items from the text
        action_items = extractor.extract_action_items(text)
        
        # Determine if any action items were found
        predicted_label = 1 if action_items else 0
        
        # Update confusion matrix
        if predicted_label == 1 and true_label == 1:
            true_positives += 1
        elif predicted_label == 1 and true_label == 0:
            false_positives += 1
        elif predicted_label == 0 and true_label == 0:
            true_negatives += 1
        elif predicted_label == 0 and true_label == 1:
            false_negatives += 1
    
    # Calculate metrics
    total = len(test_data)
    accuracy = (true_positives + true_negatives) / total if total > 0 else 0
    
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "true_positives": true_positives,
        "false_positives": false_positives,
        "true_negatives": true_negatives,
        "false_negatives": false_negatives,
        "total_samples": total
    }

def main():
    """Main training function."""
    logger.info("🚀 Starting Action Item Extractor training...")
    
    # Create training data
    logger.info("📊 Creating training data...")
    training_data = create_sample_training_data()
    domain_data = create_domain_specific_training_data()
    
    # Combine all training data
    all_training_data = training_data + domain_data
    logger.info(f"📈 Total training samples: {len(all_training_data)}")
    
    # Split into training and test sets (80/20 split)
    split_index = int(len(all_training_data) * 0.8)
    train_data = all_training_data[:split_index]
    test_data = all_training_data[split_index:]
    
    logger.info(f"📚 Training samples: {len(train_data)}")
    logger.info(f"🧪 Test samples: {len(test_data)}")
    
    # Initialize the extractor
    logger.info("🤖 Initializing Action Item Extractor...")
    extractor = ActionItemExtractor()
    
    # Train the model on custom data
    logger.info("🎯 Training the model...")
    model_save_path = "backend/models/action_extractor_trained.pkl"
    
    try:
        extractor.train_on_custom_data(train_data, model_save_path)
        logger.info(f"✅ Model trained and saved to {model_save_path}")
        
        # Evaluate the model
        logger.info("📊 Evaluating model performance...")
        performance = evaluate_model_performance(extractor, test_data)
        
        # Print results
        logger.info("📈 Model Performance Results:")
        logger.info(f"   Accuracy:  {performance['accuracy']:.3f}")
        logger.info(f"   Precision: {performance['precision']:.3f}")
        logger.info(f"   Recall:    {performance['recall']:.3f}")
        logger.info(f"   F1-Score:  {performance['f1_score']:.3f}")
        logger.info(f"   TP: {performance['true_positives']}, FP: {performance['false_positives']}")
        logger.info(f"   TN: {performance['true_negatives']}, FN: {performance['false_negatives']}")
        
        # Save performance metrics
        metrics_path = "ml_pipeline/evaluation/action_extractor_metrics.json"
        os.makedirs(os.path.dirname(metrics_path), exist_ok=True)
        
        with open(metrics_path, 'w') as f:
            json.dump(performance, f, indent=2)
        
        logger.info(f"📊 Performance metrics saved to {metrics_path}")
        
        # Test with some sample texts
        logger.info("🧪 Testing with sample texts...")
        test_texts = [
            "John will complete the task by Friday",
            "The meeting was very productive",
            "Sarah needs to send the email",
            "We discussed the project timeline"
        ]
        
        for text in test_texts:
            action_items = extractor.extract_action_items(text)
            logger.info(f"Text: '{text}'")
            logger.info(f"Action items found: {len(action_items)}")
            if action_items:
                for item in action_items:
                    logger.info(f"  - {item['assignee']}: {item['action']} ({item['priority']})")
            logger.info("")
        
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        raise
    
    logger.info("🎉 Training completed successfully!")

if __name__ == "__main__":
    main()

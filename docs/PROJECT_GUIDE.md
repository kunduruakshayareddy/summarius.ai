# Smart Meeting Summarizer - Project Guide

## 🎯 Overview

This guide provides comprehensive information about the Smart Meeting Summarizer & Action Item Extractor project, including setup, usage, customization, and extension.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- FFmpeg (for audio processing)
- 8GB+ RAM (for AI models)
- CUDA-capable GPU (optional, for faster inference)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-project
   ```

2. **Run the setup script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Start the application**
   ```bash
   # Terminal 1: Start backend
   cd backend
   source ../venv/bin/activate
   python -m uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
   
   # Terminal 2: Start frontend
   cd frontend
   npm start
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 🏗️ Architecture

### System Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API    │    │   AI Models     │
│   (React)       │◄──►│   (FastAPI)      │◄──►│   (PyTorch)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   ML Pipeline    │
                       │   (Training)     │
                       └──────────────────┘
```

### Data Flow

1. **Audio Input** → Audio file upload or live recording
2. **Transcription** → Whisper AI converts speech to text
3. **Analysis** → T5 models generate summaries
4. **Extraction** → Custom ML models identify action items
5. **Output** → Structured results with export options

## 🧠 AI Models

### 1. Whisper (Speech-to-Text)
- **Model**: OpenAI Whisper (open-source)
- **Purpose**: Audio transcription
- **Accuracy**: >95% for clear audio
- **Supported formats**: WAV, MP3, M4A, FLAC, OGG

### 2. T5 (Text Summarization)
- **Model**: T5-base (default), configurable
- **Purpose**: Meeting content summarization
- **Capabilities**: 
  - Main summary generation
  - Key point extraction
  - Meeting type-specific analysis

### 3. Custom Action Item Extractor
- **Model**: scikit-learn pipeline with TF-IDF + Naive Bayes
- **Purpose**: Identify tasks, assignees, and priorities
- **Features**:
  - Pattern-based extraction
  - ML classification
  - Priority scoring
  - Confidence assessment

## 📊 Model Training

### Training the Action Item Extractor

```bash
cd ml_pipeline/training
python train_action_extractor.py
```

### Custom Training Data

To improve the model with your own data:

1. **Prepare training data** in the format: `(text, label)`
   - Label 1: Contains action item
   - Label 0: No action item

2. **Modify the training script** to load your data:
   ```python
   def load_custom_training_data():
       # Load your meeting transcripts and labels
       return your_training_data
   ```

3. **Train and evaluate**:
   ```python
   extractor.train_on_custom_data(your_data, "path/to/save/model.pkl")
   ```

### Training Metrics

The system tracks:
- **Accuracy**: Overall correct predictions
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)
- **F1-Score**: Harmonic mean of precision and recall

## 🔧 Configuration

### Model Selection

```python
# Change Whisper model size
analyzer = MeetingAnalyzer(whisper_model="large")  # Options: tiny, base, small, medium, large

# Change T5 model
analyzer = MeetingAnalyzer(t5_model="t5-large")    # Options: t5-small, t5-base, t5-large, t5-3b, t5-11b
```

### API Configuration

```python
# Environment variables
WHISPER_MODEL_SIZE=base
T5_MODEL_NAME=t5-base
ACTION_MODEL_PATH=backend/models/action_extractor_trained.pkl
LOG_LEVEL=INFO
```

## 📱 Frontend Features

### 1. Audio Input Methods
- **File Upload**: Drag & drop or click to select
- **Live Recording**: Real-time audio capture
- **Text Input**: Paste existing transcripts

### 2. Meeting Configuration
- **Meeting Type**: General, Standup, Planning, Review, Retrospective
- **Title**: Custom meeting title
- **Participants**: Comma-separated list

### 3. Results Display
- **Transcription**: Full text with confidence scores
- **Summary**: AI-generated meeting summary
- **Key Points**: Extracted important information
- **Action Items**: Tasks with assignees and priorities
- **Statistics**: Performance metrics and counts

### 4. Export Options
- **JSON**: Structured data for integration
- **Markdown**: Formatted for documentation
- **Text**: Plain text for sharing

## 🔌 API Endpoints

### Core Endpoints

```http
POST /analyze/audio
POST /analyze/transcript
GET  /health
GET  /models
POST /export
POST /models/change
```

### Example Usage

```bash
# Analyze audio file
curl -X POST "http://localhost:8000/analyze/audio" \
  -F "file=@meeting.wav" \
  -F "meeting_type=standup" \
  -F "meeting_title=Daily Standup"

# Analyze transcript
curl -X POST "http://localhost:8000/analyze/transcript" \
  -F "transcript=John will review the proposal by Friday" \
  -F "meeting_type=planning"

# Export results
curl -X POST "http://localhost:8000/export" \
  -F "analysis_data={\"summary\":\"...\"}" \
  -F "format=md"
```

## 🚀 Extending the System

### Adding New Meeting Types

1. **Update the frontend**:
   ```typescript
   // In MeetingAnalyzer.tsx
   <MenuItem value="new_type">New Type</MenuItem>
   ```

2. **Enhance the summarizer**:
   ```python
   # In summarizer.py
   def _extract_key_points(self, transcript: str, meeting_type: str):
       if meeting_type == "new_type":
           # Custom logic for new meeting type
           return self._extract_new_type_points(transcript)
   ```

### Custom Action Item Patterns

```python
# In action_extractor.py
def _load_action_patterns(self):
    patterns = [
        {
            "name": "custom_pattern",
            "patterns": [
                r'(\w+)\s+custom\s+([^.!?]+)',
                # Add your regex patterns
            ],
            "priority": "medium"
        }
    ]
    return patterns
```

### Integration with External Tools

#### Notion Integration
```python
from notion_client import Client

class NotionIntegration:
    def __init__(self, token):
        self.client = Client(auth=token)
    
    def create_page(self, analysis_result):
        # Create Notion page with meeting summary
        pass
```

#### Google Docs Integration
```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

class GoogleDocsIntegration:
    def __init__(self, credentials):
        self.service = build('docs', 'v1', credentials=credentials)
    
    def create_document(self, analysis_result):
        # Create Google Doc with meeting summary
        pass
```

## 📈 Performance Optimization

### Model Optimization

1. **Use smaller models** for faster processing:
   ```python
   analyzer = MeetingAnalyzer(whisper_model="tiny", t5_model="t5-small")
   ```

2. **Batch processing** for multiple files:
   ```python
   for audio_file in audio_files:
       result = analyzer.analyze_meeting_audio(audio_file)
       # Process results
   ```

3. **GPU acceleration** (if available):
   ```bash
   # Install CUDA version
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

### Caching

```python
import functools
import hashlib

@functools.lru_cache(maxsize=100)
def cached_analysis(audio_hash, meeting_type):
    # Cache analysis results
    pass
```

## 🧪 Testing

### Unit Tests

```bash
# Run backend tests
cd backend
python -m pytest tests/

# Run frontend tests
cd frontend
npm test
```

### Integration Tests

```bash
# Test the full pipeline
python -m pytest tests/integration/ -v
```

### Performance Testing

```bash
# Load testing
python tests/performance/load_test.py
```

## 🔒 Security Considerations

### Data Privacy
- Audio files are processed locally
- No data is sent to external services (except model downloads)
- Temporary files are automatically cleaned up

### API Security
- CORS configuration for production
- Rate limiting implementation
- Input validation and sanitization

### Model Security
- Verify model checksums
- Use trusted model sources
- Regular security updates

## 🚀 Deployment

### Production Setup

1. **Environment Configuration**:
   ```bash
   export PRODUCTION=true
   export LOG_LEVEL=WARNING
   export WHISPER_MODEL_SIZE=base
   ```

2. **Process Management**:
   ```bash
   # Using systemd
   sudo systemctl enable meeting-summarizer
   sudo systemctl start meeting-summarizer
   ```

3. **Reverse Proxy** (Nginx):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📚 Troubleshooting

### Common Issues

1. **Model Download Failures**:
   - Check internet connection
   - Verify disk space
   - Clear model cache

2. **Audio Processing Errors**:
   - Install FFmpeg
   - Check audio file format
   - Verify file permissions

3. **Memory Issues**:
   - Use smaller models
   - Increase system RAM
   - Enable swap space

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
```

## 🤝 Contributing

### Development Setup

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Add tests**
5. **Submit a pull request**

### Code Style

- **Python**: Follow PEP 8, use Black formatter
- **TypeScript**: Use ESLint, Prettier
- **Documentation**: Clear docstrings and comments

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Issues**: GitHub Issues
- **Documentation**: This guide and inline code comments
- **Community**: Project discussions and forums

---

**Happy coding! 🎉**

For more information, visit the project repository or contact the development team.

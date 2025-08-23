# Smart Meeting Summarizer & Action Item Extractor

An AI-powered solution that automatically transcribes meetings, extracts key decisions, blockers, and action items, then updates your productivity tools.

## 🎯 Problem Statement
Important points from meetings often get lost or undocumented, leading to missed deadlines and miscommunication.

## 🚀 Solution
AI agent that:
- Records and transcribes meetings
- Extracts key decisions, blockers, and assigned tasks
- Updates Notion/Google Docs automatically
- Integrates with Slack/Google Calendar for context

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Audio Input   │───▶│  Speech-to-Text  │───▶│  Text Analysis  │
│ (Microphone/    │    │   (Whisper AI)   │    │   (NLP Models)  │
│  File Upload)   │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Integration    │◀───│  Action Item     │◀───│  Summary        │
│   (Notion,     │    │   Extraction     │    │  Generation     │
│  Google Docs)   │    │   (Custom ML)    │    │  (T5/BART)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🛠️ Tech Stack

### Core AI/ML
- **Speech-to-Text**: OpenAI Whisper (open-source)
- **Text Summarization**: T5 or BART models (Hugging Face)
- **Named Entity Recognition**: spaCy or custom BERT models
- **Action Item Detection**: Custom ML pipeline with scikit-learn

### Backend
- **Python**: FastAPI for API endpoints
- **Audio Processing**: librosa, pydub
- **NLP**: transformers, torch, spacy
- **ML Pipeline**: scikit-learn, pandas

### Frontend
- **React**: Modern web interface
- **WebRTC**: Real-time audio recording
- **Material-UI**: Clean, professional design

### Integrations
- **Notion API**: Document updates
- **Google Docs API**: Document updates
- **Slack API**: Context and notifications
- **Google Calendar API**: Meeting context

## 📁 Project Structure

```
ai-project/
├── backend/
│   ├── app/
│   │   ├── models/          # ML models and pipelines
│   │   ├── services/        # Business logic
│   │   ├── api/            # FastAPI endpoints
│   │   └── utils/          # Helper functions
│   ├── data/               # Training data and models
│   ├── notebooks/          # Jupyter notebooks for development
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API calls
│   │   └── utils/          # Helper functions
│   └── package.json
├── ml_pipeline/
│   ├── training/           # Model training scripts
│   ├── preprocessing/      # Data preprocessing
│   └── evaluation/         # Model evaluation
└── docs/                   # Documentation
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- FFmpeg (for audio processing)
- CUDA-capable GPU (optional, for faster inference)

### Installation
1. Clone the repository
2. Install backend dependencies: `pip install -r requirements.txt`
3. Install frontend dependencies: `cd frontend && npm install`
4. Download pre-trained models
5. Configure environment variables

## 🎯 Key Features

### Phase 1: Core Functionality
- [ ] Audio recording and processing
- [ ] Speech-to-text transcription
- [ ] Basic text summarization
- [ ] Action item extraction
- [ ] Simple web interface

### Phase 2: Advanced AI
- [ ] Custom ML model training
- [ ] Named entity recognition
- [ ] Meeting context understanding
- [ ] Improved accuracy

### Phase 3: Integrations
- [ ] Notion API integration
- [ ] Google Docs integration
- [ ] Slack integration
- [ ] Google Calendar integration

## 🧠 AI Model Training Strategy

### 1. Data Collection
- Gather meeting transcripts and summaries
- Label action items, decisions, and blockers
- Create training datasets

### 2. Model Development
- Fine-tune T5/BART for summarization
- Train custom NER models for action items
- Develop classification models for meeting types

### 3. Evaluation & Iteration
- Use metrics like ROUGE, BLEU for summaries
- Precision/recall for action item extraction
- Human evaluation for quality assessment

## 📊 Expected Outcomes

- **Transcription Accuracy**: >95% (using Whisper)
- **Summary Quality**: Comparable to human summaries
- **Action Item Detection**: >90% precision, >85% recall
- **Processing Time**: <2 minutes for 1-hour meeting

## 🔮 Future Enhancements

- Multi-language support
- Real-time meeting analysis
- Advanced analytics and insights
- Integration with project management tools
- Mobile applications

## 🤝 Contributing

This is an open-source project. Contributions are welcome!

## 📄 License

MIT License - see LICENSE file for details

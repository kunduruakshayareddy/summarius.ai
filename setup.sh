#!/bin/bash

echo "🚀 Setting up Smart Meeting Summarizer & Action Item Extractor"
echo "================================================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg is not installed. Audio processing may not work properly."
    echo "   Install FFmpeg: https://ffmpeg.org/download.html"
fi

echo "✅ Prerequisites check completed"

# Create virtual environment
echo "📦 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# Install spaCy English model
echo "📦 Installing spaCy English model..."
python -m spacy download en_core_web_sm

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
npm install
cd ..

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p backend/data
mkdir -p backend/models
mkdir -p ml_pipeline/training_data

# Download Whisper model (optional - will be downloaded on first use)
echo "🤖 Whisper models will be downloaded automatically on first use"

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "To start the application:"
echo "1. Backend: cd backend && python -m uvicorn app.api.main:app --reload"
echo "2. Frontend: cd frontend && npm start"
echo ""
echo "The application will be available at:"
echo "- Frontend: http://localhost:3000"
echo "- Backend API: http://localhost:8000"
echo "- API Docs: http://localhost:8000/docs"

import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Tabs,
  Tab,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Alert,
  CircularProgress,
  Grid,
  Paper,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
} from '@mui/material';
import {
  CloudUpload,
  TextFields,
  PlayArrow,
  Stop,
  Download,
  Assignment,
  CheckCircle,
  Schedule,
  PriorityHigh,
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';

interface AnalysisResult {
  meeting_info: {
    title: string;
    type: string;
    participants: string[];
    duration?: number;
    analyzed_at: string;
  };
  transcription?: {
    text: string;
    language: string;
    confidence: number;
  };
  summary: {
    main_summary: string;
    key_points: string[];
    action_items: any[];
  };
  statistics: {
    action_items_count: number;
    high_priority_actions: number;
    medium_priority_actions: number;
    low_priority_actions: number;
  };
}

const MeetingAnalyzer: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  // Form state
  const [meetingType, setMeetingType] = useState('general');
  const [meetingTitle, setMeetingTitle] = useState('');
  const [participants, setParticipants] = useState('');
  const [transcript, setTranscript] = useState('');
  
  // Audio recording state
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);

  const onDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      if (file.type.startsWith('audio/')) {
        setAudioBlob(file);
        setError(null);
      } else {
        setError('Please select an audio file');
      }
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/*': ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
    },
    multiple: false
  });

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      const chunks: Blob[] = [];

      mediaRecorder.ondataavailable = (event) => {
        chunks.push(event.data);
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'audio/wav' });
        setAudioBlob(blob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
      
      // Stop recording after 5 minutes (300000ms)
      setTimeout(() => {
        if (isRecording) {
          mediaRecorder.stop();
          setIsRecording(false);
        }
      }, 300000);
      
    } catch (err) {
      setError('Failed to start recording. Please check microphone permissions.');
    }
  };

  const stopRecording = () => {
    setIsRecording(false);
  };

  const analyzeAudio = async () => {
    if (!audioBlob) {
      setError('Please upload or record an audio file first');
      return;
    }

    setIsAnalyzing(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('audio_file', audioBlob, 'meeting.wav');
      formData.append('meeting_type', meetingType);
      if (meetingTitle) formData.append('meeting_title', meetingTitle);
      if (participants) formData.append('participants', participants);

      console.log('Sending audio analysis request:', {
        file: audioBlob,
        fileName: 'meeting.wav',
        fileSize: audioBlob.size,
        fileType: audioBlob.type,
        meetingType,
        meetingTitle,
        participants
      });

      const response = await fetch('/analyze/audio', {
        method: 'POST',
        body: formData,
      });

      console.log('Response status:', response.status);
      console.log('Response headers:', Object.fromEntries(response.headers.entries()));

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Error response:', errorText);
        throw new Error(`HTTP ${response.status}: ${errorText}`);
      }

      const result = await response.json();
      console.log('Analysis result:', result);

      if (result.success) {
        setAnalysisResult(result.data);
      } else {
        setError(result.error || 'Analysis failed');
      }
    } catch (err) {
      console.error('Audio analysis error:', err);
      setError('Failed to analyze audio. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const analyzeTranscript = async () => {
    if (!transcript.trim()) {
      setError('Please enter a transcript to analyze');
      return;
    }

    setIsAnalyzing(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('transcript', transcript);
      formData.append('meeting_type', meetingType);
      if (meetingTitle) formData.append('meeting_title', meetingTitle);
      if (participants) formData.append('participants', participants);

      const response = await fetch('/analyze/transcript', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (result.success) {
        setAnalysisResult(result.data);
      } else {
        setError(result.error || 'Analysis failed');
      }
    } catch (err) {
      setError('Failed to analyze transcript. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const exportResults = async (format: string) => {
    if (!analysisResult) return;

    try {
      const formData = new FormData();
      formData.append('analysis_data', JSON.stringify(analysisResult));
      formData.append('format', format);

      const response = await fetch('/export', {
        method: 'POST',
        body: formData,
      });

      if (format === 'json') {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `meeting-analysis.${format}`;
        a.click();
        window.URL.revokeObjectURL(url);
      } else {
        const text = await response.text();
        const blob = new Blob([text], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `meeting-analysis.${format}`;
        a.click();
        window.URL.revokeObjectURL(url);
      }
    } catch (err) {
      setError('Failed to export results');
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'info';
      default: return 'default';
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'high': return <PriorityHigh />;
      case 'medium': return <Schedule />;
      case 'low': return <CheckCircle />;
      default: return <Assignment />;
    }
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom align="center" sx={{ mb: 4 }}>
        AI Meeting Analyzer
      </Typography>

      <Grid container spacing={3}>
        {/* Input Section */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Meeting Input
              </Typography>
              
              <Tabs value={activeTab} onChange={(_, newValue) => setActiveTab(newValue)} sx={{ mb: 3 }}>
                <Tab label="Audio Upload" icon={<CloudUpload />} />
                <Tab label="Live Recording" icon={<PlayArrow />} />
                <Tab label="Text Input" icon={<TextFields />} />
              </Tabs>

              {/* Audio Upload Tab */}
              {activeTab === 0 && (
                <Box>
                  <Box
                    {...getRootProps()}
                    sx={{
                      border: '2px dashed #ccc',
                      borderRadius: 2,
                      p: 3,
                      textAlign: 'center',
                      cursor: 'pointer',
                      backgroundColor: isDragActive ? '#f0f8ff' : 'transparent',
                      '&:hover': { backgroundColor: '#f5f5f5' }
                    }}
                  >
                    <input {...getInputProps()} />
                    <CloudUpload sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" gutterBottom>
                      {isDragActive ? 'Drop audio file here' : 'Drag & drop audio file'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      or click to select file (WAV, MP3, M4A, FLAC, OGG)
                    </Typography>
                  </Box>
                  
                  {audioBlob && (
                    <Box sx={{ mt: 2, p: 2, backgroundColor: '#f0f8ff', borderRadius: 1 }}>
                      <Typography variant="body2" color="primary">
                        ✓ Audio file ready for analysis
                      </Typography>
                    </Box>
                  )}
                </Box>
              )}

              {/* Live Recording Tab */}
              {activeTab === 1 && (
                <Box>
                  <Typography variant="body1" gutterBottom>
                    Record your meeting in real-time
                  </Typography>
                  
                  <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                    <Button
                      variant="contained"
                      color="primary"
                      onClick={startRecording}
                      disabled={isRecording}
                      startIcon={<PlayArrow />}
                    >
                      Start Recording
                    </Button>
                    
                    <Button
                      variant="outlined"
                      color="secondary"
                      onClick={stopRecording}
                      disabled={!isRecording}
                      startIcon={<Stop />}
                    >
                      Stop Recording
                    </Button>
                  </Box>
                  
                  {isRecording && (
                    <Alert severity="info" sx={{ mb: 2 }}>
                      Recording in progress... Click stop when finished.
                    </Alert>
                  )}
                  
                  {audioBlob && (
                    <Box sx={{ mt: 2, p: 2, backgroundColor: '#f0f8ff', borderRadius: 1 }}>
                      <Typography variant="body2" color="primary">
                        ✓ Recording completed and ready for analysis
                      </Typography>
                    </Box>
                  )}
                </Box>
              )}

              {/* Text Input Tab */}
              {activeTab === 2 && (
                <Box>
                  <TextField
                    fullWidth
                    multiline
                    rows={8}
                    label="Meeting Transcript"
                    value={transcript}
                    onChange={(e) => setTranscript(e.target.value)}
                    placeholder="Paste your meeting transcript here..."
                    variant="outlined"
                    sx={{ mb: 2 }}
                  />
                </Box>
              )}

              {/* Common Form Fields */}
              <Box sx={{ mt: 3 }}>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <FormControl fullWidth>
                      <InputLabel>Meeting Type</InputLabel>
                      <Select
                        value={meetingType}
                        label="Meeting Type"
                        onChange={(e) => setMeetingType(e.target.value)}
                      >
                        <MenuItem value="general">General</MenuItem>
                        <MenuItem value="standup">Standup</MenuItem>
                        <MenuItem value="planning">Planning</MenuItem>
                        <MenuItem value="review">Review</MenuItem>
                        <MenuItem value="retrospective">Retrospective</MenuItem>
                      </Select>
                    </FormControl>
                  </Grid>
                  
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Meeting Title (Optional)"
                      value={meetingTitle}
                      onChange={(e) => setMeetingTitle(e.target.value)}
                      placeholder="e.g., Weekly Team Sync"
                    />
                  </Grid>
                  
                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      label="Participants (Optional)"
                      value={participants}
                      onChange={(e) => setParticipants(e.target.value)}
                      placeholder="e.g., John, Sarah, Mike"
                      helperText="Separate names with commas"
                    />
                  </Grid>
                </Grid>
              </Box>

              {/* Analysis Button */}
              <Box sx={{ mt: 3 }}>
                <Button
                  fullWidth
                  variant="contained"
                  size="large"
                  onClick={activeTab === 2 ? analyzeTranscript : analyzeAudio}
                  disabled={isAnalyzing || (activeTab !== 2 && !audioBlob) || (activeTab === 2 && !transcript.trim())}
                  startIcon={isAnalyzing ? <CircularProgress size={20} /> : <Assignment />}
                >
                  {isAnalyzing ? 'Analyzing...' : 'Analyze Meeting'}
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Results Section */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Analysis Results
              </Typography>
              
              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}
              
              {isAnalyzing && (
                <Box sx={{ textAlign: 'center', py: 4 }}>
                  <CircularProgress size={60} />
                  <Typography variant="h6" sx={{ mt: 2 }}>
                    Analyzing meeting...
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    This may take a few minutes
                  </Typography>
                </Box>
              )}
              
              {analysisResult && !isAnalyzing && (
                <Box>
                  {/* Meeting Info */}
                  <Paper sx={{ p: 2, mb: 2, backgroundColor: '#f8f9fa' }}>
                    <Typography variant="h6" gutterBottom>
                      {analysisResult.meeting_info.title}
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                      <Chip label={analysisResult.meeting_info.type} color="primary" size="small" />
                      {analysisResult.meeting_info.participants.map((participant, index) => (
                        <Chip key={index} label={participant} variant="outlined" size="small" />
                      ))}
                    </Box>
                  </Paper>

                  {/* Summary */}
                  <Typography variant="h6" gutterBottom>
                    Summary
                  </Typography>
                  <Typography variant="body2" sx={{ mb: 2 }}>
                    {analysisResult.summary.main_summary}
                  </Typography>

                  {/* Key Points */}
                  {analysisResult.summary.key_points.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="h6" gutterBottom>
                        Key Points
                      </Typography>
                      <List dense>
                        {analysisResult.summary.key_points.map((point, index) => (
                          <ListItem key={index} sx={{ py: 0.5 }}>
                            <ListItemIcon sx={{ minWidth: 32 }}>
                              <CheckCircle color="primary" fontSize="small" />
                            </ListItemIcon>
                            <ListItemText primary={point} />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}

                  {/* Action Items */}
                  {analysisResult.summary.action_items.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="h6" gutterBottom>
                        Action Items ({analysisResult.statistics.action_items_count})
                      </Typography>
                      <List dense>
                        {analysisResult.summary.action_items.map((item, index) => (
                          <ListItem key={index} sx={{ py: 0.5 }}>
                            <ListItemIcon sx={{ minWidth: 32 }}>
                              {getPriorityIcon(item.priority)}
                            </ListItemIcon>
                            <ListItemText
                              primary={
                                <Box>
                                  <Typography variant="body2" component="span" fontWeight="medium">
                                    {item.assignee}:
                                  </Typography>
                                  <Typography variant="body2" component="span" sx={{ ml: 1 }}>
                                    {item.action}
                                  </Typography>
                                </Box>
                              }
                              secondary={
                                <Chip
                                  label={item.priority}
                                  color={getPriorityColor(item.priority)}
                                  size="small"
                                  sx={{ mt: 0.5 }}
                                />
                              }
                            />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}

                  {/* Statistics */}
                  <Divider sx={{ my: 2 }} />
                  <Typography variant="h6" gutterBottom>
                    Statistics
                  </Typography>
                  <Grid container spacing={2}>
                    <Grid item xs={6}>
                      <Paper sx={{ p: 1, textAlign: 'center', backgroundColor: '#e3f2fd' }}>
                        <Typography variant="h6" color="primary">
                          {analysisResult.statistics.high_priority_actions}
                        </Typography>
                        <Typography variant="caption">High Priority</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6}>
                      <Paper sx={{ p: 1, textAlign: 'center', backgroundColor: '#fff3e0' }}>
                        <Typography variant="h6" color="warning.main">
                          {analysisResult.statistics.medium_priority_actions}
                        </Typography>
                        <Typography variant="caption">Medium Priority</Typography>
                      </Paper>
                    </Grid>
                  </Grid>

                  {/* Export Buttons */}
                  <Box sx={{ mt: 3, display: 'flex', gap: 2 }}>
                    <Button
                      variant="outlined"
                      startIcon={<Download />}
                      onClick={() => exportResults('json')}
                    >
                      Export JSON
                    </Button>
                    <Button
                      variant="outlined"
                      startIcon={<Download />}
                      onClick={() => exportResults('md')}
                    >
                      Export Markdown
                    </Button>
                    <Button
                      variant="outlined"
                      startIcon={<Download />}
                      onClick={() => exportResults('txt')}
                    >
                      Export Text
                    </Button>
                  </Box>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default MeetingAnalyzer;

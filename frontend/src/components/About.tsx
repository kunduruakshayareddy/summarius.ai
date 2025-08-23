import React from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  List,
  ListItem,
  ListItemText,
  Paper,
  Divider,
} from '@mui/material';
import {
  Summarize,
  Psychology,
  Code,
  Storage,
  Web,
  Security,
  Speed,
  CheckCircle,
  Schedule,
  Group,
  Assessment,
} from '@mui/icons-material';

const About: React.FC = () => {
  return (
    <Box sx={{ py: 2 }}>
      <Grid container spacing={4}>
        {/* Header */}
        <Grid item xs={12}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <Summarize sx={{ fontSize: 64, color: 'primary.main', mb: 2 }} />
              <Typography variant="h3" gutterBottom>
                Smart Meeting Summarizer
              </Typography>
              <Typography variant="h6" color="text.secondary" paragraph>
                AI-Powered Meeting Analysis & Action Item Extraction
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Transform your meetings into actionable insights with our advanced AI technology
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Key Features */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Key Features
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Audio Transcription" 
                        secondary="Convert meeting audio to text with high accuracy using OpenAI Whisper"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Smart Summarization" 
                        secondary="Generate concise meeting summaries using advanced T5 language models"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Action Item Detection" 
                        secondary="Automatically identify tasks, deadlines, and responsibilities"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Priority Classification" 
                        secondary="Categorize action items by importance and urgency"
                      />
                    </ListItem>
                                         <ListItem>
                       <ListItemText 
                         primary="Export Options" 
                         secondary="Download results in JSON, Markdown, or plain text formats"
                       />
                     </ListItem>
                   </List>
                </Grid>
                
                <Grid item xs={12} md={6}>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Real-time Processing" 
                        secondary="Analyze meetings as they happen with live audio recording"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Multi-format Support" 
                        secondary="Upload audio files or input text directly"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Meeting Context" 
                        secondary="Specify meeting type and participants for better analysis"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Integration Ready" 
                        secondary="Built to connect with Notion, Google Docs, and other tools"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Secure & Private" 
                        secondary="All processing happens locally with your data"
                      />
                    </ListItem>
                  </List>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* How It Works */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                How It Works
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Psychology sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" gutterBottom>
                      Audio Input
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Upload audio files or record live meetings
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Code sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" gutterBottom>
                      AI Processing
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Advanced models transcribe and analyze content
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Storage sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" gutterBottom>
                      Smart Extraction
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Identify key points and action items
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Web sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                    <Typography variant="h6" gutterBottom>
                      Results & Export
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Get organized summaries and actionable insights
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Technology Stack */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Technology Stack
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={4}>
                  <Typography variant="h6" gutterBottom>
                    AI & Machine Learning
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText primary="OpenAI Whisper (Speech-to-Text)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="T5 Models (Text Summarization)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="Custom ML (Action Item Detection)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="spaCy (NLP Processing)" />
                    </ListItem>
                  </List>
                </Grid>
                
                <Grid item xs={12} md={4}>
                  <Typography variant="h6" gutterBottom>
                    Backend & Processing
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText primary="FastAPI (Python Web Framework)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="PyTorch (Deep Learning)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="scikit-learn (Machine Learning)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="librosa (Audio Processing)" />
                    </ListItem>
                  </List>
                </Grid>
                
                <Grid item xs={12} md={4}>
                  <Typography variant="h6" gutterBottom>
                    Frontend & UI
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText primary="React (User Interface)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="Material-UI (Component Library)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="WebRTC (Audio Recording)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="TypeScript (Type Safety)" />
                    </ListItem>
                  </List>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Use Cases */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Use Cases
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Typography variant="h6" gutterBottom>
                      Team Standups
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Track daily progress and blockers
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Typography variant="h6" gutterBottom>
                      Project Planning
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Extract decisions and timelines from planning sessions
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Typography variant="h6" gutterBottom>
                      Client Meetings
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Document requirements and follow-up actions
                    </Typography>
                  </Paper>
                </Grid>
                
                <Grid item xs={12} sm={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', height: '100%' }}>
                    <Typography variant="h6" gutterBottom>
                      Retrospectives
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Track improvement items and action plans
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Benefits */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" gutterBottom>
                Benefits
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Save Time" 
                        secondary="Automate manual note-taking and summarization tasks"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Improve Accuracy" 
                        secondary="AI models capture details that humans might miss"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Better Follow-up" 
                        secondary="Clear action items with assignees and priorities"
                      />
                    </ListItem>
                  </List>
                </Grid>
                
                <Grid item xs={12} md={6}>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Enhanced Collaboration" 
                        secondary="Shared understanding of meeting outcomes"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Compliance" 
                        secondary="Maintain records for audit and compliance purposes"
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Scalability" 
                        secondary="Handle multiple meetings without additional resources"
                      />
                    </ListItem>
                  </List>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default About;

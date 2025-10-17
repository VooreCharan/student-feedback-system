import React, { useState, useRef } from 'react';
import './VoiceRecorder.css';

const VoiceRecorder = ({ onRecordingComplete }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioBlob, setAudioBlob] = useState(null);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);
  const streamRef = useRef(null);

  const startRecording = async () => {
    try {
      setError('');
      console.log('Requesting microphone access...');
      
      // Request audio with optimal settings
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          channelCount: 1,
          sampleRate: 16000,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        } 
      });
      
      console.log('Microphone access granted');
      streamRef.current = stream;
      
      // Use WebM format
      const mimeType = 'audio/webm;codecs=opus';
      const options = MediaRecorder.isTypeSupported(mimeType) 
        ? { mimeType } 
        : {};
      
      console.log('Using MIME type:', options.mimeType || 'default');
      
      mediaRecorderRef.current = new MediaRecorder(stream, options);
      chunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
          console.log('Audio chunk received:', event.data.size, 'bytes');
        }
      };

      mediaRecorderRef.current.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
        console.log('Recording stopped. Total size:', blob.size, 'bytes');
        
        if (blob.size === 0) {
          setError('No audio was recorded. Please try again.');
          return;
        }
        
        setAudioBlob(blob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => {
          track.stop();
          console.log('Audio track stopped');
        });
      };

      mediaRecorderRef.current.onerror = (event) => {
        console.error('MediaRecorder error:', event.error);
        setError('Recording error: ' + event.error.name);
      };

      mediaRecorderRef.current.start(100); // Collect data every 100ms
      setIsRecording(true);
      console.log('Recording started');
      
      // Start timer
      timerRef.current = setInterval(() => {
        setRecordingTime(prev => prev + 1);
      }, 1000);

    } catch (error) {
      console.error('Error accessing microphone:', error);
      
      if (error.name === 'NotAllowedError') {
        setError('Microphone access denied. Please allow microphone permissions.');
      } else if (error.name === 'NotFoundError') {
        setError('No microphone found. Please connect a microphone.');
      } else {
        setError('Could not access microphone: ' + error.message);
      }
    }
  };

  const stopRecording = () => {
    console.log('Stopping recording...');
    
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      
      // Stop timer
      clearInterval(timerRef.current);
      
      // Stop all audio tracks
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
    }
  };

  const handleSubmit = async () => {
    if (!audioBlob) {
      setError('No audio to submit');
      return;
    }

    console.log('Submitting audio:', audioBlob.size, 'bytes');
    setIsSubmitting(true);
    
    try {
      await onRecordingComplete(audioBlob);
      
      // Reset on success
      setAudioBlob(null);
      setRecordingTime(0);
      setError('');
    } catch (error) {
      console.error('Submission error:', error);
      setError('Failed to submit: ' + error.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDiscard = () => {
    console.log('Discarding recording');
    setAudioBlob(null);
    setRecordingTime(0);
    setError('');
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="voice-recorder">
      {error && (
        <div className="error-alert">
          <span className="error-icon">⚠️</span>
          <span>{error}</span>
        </div>
      )}

      <div className="recorder-controls">
        {!isRecording && !audioBlob && (
          <div className="start-section">
            <p className="instruction-text">
              Click the button below to start recording your feedback
            </p>
            <button className="btn-record" onClick={startRecording}>
              🎤 Start Recording
            </button>
          </div>
        )}

        {isRecording && (
          <div className="recording-section">
            <div className="recording-indicator">
              <span className="recording-dot"></span>
              <span className="recording-time">{formatTime(recordingTime)}</span>
            </div>
            <p className="recording-hint">Speak clearly into your microphone...</p>
            <button className="btn-stop" onClick={stopRecording}>
              ⏹️ Stop Recording
            </button>
          </div>
        )}

        {audioBlob && !isRecording && (
          <div className="recording-preview">
            <div className="preview-header">
              <h4>✅ Recording Complete</h4>
              <div className="preview-stats">
                <span className="stat">
                  <strong>Duration:</strong> {formatTime(recordingTime)}
                </span>
                <span className="stat">
                  <strong>Size:</strong> {(audioBlob.size / 1024).toFixed(2)} KB
                </span>
              </div>
            </div>
            
            <div className="audio-player">
              <p className="player-label">Preview your recording:</p>
              <audio controls src={URL.createObjectURL(audioBlob)} />
            </div>
            
            <div className="preview-actions">
              <button 
                className="btn-submit" 
                onClick={handleSubmit}
                disabled={isSubmitting}
              >
                {isSubmitting ? '⏳ Submitting...' : '✅ Submit Feedback'}
              </button>
              <button 
                className="btn-cancel" 
                onClick={handleDiscard}
                disabled={isSubmitting}
              >
                🗑️ Discard & Re-record
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default VoiceRecorder;

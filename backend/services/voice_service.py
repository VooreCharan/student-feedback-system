import speech_recognition as sr
import os
import tempfile
import io

class VoiceService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Adjust recognition settings for better accuracy
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
    
    def process_voice_feedback(self, audio_file_path):
        """
        Convert audio to text using Google Speech Recognition
        """
        try:
            print(f"Processing audio file: {audio_file_path}")
            
            with sr.AudioFile(audio_file_path) as source:
                # Adjust for ambient noise
                print("Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Record the audio
                print("Recording audio data...")
                audio_data = self.recognizer.record(source)
                
                # Convert to text using Google Speech Recognition (free)
                print("Converting speech to text...")
                text = self.recognizer.recognize_google(audio_data)
                
                print(f"Successfully transcribed: {text}")
                
                return {
                    'success': True,
                    'text': text,
                    'error': None
                }
                
        except sr.UnknownValueError:
            error_msg = 'Could not understand audio. Please speak clearly and try again.'
            print(f"Error: {error_msg}")
            return {
                'success': False,
                'text': None,
                'error': error_msg
            }
        except sr.RequestError as e:
            error_msg = f'Speech recognition service error: {str(e)}'
            print(f"Error: {error_msg}")
            return {
                'success': False,
                'text': None,
                'error': error_msg
            }
        except Exception as e:
            error_msg = f'Audio processing error: {str(e)}'
            print(f"Error: {error_msg}")
            return {
                'success': False,
                'text': None,
                'error': error_msg
            }
    
    def convert_to_wav(self, input_bytes):
        """
        Convert audio bytes to WAV format using pydub
        """
        try:
            from pydub import AudioSegment
            
            # Create temporary input file
            temp_input = tempfile.NamedTemporaryFile(suffix='.webm', delete=False)
            temp_input.write(input_bytes)
            temp_input.close()
            
            print(f"Temp input file created: {temp_input.name}")
            
            # Convert to WAV
            audio = AudioSegment.from_file(temp_input.name)
            
            # Create WAV file
            temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_wav.close()
            
            # Export as WAV with specific settings for speech recognition
            audio = audio.set_channels(1)  # Mono
            audio = audio.set_frame_rate(16000)  # 16kHz sample rate
            audio.export(temp_wav.name, format='wav')
            
            print(f"Converted to WAV: {temp_wav.name}")
            
            # Cleanup input file
            os.remove(temp_input.name)
            
            return temp_wav.name
            
        except Exception as e:
            print(f"Conversion error: {e}")
            raise
    
    def process_webm_audio(self, audio_bytes):
        """
        Process WebM audio from browser recording
        """
        wav_path = None
        
        try:
            print(f"Received {len(audio_bytes)} bytes of audio data")
            
            # Convert to WAV
            wav_path = self.convert_to_wav(audio_bytes)
            
            # Process the WAV file
            result = self.process_voice_feedback(wav_path)
            
            return result
            
        except Exception as e:
            print(f"Error processing WebM audio: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                'success': False,
                'text': None,
                'error': f'Failed to process audio: {str(e)}. Make sure FFmpeg is installed.'
            }
        
        finally:
            # Cleanup WAV file
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                    print(f"Cleaned up: {wav_path}")
                except:
                    pass
    
    def process_audio_blob(self, audio_file):
        """
        Process audio file directly from Flask request
        """
        try:
            print("=" * 60)
            print("VOICE FEEDBACK PROCESSING")
            print("=" * 60)
            
            # Read file as bytes
            audio_bytes = audio_file.read()
            print(f"Read {len(audio_bytes)} bytes from upload")
            
            if len(audio_bytes) == 0:
                return {
                    'success': False,
                    'text': None,
                    'error': 'No audio data received'
                }
            
            # Process using webm processor
            result = self.process_webm_audio(audio_bytes)
            
            print("=" * 60)
            print(f"Processing result: {'SUCCESS' if result['success'] else 'FAILED'}")
            print("=" * 60)
            
            return result
            
        except Exception as e:
            print(f"Error in process_audio_blob: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                'success': False,
                'text': None,
                'error': f'Failed to process audio file: {str(e)}'
            }

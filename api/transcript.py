from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
from http.server import BaseHTTPRequestHandler
import json
from urllib.parse import parse_qs, urlparse

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            # Get video ID from URL
            query = urlparse(self.path).query
            params = parse_qs(query)
            video_id = params.get('videoId', [None])[0]
            
            if not video_id:
                response = {
                    'success': False,
                    'error': 'Missing videoId parameter',
                    'transcript': ''
                }
                self.wfile.write(json.dumps(response).encode())
                return
            
            # Try to get transcript with better error handling
            try:
                # Method 1: Try to get transcript list first
                transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
                
                # Try to find English transcript
                try:
                    transcript = transcript_list.find_transcript(['en', 'en-US', 'en-GB'])
                except:
                    # If no manual English transcript, try generated
                    try:
                        transcript = transcript_list.find_generated_transcript(['en'])
                    except:
                        # Get first available transcript
                        transcript = next(iter(transcript_list))
                
                # Fetch the actual transcript data
                transcript_data = transcript.fetch()
                
                # Join all text
                text = ' '.join([item['text'] for item in transcript_data])
                text = text.replace('\n', ' ').strip()
                
                response = {
                    'success': True,
                    'transcript': text,
                    'videoId': video_id,
                    'language': transcript.language_code
                }
                
            except TranscriptsDisabled:
                response = {
                    'success': False,
                    'error': 'Transcripts are disabled for this video',
                    'transcript': '',
                    'videoId': video_id
                }
            except NoTranscriptFound:
                response = {
                    'success': False,
                    'error': 'No transcript found for this video',
                    'transcript': '',
                    'videoId': video_id
                }
            except VideoUnavailable:
                response = {
                    'success': False,
                    'error': 'Video is unavailable',
                    'transcript': '',
                    'videoId': video_id
                }
            except Exception as e:
                response = {
                    'success': False,
                    'error': f'Error: {str(e)}',
                    'transcript': '',
                    'videoId': video_id
                }
            
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            response = {
                'success': False,
                'error': f'Server error: {str(e)}',
                'transcript': ''
            }
            self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

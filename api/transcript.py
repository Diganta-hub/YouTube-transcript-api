from youtube_transcript_api import YouTubeTranscriptApi
from http.server import BaseHTTPRequestHandler
import json
from urllib.parse import parse_qs, urlparse

class handler(BaseHTTPRequestHandler):
    """
    This is the main handler that processes requests
    When someone visits your API, this code runs
    """
    
    def do_GET(self):
        """Handle GET requests (when someone visits the URL)"""
        try:
            # Step 1: Set up response headers
            self.send_response(200)  # 200 means "success"
            self.send_header('Content-type', 'application/json')  # We're sending JSON
            self.send_header('Access-Control-Allow-Origin', '*')  # Allow any website to use this
            self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            
            # Step 2: Get the video ID from the URL
            # Example: /api/transcript?videoId=dQw4w9WgXcQ
            #          The videoId is: dQw4w9WgXcQ
            query = urlparse(self.path).query
            params = parse_qs(query)
            video_id = params.get('videoId', [None])[0]
            
            # Step 3: Check if video ID was provided
            if not video_id:
                self.end_headers()
                response = {
                    'success': False,
                    'error': 'No video ID provided',
                    'transcript': '',
                    'help': 'Add ?videoId=YOUR_VIDEO_ID to the URL'
                }
                self.wfile.write(json.dumps(response).encode())
                return
            
            # Step 4: Fetch the transcript from YouTube
            # This uses the youtube-transcript-api library
            transcript_list = YouTubeTranscriptApi.get_transcript(
                video_id,
                languages=['en', 'en-US', 'en-GB']  # Prefer English
            )
            
            # Step 5: Join all the text parts together
            # YouTube returns transcript in small chunks like:
            # [{"text": "Hello", "start": 0}, {"text": "World", "start": 1}]
            # We combine them into one string: "Hello World"
            full_text = ' '.join([item['text'] for item in transcript_list])
            
            # Step 6: Clean up the text
            full_text = full_text.replace('\n', ' ')  # Remove line breaks
            full_text = full_text.replace('  ', ' ')  # Remove double spaces
            full_text = full_text.strip()  # Remove spaces at start/end
            
            # Step 7: Send success response
            self.end_headers()
            response = {
                'success': True,
                'transcript': full_text,
                'videoId': video_id,
                'wordCount': len(full_text.split()),  # How many words
                'charCount': len(full_text)  # How many characters
            }
            # Convert to JSON and send
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            # If anything goes wrong, send error message
            self.end_headers()
            response = {
                'success': False,
                'error': str(e),
                'transcript': '',
                'videoId': video_id if 'video_id' in locals() else None
            }
            self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests (for CORS preflight)"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

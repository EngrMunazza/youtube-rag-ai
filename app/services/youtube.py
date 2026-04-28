import re
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url: str) -> str:
    """Extracts the 11-character YouTube video ID."""
    regex = r"(?:v=|\/|be\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(regex, url)
    if not match:
        raise ValueError("Invalid YouTube URL.")
    return match.group(1)

def get_transcript_text(video_id: str) -> list:
    """
    Fetches transcript using the modern .fetch() and .to_raw_data() 
    methods required by the latest library version.
    """
    try:
        # 1. Create a live instance of the API
        ytt_api = YouTubeTranscriptApi()
        
        # 2. Fetch the transcript (defaults to English)
        # returns a FetchedTranscript object
        fetched_transcript = ytt_api.fetch(video_id, languages=['en', 'en-US'])
        
        # 3. Convert to the list of dicts for our timestamps
        # returns: [{'text': '...', 'start': 0.0, 'duration': 0.0}, ...]
        return fetched_transcript.to_raw_data()
        
    except Exception as e:
        try:
            # Fallback if specific languages fail
            ytt_api = YouTubeTranscriptApi()
            fetched = ytt_api.fetch(video_id)
            return fetched.to_raw_data()
        except Exception as final_e:
            raise Exception(f"YouTube Transcript Error: {str(final_e)}")

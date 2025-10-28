#!/usr/bin/env python3
"""
YouTube Collector: Fetches videos from a YouTube playlist and their transcripts.
"""

import logging
from typing import List, Dict, Optional, Any

import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

from utils import setup_logging

logger = setup_logging()

class YouTubeCollector:
    """
    Collects videos and transcripts from a YouTube playlist.
    """
    
    def __init__(self, playlist_id: str):
        """
        Initialize the YouTube collector with a playlist ID.
        
        Args:
            playlist_id: The YouTube playlist ID to collect videos from
        """
        self.playlist_id = playlist_id
        self.ydl_opts = {
            'quiet': True,
            'extract_flat': True,
            'force_generic_extractor': True,
        }
    
    def get_videos(self) -> List[Dict[str, Any]]:
        """
        Get all videos from the YouTube playlist.
        
        Returns:
            A list of video dictionaries with metadata
        """
        playlist_url = f"https://www.youtube.com/playlist?list={self.playlist_id}"
        logger.info(f"📥 Fetching videos from playlist: {playlist_url}")
        
        videos = []
        
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                playlist_info = ydl.extract_info(playlist_url, download=False)
                
                if 'entries' not in playlist_info:
                    logger.error("❌ No videos found in playlist")
                    return []
                
                for entry in playlist_info['entries']:
                    if entry is None:
                        continue
                    
                    # Get detailed video info
                    video_url = f"https://www.youtube.com/watch?v={entry['id']}"
                    video_info = ydl.extract_info(video_url, download=False)
                    
                    video_data = {
                        "video_id": entry['id'],
                        "title": video_info.get('title', 'Unknown Title'),
                        "description": video_info.get('description', ''),
                        "url": video_url,
                        "upload_date": video_info.get('upload_date', ''),
                        "channel": video_info.get('uploader', 'Unknown Channel'),
                        "duration": video_info.get('duration', 0)
                    }
                    
                    videos.append(video_data)
                    logger.info(f"✅ Found video: {video_data['title']}")
            
            logger.info(f"✅ Successfully fetched {len(videos)} videos from playlist")
            return videos
            
        except Exception as e:
            logger.error(f"❌ Error fetching videos from playlist: {str(e)}")
            return []
    
    def get_transcript(self, video_id: str) -> Optional[str]:
        """
        Get the transcript for a YouTube video.
        
        Args:
            video_id: The YouTube video ID
            
        Returns:
            The transcript text if available, None otherwise
        """
        logger.info(f"📥 Fetching transcript for video ID: {video_id}")
        
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            
            # Try to get English transcript first
            try:
                transcript = transcript_list.find_transcript(['en'])
            except:
                # If English not available, get the first available transcript
                transcript = transcript_list.find_transcript(['en-US', 'en-GB'])
                
            transcript_data = transcript.fetch()
            
            # Combine all transcript parts into a single string
            full_transcript = " ".join([part['text'] for part in transcript_data])
            
            logger.info(f"✅ Successfully fetched transcript ({len(full_transcript)} characters)")
            return full_transcript
            
        except (TranscriptsDisabled, NoTranscriptFound) as e:
            logger.warning(f"⚠️ No transcript available for video {video_id}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching transcript for video {video_id}: {str(e)}")
            return None
#!/usr/bin/env python3
"""
Summarizer: Uses OpenAI GPT to generate summaries of YouTube videos.
"""

import logging
from typing import Dict, Any

import openai

from utils import setup_logging

logger = setup_logging()

class Summarizer:
    """
    Generates summaries of YouTube videos using OpenAI GPT.
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the summarizer with an OpenAI API key.
        
        Args:
            api_key: The OpenAI API key
        """
        self.api_key = api_key
        openai.api_key = api_key
    
    def summarize(self, video: Dict[str, Any], transcript: str) -> Dict[str, Any]:
        """
        Summarize a YouTube video using its transcript.
        
        Args:
            video: Dictionary containing video metadata
            transcript: The video transcript text
            
        Returns:
            Dictionary containing the video metadata and summary
        """
        logger.info(f"🧠 Summarizing video: {video['title']}")
        
        # Truncate transcript if it's too long (OpenAI has token limits)
        max_transcript_length = 15000  # Adjust based on token limits
        truncated_transcript = transcript[:max_transcript_length]
        if len(transcript) > max_transcript_length:
            logger.warning(f"⚠️ Transcript truncated from {len(transcript)} to {max_transcript_length} characters")
        
        try:
            # Create prompt for GPT
            prompt = f"""
            Please summarize the following YouTube video transcript:
            
            Title: {video['title']}
            Channel: {video['channel']}
            
            Transcript:
            {truncated_transcript}
            
            Please provide:
            1. 5 key bullet points (most important takeaways)
            2. A 150-word summary of the content
            3. Relevant tags (include #learning, #youtube, #education and add more specific ones)
            
            Format your response in Markdown.
            """
            
            # Call OpenAI API
            response = openai.ChatCompletion.create(
                model="gpt-4",  # Use GPT-4 or the latest available model
                messages=[
                    {"role": "system", "content": "You are an educational content summarizer. Your task is to extract key information from YouTube video transcripts and present it in a clear, concise format."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.5
            )
            
            summary_text = response.choices[0].message.content
            
            # Create summary object
            summary = {
                "video_id": video["video_id"],
                "title": video["title"],
                "url": video["url"],
                "channel": video["channel"],
                "upload_date": video["upload_date"],
                "summary": summary_text
            }
            
            logger.info(f"✅ Successfully summarized video: {video['title']}")
            return summary
            
        except Exception as e:
            logger.error(f"❌ Error summarizing video {video['title']}: {str(e)}")
            # Return basic summary with error message
            return {
                "video_id": video["video_id"],
                "title": video["title"],
                "url": video["url"],
                "channel": video["channel"],
                "upload_date": video["upload_date"],
                "summary": f"*Error generating summary: {str(e)}*"
            }
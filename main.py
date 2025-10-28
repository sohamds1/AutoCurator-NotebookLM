#!/usr/bin/env python3
"""
AutoCurator-NotebookLM: Main entry point for the application.
This script orchestrates the entire workflow:
1. Collecting YouTube videos from a playlist
2. Summarizing them using OpenAI GPT
3. Building weekly digests
4. Uploading to Google Drive
5. Sending email notifications
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from youtube_collector import YouTubeCollector
from summarizer import Summarizer
from digest_builder import DigestBuilder
from drive_uploader import DriveUploader
from notifier_gmail import GmailNotifier
from notifier_sendgrid import SendGridNotifier
from utils import setup_logging, ensure_storage_exists

# Setup logging with rich formatting
logger = setup_logging()

def load_state():
    """Load the current state from storage/state.json"""
    state_file = Path("storage/state.json")
    if not state_file.exists():
        logger.info("✅ No state file found. Creating a new one.")
        return {"last_run": None, "processed_videos": []}
    
    with open(state_file, "r") as f:
        return json.load(f)

def save_state(state):
    """Save the current state to storage/state.json"""
    state_file = Path("storage/state.json")
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)
    logger.info("✅ State saved successfully")

def main():
    """Main function to run the AutoCurator workflow"""
    # Ensure storage directory exists
    ensure_storage_exists()
    
    # Load environment variables
    load_dotenv()
    
    # Required environment variables
    required_vars = ["OPENAI_API_KEY", "GOOGLE_DRIVE_FOLDER_ID", "YT_PLAYLIST_ID"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        logger.error("Please check your .env file")
        return
    
    # Load the current state
    state = load_state()
    
    # Initialize components
    youtube_collector = YouTubeCollector(os.getenv("YT_PLAYLIST_ID"))
    summarizer = Summarizer(os.getenv("OPENAI_API_KEY"))
    digest_builder = DigestBuilder()
    drive_uploader = DriveUploader(os.getenv("GOOGLE_DRIVE_FOLDER_ID"))
    
    # 1. Collect new videos from YouTube playlist
    logger.info("🚀 Collecting videos from YouTube playlist...")
    videos = youtube_collector.get_videos()
    
    # Filter out already processed videos
    new_videos = [v for v in videos if v["video_id"] not in state["processed_videos"]]
    
    if not new_videos:
        logger.info("✅ No new videos to process")
        return
    
    logger.info(f"✅ Found {len(new_videos)} new videos to process")
    
    # 2. Summarize each video
    logger.info("🚀 Summarizing videos...")
    summaries = []
    for video in new_videos:
        try:
            transcript = youtube_collector.get_transcript(video["video_id"])
            if transcript:
                summary = summarizer.summarize(video, transcript)
                summaries.append(summary)
                # Add to processed videos
                state["processed_videos"].append(video["video_id"])
            else:
                logger.warning(f"⚠️ No transcript available for video: {video['title']}")
        except Exception as e:
            logger.error(f"❌ Error processing video {video['title']}: {str(e)}")
    
    if not summaries:
        logger.info("✅ No summaries generated")
        return
    
    # 3. Build weekly digest
    logger.info("🚀 Building weekly digest...")
    week_number = datetime.now().isocalendar()[1]
    digest_content = digest_builder.build_digest(summaries, week_number)
    
    # 4. Upload to Google Drive
    logger.info("🚀 Uploading digest to Google Drive...")
    digest_title = f"Week {week_number} – YouTube AutoDigest"
    drive_url = drive_uploader.upload_digest(digest_content, digest_title)
    
    if not drive_url:
        logger.error("❌ Failed to upload digest to Google Drive")
        return
    
    logger.info(f"✅ Digest uploaded to Google Drive: {drive_url}")
    
    # 5. Send email notification if enabled
    if os.getenv("ENABLE_EMAIL", "false").lower() == "true":
        logger.info("🚀 Sending email notification...")
        
        # Prepare email content
        email_subject = f"Your Weekly YouTube AutoDigest (Week {week_number}) is ready"
        email_body = f"Your Weekly YouTube AutoDigest for Week {week_number} is ready!\n\n"
        email_body += "Videos summarized this week:\n"
        
        for summary in summaries:
            email_body += f"- {summary['title']}\n"
        
        email_body += f"\nView the full digest here: {drive_url}\n"
        email_body += "\nThis digest has been automatically added to your NotebookLM sources."
        
        # Determine which email service to use
        if os.getenv("SENDGRID_API_KEY"):
            notifier = SendGridNotifier()
            success = notifier.send_notification(email_subject, email_body)
        else:
            notifier = GmailNotifier()
            success = notifier.send_notification(email_subject, email_body)
        
        if success:
            logger.info("✅ Email notification sent successfully")
        else:
            logger.error("❌ Failed to send email notification")
    
    # Update state with last run time
    state["last_run"] = datetime.now().isoformat()
    save_state(state)
    
    logger.info("✅ AutoCurator process completed successfully!")

if __name__ == "__main__":
    main()
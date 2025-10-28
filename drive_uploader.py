#!/usr/bin/env python3
"""
Drive Uploader: Uploads digests to Google Drive.
"""

import os
import logging
import pickle
from typing import Optional
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaInMemoryUpload

from utils import setup_logging

logger = setup_logging()

# Define the scopes
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class DriveUploader:
    """
    Uploads digests to Google Drive.
    """
    
    def __init__(self, folder_id: str):
        """
        Initialize the Drive uploader with a folder ID.
        
        Args:
            folder_id: The Google Drive folder ID to upload to
        """
        self.folder_id = folder_id
    
    def _get_credentials(self) -> Optional[Credentials]:
        """
        Get Google API credentials.
        
        Returns:
            Google API credentials if available, None otherwise
        """
        creds = None
        token_path = Path("token.pickle")
        
        # Load existing credentials from token.pickle
        if token_path.exists():
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # If credentials don't exist or are invalid, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                client_secret_path = Path("client_secret.json")
                if not client_secret_path.exists():
                    logger.error("❌ client_secret.json not found. Please download it from Google Cloud Console.")
                    return None
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    "client_secret.json", SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)
        
        return creds
    
    def upload_digest(self, content: str, title: str) -> Optional[str]:
        """
        Upload a digest to Google Drive.
        
        Args:
            content: The Markdown content of the digest
            title: The title of the digest
            
        Returns:
            The URL of the uploaded file if successful, None otherwise
        """
        logger.info(f"📤 Uploading digest to Google Drive: {title}")
        
        creds = self._get_credentials()
        if not creds:
            logger.error("❌ Failed to get Google API credentials")
            return None
        
        try:
            # Build the Drive API client
            service = build('drive', 'v3', credentials=creds)
            
            # Convert Markdown to Google Docs format (simple approach)
            # For a more sophisticated conversion, consider using a Markdown to HTML converter
            
            # Create file metadata
            file_metadata = {
                'name': title,
                'mimeType': 'application/vnd.google-apps.document',
                'parents': [self.folder_id]
            }
            
            # Create media
            media = MediaInMemoryUpload(
                content.encode('utf-8'),
                mimetype='text/markdown',
                resumable=True
            )
            
            # Upload file
            file = service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink'
            ).execute()
            
            logger.info(f"✅ Successfully uploaded digest to Google Drive with ID: {file.get('id')}")
            return file.get('webViewLink')
            
        except HttpError as e:
            logger.error(f"❌ Google API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error uploading digest to Google Drive: {str(e)}")
            return None
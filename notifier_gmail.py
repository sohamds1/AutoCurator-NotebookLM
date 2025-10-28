#!/usr/bin/env python3
"""
Gmail Notifier: Sends email notifications using Gmail API.
"""

import os
import base64
import logging
import pickle
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from utils import setup_logging

logger = setup_logging()

# Define the scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailNotifier:
    """
    Sends email notifications using Gmail API.
    """
    
    def __init__(self):
        """Initialize the Gmail notifier."""
        self.from_email = os.getenv("EMAIL_FROM")
        self.to_email = os.getenv("EMAIL_TO")
    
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
    
    def send_notification(self, subject: str, body: str) -> bool:
        """
        Send an email notification.
        
        Args:
            subject: The email subject
            body: The email body
            
        Returns:
            True if the email was sent successfully, False otherwise
        """
        if not self.from_email or not self.to_email:
            logger.error("❌ Missing EMAIL_FROM or EMAIL_TO environment variables")
            return False
        
        logger.info(f"📧 Sending email notification to {self.to_email}")
        
        creds = self._get_credentials()
        if not creds:
            logger.error("❌ Failed to get Google API credentials")
            return False
        
        try:
            # Build the Gmail API client
            service = build('gmail', 'v1', credentials=creds)
            
            # Create the email message
            message = MIMEText(body)
            message['to'] = self.to_email
            message['from'] = self.from_email
            message['subject'] = subject
            
            # Encode the message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send the message
            service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            logger.info(f"✅ Successfully sent email notification to {self.to_email}")
            return True
            
        except HttpError as e:
            logger.error(f"❌ Gmail API error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Error sending email notification: {str(e)}")
            return False
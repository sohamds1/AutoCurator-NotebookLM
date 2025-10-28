#!/usr/bin/env python3
"""
SendGrid Notifier: Sends email notifications using SendGrid API.
"""

import os
import logging
from typing import Optional

import requests

from utils import setup_logging

logger = setup_logging()

class SendGridNotifier:
    """
    Sends email notifications using SendGrid API.
    """
    
    def __init__(self):
        """Initialize the SendGrid notifier."""
        self.api_key = os.getenv("SENDGRID_API_KEY")
        self.from_email = os.getenv("SENDGRID_FROM")
        self.to_email = os.getenv("SENDGRID_TO")
    
    def send_notification(self, subject: str, body: str) -> bool:
        """
        Send an email notification.
        
        Args:
            subject: The email subject
            body: The email body
            
        Returns:
            True if the email was sent successfully, False otherwise
        """
        if not self.api_key or not self.from_email or not self.to_email:
            logger.error("❌ Missing SendGrid configuration in environment variables")
            return False
        
        logger.info(f"📧 Sending email notification via SendGrid to {self.to_email}")
        
        try:
            url = "https://api.sendgrid.com/v3/mail/send"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "personalizations": [
                    {
                        "to": [{"email": self.to_email}]
                    }
                ],
                "from": {"email": self.from_email},
                "subject": subject,
                "content": [
                    {
                        "type": "text/plain",
                        "value": body
                    }
                ]
            }
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 202:
                logger.info(f"✅ Successfully sent email notification via SendGrid to {self.to_email}")
                return True
            else:
                logger.error(f"❌ SendGrid API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error sending email notification via SendGrid: {str(e)}")
            return False
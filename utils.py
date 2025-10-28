#!/usr/bin/env python3
"""
Utilities: Helper functions for the AutoCurator application.
"""

import os
import logging
from pathlib import Path
from typing import Any

def setup_logging() -> logging.Logger:
    """
    Set up logging with rich formatting.
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("autocurator")
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Create console handler
        handler = logging.StreamHandler()
        handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Add formatter to handler
        handler.setFormatter(formatter)
        
        # Add handler to logger
        logger.addHandler(handler)
    
    return logger

def ensure_storage_exists() -> None:
    """
    Ensure the storage directory exists.
    """
    storage_dir = Path("storage")
    if not storage_dir.exists():
        storage_dir.mkdir(parents=True)
        
        # Create empty state.json file
        state_file = storage_dir / "state.json"
        with open(state_file, "w") as f:
            f.write('{"last_run": null, "processed_videos": []}')
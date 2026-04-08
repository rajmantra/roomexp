"""
Instagram Post Generator Package
Automated social media post generation and publishing workflow using Pollinations.ai
"""

from .image_generator import ImageGenerator, get_available_models
from .caption_generator import CaptionGenerator, get_available_text_models
from .publisher import InstagramPublisher, LocalPublisher
from .workflow import (
    InstagramPostWorkflow,
    ContentScheduler,
    PostContentIdea,
    quick_post
)

__version__ = "1.0.0"

__all__ = [
    "ImageGenerator",
    "get_available_models",
    "CaptionGenerator", 
    "get_available_text_models",
    "InstagramPublisher",
    "LocalPublisher",
    "InstagramPostWorkflow",
    "ContentScheduler",
    "PostContentIdea",
    "quick_post"
]

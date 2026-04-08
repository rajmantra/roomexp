"""
Instagram Post Generator - Caption Generator Module
Uses Pollinations.ai API for text generation (captions)
"""

import json
import urllib.request
import urllib.parse
import urllib.error
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)


class CaptionGenerator:
    """Generate Instagram captions using Pollinations.ai text API"""
    
    # Default system prompt for caption generation
    DEFAULT_SYSTEM_PROMPT = """You are a creative social media manager who creates engaging Instagram captions.
Your captions should be:
- Short and punchy (under 2200 characters)
- Include relevant hashtags (3-5)
- Include emojis where appropriate
- Have a conversational tone
- Include a call-to-action when appropriate

Generate a caption based on the provided image description or topic."""
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://gen.pollinations.ai",
        model: str = "openai"
    ):
        """
        Initialize the caption generator.
        
        Args:
            api_key: Pollinations API key
            base_url: Base URL for Pollinations API
            model: Text model to use
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.model = model
    
    def generate_caption(
        self,
        image_description: str,
        style: str = "creative",
        include_hashtags: bool = True,
        max_length: int = 2200
    ) -> str:
        """
        Generate an Instagram caption based on an image description.
        
        Args:
            image_description: Description of the generated image
            style: Caption style (creative, professional, casual, motivational)
            include_hashtags: Whether to include hashtags
            max_length: Maximum caption length
        
        Returns:
            Generated caption text
        """
        style_prompts = {
            "creative": "Be creative, artistic, and expressive. Use vivid language.",
            "professional": "Be professional, informative, and polished.",
            "casual": "Be casual, friendly, and approachable. Use everyday language.",
            "motivational": "Be motivational, inspiring, and uplifting. Use powerful words."
        }
        
        style_instruction = style_prompts.get(style, style_prompts["creative"])
        
        user_message = f"""Create an Instagram caption for an image described as: "{image_description}"

{style_instruction}

Requirements:
- Maximum {max_length} characters
- {"Include 3-5 relevant hashtags at the end" if include_hashtags else "No hashtags"}
- Make it engaging and capture attention
- Include 1-2 relevant emojis"""
        
        # Use the OpenAI-compatible chat completions endpoint
        data = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.DEFAULT_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.8,
            "max_tokens": 500
        }).encode('utf-8')
        
        headers = {
            "Content-Type": "application/json"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        url = f"{self.base_url}/v1/chat/completions"
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        
        logger.info(f"Generating caption for: {image_description[:50]}...")
        
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if "choices" in result and len(result["choices"]) > 0:
                    caption = result["choices"][0]["message"]["content"]
                    logger.info(f"Caption generated successfully ({len(caption)} chars)")
                    return caption.strip()
                else:
                    logger.error(f"Unexpected API response: {result}")
                    return "Check out this amazing image! #AIArt"
                    
        except urllib.error.HTTPError as e:
            logger.error(f"Failed to generate caption: {e}")
            # Fallback caption
            return f"Check out this amazing image! {image_description[:50]}... #AIArt #DigitalArt"
        except Exception as e:
            logger.error(f"Error generating caption: {e}")
            return f"Check out this amazing image! {image_description[:50]}... #AIArt #DigitalArt"
    
    def generate_multiple_captions(
        self,
        image_description: str,
        num_captions: int = 3,
        style: str = "creative"
    ) -> List[str]:
        """
        Generate multiple caption options.
        
        Args:
            image_description: Description of the generated image
            num_captions: Number of captions to generate
            style: Caption style
        
        Returns:
            List of generated captions
        """
        user_message = f"""Create {num_captions} different Instagram captions for an image described as: "{image_description}"

Requirements for each caption:
- Short and engaging (under 2200 characters)
- Include 3-5 relevant hashtags at the end
- Use {style} tone
- Each caption should be unique and creative

Format your response as a numbered list, like:
1. First caption...
2. Second caption...
3. Third caption..."""
        
        data = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.DEFAULT_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.9,
            "max_tokens": 800
        }).encode('utf-8')
        
        headers = {"Content-Type": "application/json"}
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        url = f"{self.base_url}/v1/chat/completions"
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if "choices" in result and len(result["choices"]) > 0:
                    content = result["choices"][0]["message"]["content"]
                    # Parse numbered list
                    captions = []
                    for line in content.split('\n'):
                        line = line.strip()
                        if line and (line[0].isdigit() or line.startswith('-')):
                            # Remove number/bullet prefix
                            caption = line.lstrip('0123456789.-) ').strip()
                            if caption:
                                captions.append(caption)
                    return captions if captions else [content]
                return []
        except Exception as e:
            logger.error(f"Error generating multiple captions: {e}")
            return []
    
    def add_hashtags(
        self,
        caption: str,
        hashtags: Optional[List[str]] = None,
        num_hashtags: int = 5
    ) -> str:
        """
        Add hashtags to an existing caption.
        
        Args:
            caption: Existing caption text
            hashtags: Custom list of hashtags (uses defaults if not provided)
            num_hashtags: Number of hashtags to add
        
        Returns:
            Caption with hashtags appended
        """
        default_hashtags = [
            "#AIArt",
            "#DigitalArt", 
            "#GeneratedArt",
            "#MachineLearning",
            "#CreativeAI",
            "#ArtOfTheDay",
            "#NewArt",
            "#TechArt"
        ]
        
        selected = hashtags[:num_hashtags] if hashtags else default_hashtags[:num_hashtags]
        hashtag_string = " ".join(selected)
        
        if caption.endswith(hashtag_string):
            return caption
        
        return f"{caption}\n\n{hashtag_string}"


def get_available_text_models(api_key: Optional[str] = None, base_url: str = "https://gen.pollinations.ai") -> List[Dict]:
    """
    Get list of available text generation models.
    
    Args:
        api_key: Optional API key
        base_url: Base URL for API
    
    Returns:
        List of available text models
    """
    url = f"{base_url}/text/models"
    
    if api_key:
        url += f"?key={api_key}"
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data if isinstance(data, list) else []
    except Exception as e:
        logger.error(f"Failed to get text models: {e}")
        return []

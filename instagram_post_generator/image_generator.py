"""
Instagram Post Generator - Image Generation Module
Uses Pollinations.ai API for image generation
"""

import os
import json
import base64
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class ImageGenerator:
    """Generate images using Pollinations.ai API"""
    
    def __init__(self, api_key: str, base_url: str = "https://gen.pollinations.ai"):
        """
        Initialize the image generator.
        
        Args:
            api_key: Pollinations API key
            base_url: Base URL for Pollinations API
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.default_model = "flux"
    
    def generate_image(
        self,
        prompt: str,
        model: str = "flux",
        width: int = 1080,
        height: int = 1080,
        seed: Optional[int] = None,
        nologo: bool = True,
        quality: str = "medium"
    ) -> bytes:
        """
        Generate an image from a text prompt.
        
        Args:
            prompt: Text description of the image
            model: Model to use (flux, zimage, gptimage, etc.)
            width: Image width in pixels
            height: Image height in pixels
            seed: Seed for reproducible results
            nologo: If True, removes watermark
            quality: Image quality (low, medium, high, hd)
        
        Returns:
            Image data as bytes
        
        Raises:
            urllib.error.HTTPError: If the API request fails
        """
        # Build the URL with query parameters
        params = {
            "prompt": prompt,
            "model": model,
            "width": width,
            "height": height,
            "nologo": str(nologo).lower(),
            "quality": quality,
            "seed": seed if seed is not None else -1
        }
        
        # Add API key if provided
        if self.api_key:
            params["key"] = self.api_key
        
        # Build the full URL
        query_string = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
        url = f"{self.base_url}/image/{urllib.parse.quote(prompt)}?{query_string}"
        
        logger.info(f"Generating image with prompt: {prompt}")
        
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                image_data = response.read()
                logger.info(f"Image generated successfully ({len(image_data)} bytes)")
                return image_data
        except urllib.error.HTTPError as e:
            logger.error(f"Failed to generate image: {e}")
            raise
    
    def generate_image_with_reference(
        self,
        prompt: str,
        reference_image_url: str,
        model: str = "flux",
        width: int = 1080,
        height: int = 1080
    ) -> bytes:
        """
        Generate an image with a reference image (image-to-image).
        
        Args:
            prompt: Text description of the desired output
            reference_image_url: URL of the reference image
            model: Model to use
            width: Image width
            height: Image height
        
        Returns:
            Image data as bytes
        """
        # For models that support reference images, we use the OpenAI-compatible endpoint
        # This requires making a POST request with JSON body
        data = json.dumps({
            "prompt": prompt,
            "model": model,
            "size": f"{width}x{height}",
            "image": {
                "url": reference_image_url
            }
        }).encode('utf-8')
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "image/jpeg"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        url = f"{self.base_url}/v1/images/generations"
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        
        logger.info(f"Generating image with reference: {reference_image_url}")
        
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                image_data = response.read()
                logger.info(f"Image generated successfully ({len(image_data)} bytes)")
                return image_data
        except urllib.error.HTTPError as e:
            logger.error(f"Failed to generate image: {e}")
            raise
    
    def save_image(self, image_data: bytes, output_path: str) -> str:
        """
        Save image data to a file.
        
        Args:
            image_data: Image data as bytes
            output_path: Path where to save the image
        
        Returns:
            Full path to the saved image
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'wb') as f:
            f.write(image_data)
        
        logger.info(f"Image saved to: {output_path}")
        return output_path
    
    def generate_and_save(
        self,
        prompt: str,
        output_path: str,
        model: str = "flux",
        width: int = 1080,
        height: int = 1080,
        **kwargs
    ) -> str:
        """
        Generate an image and save it to a file.
        
        Args:
            prompt: Text description of the image
            output_path: Path where to save the image
            model: Model to use
            width: Image width
            height: Image height
            **kwargs: Additional parameters for generate_image
        
        Returns:
            Full path to the saved image
        """
        image_data = self.generate_image(
            prompt=prompt,
            model=model,
            width=width,
            height=height,
            **kwargs
        )
        return self.save_image(image_data, output_path)


def get_available_models(api_key: Optional[str] = None, base_url: str = "https://gen.pollinations.ai") -> List[dict]:
    """
    Get list of available image generation models.
    
    Args:
        api_key: Optional API key
        base_url: Base URL for API
    
    Returns:
        List of available models
    """
    url = f"{base_url}/image/models"
    
    if api_key:
        url += f"?key={api_key}"
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data if isinstance(data, list) else []
    except Exception as e:
        logger.error(f"Failed to get models: {e}")
        return []

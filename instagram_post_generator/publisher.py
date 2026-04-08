"""
Instagram Post Generator - Instagram Publisher Module
Handles publishing posts to Instagram via Graph API
"""

import os
import json
import time
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from pathlib import Path
import logging
import hashlib

logger = logging.getLogger(__name__)


class InstagramPublisher:
    """Publish posts to Instagram using Instagram Graph API"""
    
    def __init__(
        self,
        access_token: str,
        instagram_business_id: str,
        base_url: str = "https://graph.facebook.com/v18.0"
    ):
        """
        Initialize the Instagram publisher.
        
        Args:
            access_token: Facebook access token with Instagram permissions
            instagram_business_id: Instagram business account ID
            base_url: Facebook Graph API base URL
        """
        self.access_token = access_token
        self.instagram_business_id = instagram_business_id
        self.base_url = base_url.rstrip('/')
    
    def create_media_container(
        self,
        image_url: str,
        caption: str,
        is_carousel: bool = False
    ) -> Dict:
        """
        Create a media container for posting.
        
        Args:
            image_url: URL of the image to post
            caption: Post caption
            is_carousel: Whether this is a carousel post
        
        Returns:
            Container creation response with media ID
        """
        endpoint = f"{self.base_url}/{self.instagram_business_id}/media"
        
        params = {
            "image_url": image_url,
            "caption": caption,
            "access_token": self.access_token
        }
        
        if is_carousel:
            params["media_type"] = "CAROUSEL"
        
        data = urllib.parse.urlencode(params).encode('utf-8')
        
        logger.info(f"Creating media container for: {caption[:30]}...")
        
        try:
            request = urllib.request.Request(endpoint, data=data, method="POST")
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"Media container created: {result.get('id')}")
                return result
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            logger.error(f"Failed to create media container: {e} - {error_body}")
            raise
    
    def create_carousel_container(
        self,
        image_urls: List[str],
        caption: str
    ) -> str:
        """
        Create a carousel (multiple images) media container.
        
        Args:
            image_urls: List of image URLs
            caption: Post caption
        
        Returns:
            Carousel container ID
        """
        # First create child media
        children = []
        for i, image_url in enumerate(image_urls):
            child_params = {
                "image_url": image_url,
                "access_token": self.access_token
            }
            endpoint = f"{self.base_url}/{self.instagram_business_id}/media"
            data = urllib.parse.urlencode(child_params).encode('utf-8')
            
            request = urllib.request.Request(endpoint, data=data, method="POST")
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode('utf-8'))
                children.append(result.get('id'))
                logger.info(f"Created carousel child {i+1}: {result.get('id')}")
        
        # Create carousel container
        carousel_params = {
            "media_type": "CAROUSEL",
            "children": ",".join(children),
            "caption": caption,
            "access_token": self.access_token
        }
        
        endpoint = f"{self.base_url}/{self.instagram_business_id}/media"
        data = urllib.parse.urlencode(carousel_params).encode('utf-8')
        
        request = urllib.request.Request(endpoint, data=data, method="POST")
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            logger.info(f"Carousel container created: {result.get('id')}")
            return result.get('id')
    
    def publish_media(self, container_id: str) -> Dict:
        """
        Publish media from a container.
        
        Args:
            container_id: Media container ID
        
        Returns:
            Publication response with post ID
        """
        endpoint = f"{self.base_url}/{self.instagram_business_id}/media_publish"
        
        params = {
            "creation_id": container_id,
            "access_token": self.access_token
        }
        
        data = urllib.parse.urlencode(params).encode('utf-8')
        
        logger.info(f"Publishing media: {container_id}")
        
        try:
            request = urllib.request.Request(endpoint, data=data, method="POST")
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"Media published: {result.get('id')}")
                return result
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            logger.error(f"Failed to publish media: {e} - {error_body}")
            raise
    
    def post_image(
        self,
        image_url: str,
        caption: str,
        wait_for_publish: bool = True
    ) -> str:
        """
        Post an image to Instagram.
        
        Args:
            image_url: URL of the image to post
            caption: Post caption
            wait_for_publish: Whether to wait for the post to be published
        
        Returns:
            Post ID
        """
        # Step 1: Create media container
        container = self.create_media_container(image_url, caption)
        container_id = container.get('id')
        
        if not container_id:
            raise ValueError("Failed to get container ID from response")
        
        # Step 2: Publish the media
        result = self.publish_media(container_id)
        
        return result.get('id', 'unknown')
    
    def post_carousel(
        self,
        image_urls: List[str],
        caption: str
    ) -> str:
        """
        Post a carousel (multiple images) to Instagram.
        
        Args:
            image_urls: List of image URLs
            caption: Post caption
        
        Returns:
            Post ID
        """
        carousel_id = self.create_carousel_container(image_urls, caption)
        result = self.publish_media(carousel_id)
        return result.get('id', 'unknown')
    
    def schedule_post(
        self,
        image_url: str,
        caption: str,
        publish_time: datetime
    ) -> Dict:
        """
        Schedule a post for later publication.
        
        Args:
            image_url: URL of the image
            caption: Post caption
            publish_time: When to publish the post
        
        Returns:
            Scheduled post info
        """
        # Instagram Graph API allows scheduling via creation
        # The publish_time must be at least 15 minutes in the future
        endpoint = f"{self.base_url}/{self.instagram_business_id}/media"
        
        # Convert publish_time to Unix timestamp
        timestamp = int(publish_time.timestamp())
        
        params = {
            "image_url": image_url,
            "caption": caption,
            "publish_time": timestamp,
            "access_token": self.access_token
        }
        
        data = urllib.parse.urlencode(params).encode('utf-8')
        
        logger.info(f"Scheduling post for: {publish_time}")
        
        request = urllib.request.Request(endpoint, data=data, method="POST")
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode('utf-8'))
            logger.info(f"Post scheduled: {result.get('id')}")
            return result
    
    def get_media_info(self, media_id: str) -> Dict:
        """
        Get information about a published post.
        
        Args:
            media_id: Instagram media ID
        
        Returns:
            Media information
        """
        endpoint = f"{self.base_url}/{media_id}"
        
        params = {
            "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count",
            "access_token": self.access_token
        }
        
        query_string = urllib.parse.urlencode(params)
        url = f"{endpoint}?{query_string}"
        
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    
    def delete_media(self, media_id: str) -> bool:
        """
        Delete a media post.
        
        Args:
            media_id: Instagram media ID
        
        Returns:
            True if successful
        """
        endpoint = f"{self.base_url}/{media_id}"
        
        params = {
            "access_token": self.access_token
        }
        
        data = urllib.parse.urlencode(params).encode('utf-8')
        request = urllib.request.Request(endpoint, data=data, method="DELETE")
        
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result.get('success', False)
        except Exception as e:
            logger.error(f"Failed to delete media: {e}")
            return False


class LocalPublisher:
    """Save posts locally for manual posting or testing"""
    
    def __init__(self, output_directory: str = "./generated_posts"):
        """
        Initialize the local publisher.
        
        Args:
            output_directory: Directory to save posts
        """
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)
    
    def save_post(
        self,
        image_data: bytes,
        caption: str,
        filename_prefix: Optional[str] = None
    ) -> str:
        """
        Save a post locally.
        
        Args:
            image_data: Image data as bytes
            caption: Post caption
            filename_prefix: Optional prefix for the filename
        
        Returns:
            Path to saved files
        """
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if filename_prefix:
            base_name = f"{filename_prefix}_{timestamp}"
        else:
            base_name = f"post_{timestamp}"
        
        # Save image
        image_path = self.output_directory / f"{base_name}.jpg"
        with open(image_path, 'wb') as f:
            f.write(image_data)
        
        # Save caption
        caption_path = self.output_directory / f"{base_name}_caption.txt"
        with open(caption_path, 'w', encoding='utf-8') as f:
            f.write(caption)
        
        # Save metadata
        metadata = {
            "image_path": str(image_path),
            "caption_path": str(caption_path),
            "created_at": datetime.now().isoformat(),
            "caption": caption
        }
        
        metadata_path = self.output_directory / f"{base_name}_metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Post saved to: {self.output_directory}")
        return str(self.output_directory / base_name)
    
    def list_saved_posts(self) -> List[Dict]:
        """
        List all saved posts.
        
        Returns:
            List of post metadata
        """
        posts = []
        
        for metadata_file in self.output_directory.glob("*_metadata.json"):
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    posts.append(json.load(f))
            except Exception as e:
                logger.error(f"Failed to read {metadata_file}: {e}")
        
        return sorted(posts, key=lambda x: x.get('created_at', ''), reverse=True)
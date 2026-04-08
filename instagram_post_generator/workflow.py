"""
Instagram Post Generator - Main Workflow Orchestrator
Coordinates image generation, caption creation, and publishing
"""

import os
import yaml
import json
import logging
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict

from .image_generator import ImageGenerator
from .caption_generator import CaptionGenerator
from .publisher import InstagramPublisher, LocalPublisher

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PostContentIdea:
    """Represents a content idea for post generation"""
    
    def __init__(
        self,
        prompt: str,
        image_description: Optional[str] = None,
        style: str = "creative",
        aspect_ratio: str = "1:1",
        custom_hashtags: Optional[List[str]] = None
    ):
        self.prompt = prompt
        self.image_description = image_description or prompt
        self.style = style
        self.aspect_ratio = aspect_ratio
        self.custom_hashtags = custom_hashtags
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PostContentIdea':
        return cls(
            prompt=data.get('prompt', ''),
            image_description=data.get('image_description'),
            style=data.get('style', 'creative'),
            aspect_ratio=data.get('aspect_ratio', '1:1'),
            custom_hashtags=data.get('custom_hashtags')
        )


class InstagramPostWorkflow:
    """
    Main workflow orchestrator for automated Instagram post generation and publishing.
    
    This workflow:
    1. Generates images using Pollinations.ai
    2. Creates engaging captions using AI
    3. Publishes to Instagram (or saves locally)
    """
    
    # Aspect ratio to dimensions mapping
    ASPECT_RATIOS = {
        "1:1": (1080, 1080),     # Square
        "4:5": (1080, 1350),     # Portrait
        "1.91:1": (1080, 566),   # Landscape
        "9:16": (1080, 1920)     # Story
    }
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize the workflow with configuration.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        
        # Initialize components
        pollinations_config = self.config.get('pollinations', {})
        self.image_generator = ImageGenerator(
            api_key=pollinations_config.get('api_key', ''),
            base_url=pollinations_config.get('base_url', 'https://gen.pollinations.ai')
        )
        
        self.caption_generator = CaptionGenerator(
            api_key=pollinations_config.get('api_key', ''),
            base_url=pollinations_config.get('base_url', 'https://gen.pollinations.ai'),
            model=pollinations_config.get('text_model', 'openai')
        )
        
        # Initialize publishers
        instagram_config = self.config.get('instagram', {})
        
        self.instagram_publisher = None
        if instagram_config.get('access_token') and instagram_config.get('instagram_business_id'):
            self.instagram_publisher = InstagramPublisher(
                access_token=instagram_config['access_token'],
                instagram_business_id=instagram_config['instagram_business_id']
            )
        
        posts_config = self.config.get('posts', {})
        self.local_publisher = LocalPublisher(
            output_directory=posts_config.get('output_directory', './generated_posts')
        )
        
        self.hashtag_template = self.config.get('templates', {}).get('hashtags', [
            "#AIArt", "#DigitalArt", "#GeneratedArt", "#MachineLearning", "#CreativeAI"
        ])
        
        logger.info("Instagram Post Workflow initialized")
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}, using defaults")
            return {}
    
    def generate_single_post(
        self,
        prompt: str,
        style: str = "creative",
        aspect_ratio: str = "1:1",
        publish: bool = False,
        schedule_time: Optional[datetime] = None
    ) -> Dict:
        """
        Generate and optionally publish a single post.
        
        Args:
            prompt: Image generation prompt
            style: Caption style (creative, professional, casual, motivational)
            aspect_ratio: Image aspect ratio
            publish: Whether to publish to Instagram immediately
            schedule_time: Optional time to schedule the post
        
        Returns:
            Dictionary with post details
        """
        logger.info(f"Generating post for prompt: {prompt[:50]}...")
        
        # Step 1: Generate image
        width, height = self.ASPECT_RATIOS.get(aspect_ratio, (1080, 1080))
        
        try:
            image_data = self.image_generator.generate_image(
                prompt=prompt,
                width=width,
                height=height,
                quality="high"
            )
            logger.info(f"Image generated: {len(image_data)} bytes")
        except Exception as e:
            logger.error(f"Failed to generate image: {e}")
            return {"success": False, "error": f"Image generation failed: {str(e)}"}
        
        # Step 2: Generate caption
        try:
            caption = self.caption_generator.generate_caption(
                image_description=prompt,
                style=style,
                include_hashtags=True
            )
            logger.info(f"Caption generated: {len(caption)} characters")
        except Exception as e:
            logger.error(f"Failed to generate caption: {e}")
            caption = f"Check out this amazing image! {prompt[:100]}... #AIArt #DigitalArt"
        
        # Step 3: Save locally or publish
        result = {
            "success": True,
            "prompt": prompt,
            "caption": caption,
            "aspect_ratio": aspect_ratio,
            "generated_at": datetime.now().isoformat()
        }
        
        # Save locally
        try:
            saved_path = self.local_publisher.save_post(image_data, caption)
            result["local_path"] = saved_path
            logger.info(f"Post saved locally: {saved_path}")
        except Exception as e:
            logger.error(f"Failed to save post locally: {e}")
            result["local_save_error"] = str(e)
        
        # Publish to Instagram or schedule
        if publish or schedule_time:
            if not self.instagram_publisher:
                logger.warning("Instagram publisher not configured, skipping publish")
                result["publish_status"] = "skipped - no Instagram credentials"
            else:
                try:
                    # For now, we can only save locally as Instagram requires a publicly accessible image URL
                    # In production, you'd upload to a cloud storage first
                    logger.warning("Instagram publishing requires image URL. Use local save for now.")
                    result["publish_status"] = "skipped - needs image hosting"
                except Exception as e:
                    logger.error(f"Failed to publish to Instagram: {e}")
                    result["publish_status"] = f"failed: {str(e)}"
        
        return result
    
    def generate_batch(
        self,
        ideas: List[PostContentIdea],
        output_json: Optional[str] = None
    ) -> List[Dict]:
        """
        Generate multiple posts from a list of content ideas.
        
        Args:
            ideas: List of PostContentIdea objects
            output_json: Optional path to save results as JSON
        
        Returns:
            List of result dictionaries
        """
        results = []
        
        for i, idea in enumerate(ideas):
            logger.info(f"Generating post {i+1}/{len(ideas)}: {idea.prompt[:30]}...")
            
            result = self.generate_single_post(
                prompt=idea.prompt,
                style=idea.style,
                aspect_ratio=idea.aspect_ratio
            )
            results.append(result)
            
            # Small delay between posts to avoid rate limiting
            import time
            time.sleep(1)
        
        # Save results to JSON if requested
        if output_json:
            with open(output_json, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Batch results saved to: {output_json}")
        
        return results
    
    def generate_from_template(
        self,
        template_prompts: List[str],
        variation_count: int = 1
    ) -> List[Dict]:
        """
        Generate posts from a list of template prompts with variations.
        
        Args:
            template_prompts: List of base prompts
            variation_count: Number of variations to generate per prompt
        
        Returns:
            List of generated post results
        """
        results = []
        
        for base_prompt in template_prompts:
            for i in range(variation_count):
                # Add variation suffix
                prompt = f"{base_prompt}, variation {i+1}"
                
                result = self.generate_single_post(prompt)
                results.append(result)
                
                import time
                time.sleep(1)
        
        return results


class ContentScheduler:
    """Schedule and manage post publishing"""
    
    def __init__(self, workflow: InstagramPostWorkflow):
        self.workflow = workflow
        self.scheduled_posts: List[Dict] = []
    
    def schedule_post(
        self,
        prompt: str,
        schedule_time: datetime,
        style: str = "creative"
    ) -> str:
        """
        Schedule a post for later generation and publishing.
        
        Args:
            prompt: Image prompt
            schedule_time: When to publish
            style: Caption style
        
        Returns:
            Schedule ID
        """
        schedule_id = hashlib.md5(
            f"{prompt}{schedule_time.isoformat()}".encode()
        ).hexdigest()[:8]
        
        scheduled_post = {
            "id": schedule_id,
            "prompt": prompt,
            "schedule_time": schedule_time.isoformat(),
            "style": style,
            "status": "pending"
        }
        
        self.scheduled_posts.append(scheduled_post)
        logger.info(f"Post scheduled for {schedule_time}: {schedule_id}")
        
        return schedule_id
    
    def get_pending_posts(self) -> List[Dict]:
        """Get all pending scheduled posts"""
        now = datetime.now()
        pending = []
        
        for post in self.scheduled_posts:
            if post['status'] == 'pending':
                schedule_time = datetime.fromisoformat(post['schedule_time'])
                if schedule_time <= now:
                    pending.append(post)
        
        return pending
    
    def process_scheduled_posts(self) -> List[Dict]:
        """Process all due scheduled posts"""
        pending = self.get_pending_posts()
        results = []
        
        for post in pending:
            result = self.workflow.generate_single_post(
                prompt=post['prompt'],
                style=post['style'],
                publish=True
            )
            result['schedule_id'] = post['id']
            results.append(result)
            
            # Update status
            post['status'] = 'completed' if result['success'] else 'failed'
        
        return results


# Convenience function for quick post generation
def quick_post(
    prompt: str,
    config_path: str = "config.yaml",
    publish: bool = False
) -> Dict:
    """
    Quickly generate a post with minimal configuration.
    
    Args:
        prompt: Image generation prompt
        config_path: Path to config file
        publish: Whether to publish to Instagram
    
    Returns:
        Post result dictionary
    """
    workflow = InstagramPostWorkflow(config_path)
    return workflow.generate_single_post(prompt=prompt, publish=publish)


# Example usage and testing
if __name__ == "__main__":
    # Example: Generate a test post
    print("Testing Instagram Post Workflow...")
    
    # Create a simple workflow (will use defaults/config)
    workflow = InstagramPostWorkflow("config.yaml")
    
    # Generate a test post
    result = workflow.generate_single_post(
        prompt="A futuristic city with neon lights at night, cyberpunk aesthetic",
        style="creative"
    )
    
    print(f"\nResult: {json.dumps(result, indent=2)}")
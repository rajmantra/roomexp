"""
Example usage of the Instagram Post Generator
"""

import json
from datetime import datetime, timedelta
from instagram_post_generator import (
    InstagramPostWorkflow,
    ContentScheduler,
    PostContentIdea,
    quick_post
)


def example_single_post():
    """Generate a single post"""
    print("=" * 50)
    print("Example 1: Generate a single post")
    print("=" * 50)
    
    # Using quick_post for simple usage
    result = quick_post(
        prompt="A serene mountain landscape at sunrise with golden light",
        publish=False  # Save locally only
    )
    
    print(f"Success: {result.get('success')}")
    print(f"Caption: {result.get('caption', '')[:100]}...")
    print(f"Saved to: {result.get('local_path')}")
    print()


def example_workflow():
    """Using the full workflow"""
    print("=" * 50)
    print("Example 2: Using the full workflow")
    print("=" * 50)
    
    # Initialize workflow
    workflow = InstagramPostWorkflow("config.yaml")
    
    # Generate a post with custom settings
    result = workflow.generate_single_post(
        prompt="A futuristic robot creating art in a studio",
        style="creative",
        aspect_ratio="1:1",
        publish=False
    )
    
    print(f"Success: {result.get('success')}")
    print(f"Prompt: {result.get('prompt')}")
    print(f"Aspect Ratio: {result.get('aspect_ratio')}")
    print(f"Generated at: {result.get('generated_at')}")
    print(f"Caption: {result.get('caption', '')[:150]}...")
    print()


def example_batch():
    """Generate multiple posts"""
    print("=" * 50)
    print("Example 3: Batch generation")
    print("=" * 50)
    
    workflow = InstagramPostWorkflow("config.yaml")
    
    # Define content ideas
    ideas = [
        PostContentIdea(
            prompt="A colorful abstract geometric pattern",
            style="creative",
            aspect_ratio="1:1"
        ),
        PostContentIdea(
            prompt="A peaceful forest with morning mist",
            style="professional",
            aspect_ratio="4:5"
        ),
        PostContentIdea(
            prompt="A cyberpunk city street at night",
            style="creative",
            aspect_ratio="1:1"
        ),
    ]
    
    # Generate all posts
    results = workflow.generate_batch(ideas)
    
    print(f"Generated {len(results)} posts:")
    for i, result in enumerate(results, 1):
        print(f"  {i}. Success: {result.get('success')}")
    
    print()


def example_scheduling():
    """Schedule posts for later"""
    print("=" * 50)
    print("Example 4: Scheduling posts")
    print("=" * 50)
    
    workflow = InstagramPostWorkflow("config.yaml")
    scheduler = ContentScheduler(workflow)
    
    # Schedule a post for 1 hour from now
    schedule_time = datetime.now() + timedelta(hours=1)
    
    schedule_id = scheduler.schedule_post(
        prompt="A beautiful sunset over the ocean",
        schedule_time=schedule_time,
        style="motivational"
    )
    
    print(f"Scheduled post with ID: {schedule_id}")
    print(f"Scheduled for: {schedule_time}")
    print()


def example_template():
    """Generate from templates with variations"""
    print("=" * 50)
    print("Example 5: Template-based generation")
    print("=" * 50)
    
    workflow = InstagramPostWorkflow("config.yaml")
    
    # Template prompts
    templates = [
        "A minimalist modern architecture",
        "A colorful underwater scene",
    ]
    
    results = workflow.generate_from_template(
        templates,
        variation_count=2
    )
    
    print(f"Generated {len(results)} posts with variations")


def main():
    """Run all examples"""
    print("\n" + "=" * 50)
    print("INSTAGRAM POST GENERATOR EXAMPLES")
    print("=" * 50 + "\n")
    
    # Note: These examples will make API calls and may take time
    # Uncomment to run:
    
    # example_single_post()
    # example_workflow()
    # example_batch()
    # example_scheduling()
    # example_template()
    
    print("Examples defined. Uncomment in main() to run.")


if __name__ == "__main__":
    main()

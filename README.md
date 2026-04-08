# Instagram Post Generator

Automated social media post generation and publishing workflow using Pollinations.ai for image generation and AI for caption creation.

## Features

- **Image Generation**: Generate images using Pollinations.ai API (flux, zimage, gptimage, and more)
- **Caption Generation**: AI-powered caption creation with customizable styles
- **Multiple Publishing Options**: 
  - Instagram Graph API integration for business accounts
  - Local storage for testing/manual posting
- **Batch Generation**: Generate multiple posts at once
- **Post Scheduling**: Schedule posts for future publication
- **Template Support**: Create variations from template prompts

## Installation

```bash
# Install dependencies
pip install pyyaml requests

# Or install the package
pip install -e .
```

## Configuration

Copy `config.yaml` and fill in your credentials:

```yaml
# Pollinations API - Get from https://enter.pollinations.ai
pollinations:
  api_key: "YOUR_API_KEY"
  base_url: "https://gen.pollinations.ai"
  default_model: "flux"
  text_model: "openai"

# Instagram - For business accounts
instagram:
  access_token: "YOUR_INSTAGRAM_ACCESS_TOKEN"
  instagram_business_id: "YOUR_INSTAGRAM_BUSINESS_ID"

# Post settings
posts:
  default_aspect_ratio: "1:1"
  default_size: "1080x1080"
  output_directory: "./generated_posts"

# Default hashtags
templates:
  hashtags:
    - "#AIArt"
    - "#DigitalArt"
    - "#GeneratedArt"
```

## Quick Start

```python
from instagram_post_generator import quick_post, InstagramPostWorkflow

# Option 1: Quick single post
result = quick_post(
    prompt="A futuristic city with neon lights at night",
    publish=False  # Saves locally
)

# Option 2: Full workflow control
workflow = InstagramPostWorkflow("config.yaml")

result = workflow.generate_single_post(
    prompt="A serene mountain landscape at sunrise",
    style="creative",  # creative, professional, casual, motivational
    aspect_ratio="1:1",  # 1:1, 4:5, 1.91:1, 9:16
    publish=False
)
```

## Usage Examples

### Generate a Single Post

```python
from instagram_post_generator import InstagramPostWorkflow

workflow = InstagramPostWorkflow("config.yaml")

result = workflow.generate_single_post(
    prompt="A colorful abstract geometric pattern with neon colors",
    style="creative",
    aspect_ratio="1:1"
)

print(f"Success: {result['success']}")
print(f"Caption: {result['caption']}")
print(f"Saved to: {result['local_path']}")
```

### Batch Generation

```python
from instagram_post_generator import InstagramPostWorkflow, PostContentIdea

workflow = InstagramPostWorkflow("config.yaml")

ideas = [
    PostContentIdea(prompt="A minimalist modern building", style="professional"),
    PostContentIdea(prompt="A cyberpunk city street", style="creative"),
    PostContentIdea(prompt="A peaceful forest stream", style="casual"),
]

results = workflow.generate_batch(ideas, output_json="posts.json")
```

### Scheduling Posts

```python
from instagram_post_generator import InstagramPostWorkflow, ContentScheduler
from datetime import datetime, timedelta

workflow = InstagramPostWorkflow("config.yaml")
scheduler = ContentScheduler(workflow)

# Schedule for 1 hour from now
schedule_id = scheduler.schedule_post(
    prompt="A beautiful sunset over the ocean",
    schedule_time=datetime.now() + timedelta(hours=1),
    style="motivational"
)

# Process scheduled posts
results = scheduler.process_scheduled_posts()
```

### Template-Based Generation

```python
from instagram_post_generator import InstagramPostWorkflow

workflow = InstagramPostWorkflow("config.yaml")

# Generate variations of template prompts
templates = [
    "A minimalist interior design",
    "A colorful underwater scene",
]

results = workflow.generate_from_template(
    templates,
    variation_count=3  # 3 variations per template
)
```

## Available Models

### Image Generation Models

- `flux` - Default high-quality model
- `zimage` - Fast generation
- `gptimage` - GPT-based image generation
- `seedream5` - High quality
- `nanobanana`, `nanobanana-2` - Creative models

### Text Models

- `openai` - Default text model
- Various other models available via Pollinations API

## Aspect Ratios

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| 1:1 | 1080x1080 | Square posts |
| 4:5 | 1080x1350 | Portrait posts |
| 1.91:1 | 1080x566 | Landscape posts |
| 9:16 | 1080x1920 | Stories/Reels |

## Caption Styles

- `creative` - Artistic and expressive
- `professional` - Polished and informative  
- `casual` - Friendly and approachable
- `motivational` - Inspiring and uplifting

## Instagram Publishing

To publish directly to Instagram:

1. Create a Facebook Developer account
2. Create an Instagram Business account
3. Set up Facebook Graph API access
4. Add your `access_token` and `instagram_business_id` to config

Note: Images must be hosted on a publicly accessible URL for Instagram publishing. The workflow saves locally first - you'd need to upload to a cloud service in production.

## API Keys

Get your Pollinations API key from: https://enter.pollinations.ai

## License

MIT License

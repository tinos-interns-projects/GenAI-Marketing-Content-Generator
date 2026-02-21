import os
import re
import logging
import time
import random
from datetime import datetime
from typing import Optional, Dict, Any
from groq import Groq
from groq import RateLimitError
from langdetect import detect
from dotenv import load_dotenv
from .rag_engine import get_template
from .content_structure import (
    determine_content_structure,
    validate_tone_content_compatibility
)

__all__ = ['generate_content', 'get_content_structure_info', 'auto_determine_parameters']

# Set up logger
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))



def clean_generated_content(content):
    """Clean up generated content by removing unwanted formatting"""
    if not content:
        return content

    # Remove JSON-like structures (if any)
    content = re.sub(r'\{[^}]*\}', '', content)
    content = re.sub(r'\[[^\]]*\]', '', content)

    # Remove markdown symbols
    content = re.sub(r'\*\*\*+', '', content)  # Remove *** symbols
    content = re.sub(r'\*\*+', '', content)   # Remove ** symbols
    content = re.sub(r'\*+', '', content)     # Remove * symbols

    # Remove extra whitespace and newlines
    content = re.sub(r'\n\s*\n', '\n\n', content)  # Multiple newlines to double
    content = re.sub(r'\n{3,}', '\n\n', content)   # More than 2 newlines to double

    # Remove leading/trailing whitespace
    content = content.strip()

    return content

def generate_content(content_type: str, tone: str, brand_keywords: str, brand_donts: str, user_input: str = "", regenerate_count: int = 0) -> Optional[str]:
    """Generate marketing content using the selected template and guidelines

    Args:
        content_type: Type of content to generate (e.g., 'Email', 'Social Media Post')
        tone: Brand tone to use
        brand_keywords: Keywords to incorporate
        brand_donts: Things to avoid
        user_input: User-provided content details (optional)

    Returns:
        Generated content string or None if failed
    """
    # Input validation
    if not content_type or not isinstance(content_type, str):
        logger.error("Invalid content_type provided")
        raise ValueError("Content type is required and must be a string")

    if not isinstance(user_input, str):
        logger.error("Invalid user_input provided")
        raise ValueError("User input must be a string")

    # Sanitize inputs to prevent prompt injection
    content_type = content_type.strip()[:100]  # Limit length
    tone = tone.strip()[:100] if tone else ""
    brand_keywords = brand_keywords.strip()[:1000] if brand_keywords else ""
    brand_donts = brand_donts.strip()[:1000] if brand_donts else ""
    user_input = user_input.strip()[:5000]  # Limit user input length

    #Supported languages for content generation
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'hi': 'Hindi',
        'ta': 'Tamil',
        'ml': 'Malayalam',
        'te': 'Telugu',
        'kn': 'Kannada',
        'ar': 'Arabic',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        # Add more as needed
    }

    # Detect language of user input
    try:
        detected_language = detect(user_input)
        if detected_language not in SUPPORTED_LANGUAGES:
            detected_language = "en"
    except Exception as e:
        detected_language = "en"

    logger.info(f"Generating content for type: {content_type}, tone: {tone}, language: {detected_language}")

    # Get template guidelines (AI handles templates dynamically, so this is optional)
    try:
        template = get_template(content_type)
        template_guide = template.get('template', '') if template else ''
    except Exception as e:
        logger.warning(f"Template lookup failed for {content_type}: {str(e)} - AI will handle dynamically")
        template_guide = ''  # AI will determine structure dynamically

    # Determine if user has specific requirements or not
    has_user_requirements = bool(user_input.strip())

    # Add timestamp and regenerate count for regeneration uniqueness
    timestamp_seed = datetime.now().strftime("%Y%m%d%H%M%S%f")
    random_seed = random.randint(1, 1000000)

    # AI will determine all guidelines and structure dynamically
    if has_user_requirements:
        # User has provided specific input - follow their requirements
        prompt = f"""You are an expert marketing content creator specializing in {content_type}.

Content Type: {content_type}
Tone: {tone}
Brand Keywords: {brand_keywords}
Brand Don'ts: {brand_donts}
User Input / Product Details: {user_input}
Detected Language: {detected_language}
Generation Timestamp: {timestamp_seed}
Random Seed: {random_seed}
Regeneration Attempt: {regenerate_count}

Create high-quality, well-structured marketing {content_type} content that:
1. Follows the user's specific requirements and product details provided
2. Determines the appropriate structure and guidelines for this content type
3. Determines the appropriate structure and guidelines for the brand tone based on the user brand tone selection, content type, and input
4. Incorporates all brand keywords naturally
5. Adheres to the brand don'ts
6. Maintains the determined brand tone structure and guidelines throughout
7. Is optimized for engagement and conversion
8. Automatically detects and applies appropriate uppercase and lowercase formatting based on the context of the user input and the type of content being generated
9. Generates fresh, unique content each time (timestamp: {timestamp_seed}, regeneration: {regenerate_count})

Generate only the content, without explanations or preambles.

Output:
"""
    else:
        # User has no specific requirements - use secondary option: generate based on content type, tone, and keywords
        prompt = f"""You are an expert marketing content creator specializing in {content_type}.

Content Type: {content_type}
Tone: {tone}
Brand Keywords: {brand_keywords}
Brand Don'ts: {brand_donts}
Detected Language: {detected_language}
Generation Timestamp: {timestamp_seed}
Regeneration Attempt: {regenerate_count}

Since no specific user requirements were provided, determine best practices for "follow user requirements" by:
1. Using the selected content type, brand tone, and brand keywords as the primary guidance
2. Creating generic but high-quality marketing content that exemplifies the brand's values through the keywords
3. Determining the optimal structure and guidelines for this content type and tone combination
4. Incorporating all brand keywords naturally throughout the content
5. Adhering to the brand don'ts
6. Maintaining the brand tone structure and guidelines throughout
7. Optimizing for engagement and conversion within the content type's best practices
8. Automatically detecting and applying appropriate uppercase and lowercase formatting based on the context of the content type and brand tone
9. Generates fresh, unique content each time (timestamp: {timestamp_seed}, regeneration: {regenerate_count})

Generate compelling marketing content that showcases the brand's personality through the selected tone and keywords, without explanations or preambles.

Output:
"""

    # Retry logic for API calls with exponential backoff
    max_retries = 3
    base_delay = 1  # seconds

    for attempt in range(max_retries):
        try:
            logger.info(f"Making API call to Groq (attempt {attempt + 1}/{max_retries})")
            response = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                # Using llama-3.1-8b-instant - latest supported model on Groq
                model="llama-3.1-8b-instant",
                max_tokens=100000,  # Limit response length
                temperature=0.7,  # Add some creativity but keep consistent
            )

            # The response structure is different for Groq, so we access the text this way
            content = response.choices[0].message.content

            if not content:
                logger.error("Empty response from Groq API")
                raise ValueError("No content generated")

            cleaned_content = clean_generated_content(content)

            if len(cleaned_content) < 10:
                logger.warning("Generated content is too short")
                raise ValueError("Generated content is too short")

            logger.info("Content generation successful")
            return cleaned_content

        except RateLimitError as e:
            if attempt < max_retries - 1:
                delay = base_delay * (2 ** attempt)  # Exponential backoff
                logger.warning(f"Rate limit exceeded. Retrying in {delay} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(delay)
            else:
                logger.error(f"Rate limit exceeded after {max_retries} attempts: {str(e)}")
                raise ValueError(f"Rate limit exceeded: {str(e)}")

        except Exception as e:
            logger.error(f"Content generation failed: {str(e)}")
            raise ValueError(f"Failed to generate content: {str(e)}")


def get_content_structure_info(content_type: str, tone: str, brand_keywords: str = "", user_input: str = "") -> Dict[str, Any]:
    """
    Get the AI-determined structure context for content generation.
    AI will dynamically determine guidelines and templates at time of content generation.

    Args:
        content_type: Type of content (from CONTENT_TYPES)
        tone: Brand tone
        brand_keywords: Brand keywords and values
        user_input: User's input/product details (optional)

    Returns:
        Dictionary with AI-determined structure context and guidelines
    """
    try:
        structure = determine_content_structure(content_type, tone, brand_keywords, user_input)
        compatibility = validate_tone_content_compatibility(content_type, tone)

        return {
            "structure": structure,
            "compatibility": compatibility,
            "success": True
        }
    except Exception as e:
        logger.error(f"Failed to get structure info: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


def auto_determine_parameters(user_input: str, selected_content_type: str = "", selected_tone: str = "", selected_keywords: str = "") -> Dict[str, Any]:
    """
    AI-powered semi-autonomous parameter determination for content generation.
    Uses user input to automatically suggest content type, tone, and brand keywords,
    while incorporating user's selections where provided.

    Args:
        user_input: User's content requirements and product details
        selected_content_type: User's selected content type (optional)
        selected_tone: User's selected brand tone (optional)
        selected_keywords: User's selected brand keywords (optional)

    Returns:
        Dictionary with AI-determined parameters and suggestions
    """
    if not user_input.strip():
        return {
            "success": False,
            "error": "User input is required for parameter determination"
        }

    # Sanitize user input
    user_input = user_input.strip()[:5000]

    # Detect language
    try:
        detected_language = detect(user_input)
        SUPPORTED_LANGUAGES = {
            'en': 'English',
            'hi': 'Hindi',
            'ta': 'Tamil',
            'ml': 'Malayalam',
            'te': 'Telugu',
            'kn': 'Kannada',
            'ar': 'Arabic',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
        }
        if detected_language not in SUPPORTED_LANGUAGES:
            detected_language = "en"
    except Exception as e:
        logger.warning(f"Language detection failed: {str(e)}, defaulting to English")
        detected_language = "en"

    # Build prompt for AI parameter determination
    prompt = f"""You are an expert marketing strategist. Analyze the following user input and determine optimal marketing content parameters.

User Input: {user_input}
Detected Language: {detected_language}

User Selections (use these if provided, otherwise determine best options):
- Content Type: {selected_content_type or "Not specified"}
- Brand Tone: {selected_tone or "Not specified"}
- Brand Keywords: {selected_keywords or "Not specified"}

Based on the user input, determine:

1. **Content Type**: Suggest the most appropriate content type (e.g., Email, Social Media Post, Product Description, etc.) if not specified by user
2. **Brand Tone**: Suggest the optimal brand tone (e.g., Professional, Friendly, Bold, etc.) if not specified by user
3. **Brand Keywords**: Extract or suggest 3-5 key brand keywords that capture the essence of the content
4. **Brand Don'ts**: Suggest things to avoid in the content based on the context
5. **Content Structure**: Outline the recommended structure for this content type

Provide your analysis in the following JSON format:
{{
    "content_type": "suggested or user-selected content type",
    "brand_tone": "suggested or user-selected brand tone",
    "brand_keywords": "comma-separated keywords",
    "brand_donts": "comma-separated things to avoid",
    "content_structure": "brief description of recommended structure",
    "rationale": "brief explanation of your recommendations"
}}

Output only the JSON, no additional text.
"""

    # Retry logic for API calls with exponential backoff
    max_retries = 3
    base_delay = 1  # seconds

    for attempt in range(max_retries):
        try:
            logger.info(f"Making AI call for parameter determination (attempt {attempt + 1}/{max_retries})")
            response = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.1-8b-instant",
                max_tokens=1000,
                temperature=0.3,  # Lower temperature for more consistent analysis
            )

            ai_response = response.choices[0].message.content
            if ai_response:
                ai_response = ai_response.strip()
            else:
                return {
                    "success": False,
                    "error": "Empty response from AI"
                }

            # Parse JSON response
            import json
            try:
                parameters = json.loads(ai_response)
                parameters["success"] = True
                logger.info("Parameter determination successful")
                return parameters
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse AI response as JSON: {str(e)}")
                return {
                    "success": False,
                    "error": f"Failed to parse AI response: {str(e)}"
                }

        except RateLimitError as e:
            if attempt < max_retries - 1:
                delay = base_delay * (2 ** attempt)  # Exponential backoff
                logger.warning(f"Rate limit exceeded. Retrying in {delay} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(delay)
            else:
                logger.error(f"Rate limit exceeded after {max_retries} attempts: {str(e)}")
                return {
                    "success": False,
                    "error": f"Rate limit exceeded: {str(e)}"
                }

        except Exception as e:
            logger.error(f"Parameter determination failed: {str(e)}")
            return {
                "success": False,
                "error": f"AI parameter determination failed: {str(e)}"
            }

    # Fallback return (should not be reached)
    return {
        "success": False,
        "error": "Unexpected error in parameter determination"
    }

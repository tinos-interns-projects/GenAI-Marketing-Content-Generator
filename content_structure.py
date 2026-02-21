"""
Content Structure Analyzer
AI-driven structure and guidelines determination based on content type, tone, brand keywords, and user input
"""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

# Content Type Guidelines Reference - AI will dynamically determine specific guidelines
# based on selected CONTENT_TYPES, brand tone, brand keywords, and user input at time of content generation
CONTENT_TYPE_GUIDELINES = {
    "Product Description": {},
    "Social Media Caption": {},
    "Instagram Post": {},
    "Ad Copy": {},
    "Email Marketing": {},
    "Hashtags": {},
    "Blog Post": {},
    "Video Script": {},
    "Press Release": {},
    "Landing Page Copy": {},
    "Twitter/X Post": {},
    "LinkedIn Post": {},
    "Product Review": {},
    "Facebook Post": {}
}


def determine_content_structure(content_type: str, tone: str, brand_keywords: str = "", user_input: str = "") -> Dict[str, Any]:
    """
    AI-driven content structure determination based on:
    - Selected content type (from CONTENT_TYPES)
    - Brand tone
    - Brand keywords
    - User input
    
    The AI will dynamically handle specific guidelines and templates at time of content generation.
    
    Args:
        content_type: Type of content to generate (from CONTENT_TYPES)
        tone: Brand tone to apply
        brand_keywords: Brand-specific keywords and values
        user_input: User's input/product details/requirements
        
    Returns:
        Dictionary containing AI-determined structure and guidelines context
    """
    
    logger.info(f"Determining AI-driven structure for: {content_type}, tone: {tone}")
    logger.info(f"Brand Keywords: {brand_keywords}")
    logger.info(f"User Input: {user_input[:100]}...")
    
    # Prepare context for AI to determine guidelines dynamically
    determined_structure = {
        "content_type": content_type,
        "tone": tone,
        "brand_keywords": brand_keywords,
        "user_input_summary": user_input[:200] if user_input else "",
        
        # AI will determine the UI structure at generation time based on content type and inputs
        "structure": "AI will determine the optimal UI structure at generation time based on content type and inputs",
        "word_count_range": (100, 5000),  # Default; AI will optimize based on content type
        "key_elements": ["brand_keywords", "tone_consistency", "user_requirements", "engagement"],
        "best_practices": [
            "Align with selected brand tone",
            "Incorporate brand keywords naturally",
            "Follow user requirements",
            "Optimize for engagement and conversion"
        ],
        "tone_adaptation": f"AI will adapt {tone} tone to {content_type} format dynamically",
        "optimization_tips": [
            "AI will determine optimal structure for this content type",
            "AI will apply best practices specific to your content type",
            "AI will ensure brand tone consistency throughout"
        ],
        "ai_determines": {
            "structure": "AI will determine the optimal structure based on content type and inputs",
            "guidelines": "AI will generate specific guidelines tailored to your brand tone and content type",
            "templates": "AI will create appropriate templates dynamically at content generation time",
            "best_practices": "AI will apply best practices specific to your content type and brand"
        },
        "context_for_ai": f"""
CONTENT GENERATION CONTEXT:
- Content Type: {content_type}
- Brand Tone: {tone}
- Brand Keywords: {brand_keywords if brand_keywords else "Not provided"}
- User Input: {user_input if user_input else "Not provided"}

AI ROLE: Determine the most appropriate structure, guidelines, and format for this content type,
considering the brand tone, keywords, and user requirements. Generate content that aligns with
all provided parameters."""
    }
    
    logger.info(f"AI-driven structure determination prepared for {content_type}")
    return determined_structure


def validate_tone_content_compatibility(content_type: str, tone: str) -> Dict[str, Any]:
    """
    Validate content type and tone combination.
    AI will handle tone adaptation dynamically during content generation.
    
    Args:
        content_type: Type of content
        tone: Selected tone
        
    Returns:
        Dictionary with compatibility info
    """
    
    result = {
        "content_type": content_type,
        "tone": tone,
        "is_compatible": True,  # All combinations are valid with AI handling
        "recommendation": f"'{tone}' tone will be dynamically adapted for {content_type} content generation",
        "note": "AI will dynamically adapt tone to content type during generation",
        "can_proceed": True
    }
    
    logger.info(f"Content type '{content_type}' with tone '{tone}' ready for AI processing")
    return result


def get_structure_as_prompt_context(content_type: str, tone: str, brand_keywords: str, user_input: str) -> str:
    """
    Generate prompt context for AI to determine structure and guidelines.
    
    Args:
        content_type: Type of content to generate
        tone: Brand tone
        brand_keywords: Brand-specific keywords
        user_input: User's requirements and input
        
    Returns:
        Formatted string with context for AI to determine structure
    """
    
    context = f"""
=== CONTENT GENERATION CONTEXT FOR AI ===

CONTENT TYPE: {content_type}
BRAND TONE: {tone}
BRAND KEYWORDS: {brand_keywords if brand_keywords else "Not specified - AI will determine emphasis"}
USER INPUT: {user_input if user_input else "Not specified"}

=== YOUR TASK ===
Using the above context:
1. Determine the optimal structure for this {content_type}
2. Generate specific guidelines based on the {tone} tone
3. Apply brand keywords naturally throughout the content
4. Follow best practices for {content_type}
5. Ensure the content aligns with user requirements

Let the content flow naturally while respecting brand voice and guidelines."""
    
    return context


"""
Brand Tone System
Defines different brand tones with detailed guidelines and attributes
"""

BRAND_TONES = {
    "Friendly": {
        "description": "Warm, approachable, conversational",
        "keywords": ["warm", "approachable", "conversational", "personal"],
        "examples": "Hey! We're here to help you succeed.",
        "do": "Use contractions, emojis, casual language",
        "dont": "Don't be too formal or distant",
        "characteristics": ["Welcoming", "Personable", "Helpful", "Encouraging"]
    },
    "Professional": {
        "description": "Formal, authoritative, trustworthy",
        "keywords": ["formal", "authoritative", "credible", "reliable"],
        "examples": "We provide comprehensive solutions for your business needs.",
        "do": "Use complete sentences, industry terms, structured language",
        "dont": "Don't use slang or overly casual expressions",
        "characteristics": ["Authoritative", "Credible", "Sophisticated", "Reliable"]
    },
    "Bold": {
        "description": "Confident, energetic, persuasive",
        "keywords": ["confident", "energetic", "persuasive", "impactful"],
        "examples": "Transform your business TODAY. No more waiting.",
        "do": "Use power words, exclamation marks, strong calls-to-action",
        "dont": "Don't be timid or uncertain",
        "characteristics": ["Confident", "Energetic", "Action-oriented", "Impactful"]
    },
    "Luxury": {
        "description": "Elegant, premium, exclusive",
        "keywords": ["elegant", "premium", "exclusive", "sophisticated"],
        "examples": "Experience the pinnacle of luxury and refinement.",
        "do": "Use sophisticated vocabulary, focus on quality, emphasize exclusivity",
        "dont": "Don't use cheap or common expressions",
        "characteristics": ["Elegant", "Exclusive", "Premium", "Refined"]
    },
    "Casual": {
        "description": "Relaxed, humorous, laid-back",
        "keywords": ["relaxed", "humorous", "fun", "laid-back"],
        "examples": "Chill out and let us handle the hard stuff.",
        "do": "Use humor, informal language, pop culture references",
        "dont": "Don't be too serious or corporate",
        "characteristics": ["Relaxed", "Humorous", "Fun", "Approachable"]
    },
    "Inspirational": {
        "description": "Motivating, uplifting, visionary",
        "keywords": ["motivating", "uplifting", "visionary", "empowering"],
        "examples": "Unleash your potential and reach new heights.",
        "do": "Use motivational language, focus on possibilities, empower action",
        "dont": "Don't be negative or limiting",
        "characteristics": ["Motivating", "Uplifting", "Empowering", "Visionary"]
    },
    "Educational": {
        "description": "Informative, clear, explanatory",
        "keywords": ["informative", "educational", "clear", "explanatory"],
        "examples": "Learn how to maximize your results with our proven methods.",
        "do": "Use clear explanations, structure information logically, include examples",
        "dont": "Don't assume knowledge or oversimplify",
        "characteristics": ["Clear", "Informative", "Educational", "Helpful"]
    },
    "Humorous": {
        "description": "Witty, entertaining, clever",
        "keywords": ["witty", "entertaining", "clever", "funny"],
        "examples": "We're not just good; we're ridiculously good.",
        "do": "Use puns, wordplay, jokes, and clever references",
        "dont": "Don't force humor or make offensive jokes",
        "characteristics": ["Witty", "Entertaining", "Clever", "Fun"]
    },
    "Minimalist": {
        "description": "Simple, direct, clean, no-frills",
        "keywords": ["simple", "direct", "clean", "minimalist"],
        "examples": "Quality. Simplicity. Excellence.",
        "do": "Use short sentences, essential information only, white space",
        "dont": "Don't over-explain or add unnecessary details",
        "characteristics": ["Simple", "Direct", "Clean", "Efficient"]
    },
    "Storytelling": {
        "description": "Narrative-driven, emotional, immersive",
        "keywords": ["narrative", "emotional", "immersive", "engaging"],
        "examples": "Meet Sarah. She transformed her life with our solution.",
        "do": "Use customer stories, emotional connections, vivid descriptions",
        "dont": "Don't focus only on features without context",
        "characteristics": ["Narrative", "Emotional", "Engaging", "Immersive"]
    },
    "Tech-Savvy": {
        "description": "Innovative, cutting-edge, forward-thinking",
        "keywords": ["innovative", "cutting-edge", "tech", "forward-thinking"],
        "examples": "Leveraging AI and ML for next-gen solutions.",
        "do": "Use tech terminology, highlight innovations, emphasize progress",
        "dont": "Don't oversimplify technical concepts or sound outdated",
        "characteristics": ["Innovative", "Advanced", "Modern", "Forward-thinking"]
    },
    "Eco-Conscious": {
        "description": "Sustainable, responsible, earth-friendly",
        "keywords": ["sustainable", "eco-friendly", "responsible", "green"],
        "examples": "Making a positive impact, one step at a time.",
        "do": "Highlight sustainability, use nature-inspired language, emphasize responsibility",
        "dont": "Don't make false green claims or ignore environmental impact",
        "characteristics": ["Sustainable", "Responsible", "Conscious", "Green"]
    },
    "Conversational": {
        "description": "Like talking to a friend, natural, dialogue-based",
        "keywords": ["conversational", "natural", "friendly", "dialogue"],
        "examples": "So, you're looking for something better? We've got you covered.",
        "do": "Use second person, ask questions, maintain dialogue tone",
        "dont": "Don't sound robotic or impersonal",
        "characteristics": ["Natural", "Friendly", "Dialogue-oriented", "Warm"]
    },
    "Data-Driven": {
        "description": "Evidence-based, analytical, fact-focused",
        "keywords": ["analytical", "evidence-based", "factual", "data"],
        "examples": "Our clients see 300% ROI increase in 6 months.",
        "do": "Use statistics, research, proven results, concrete numbers",
        "dont": "Don't make claims without data or evidence",
        "characteristics": ["Analytical", "Factual", "Evidence-based", "Trustworthy"]
    },
    "Adventurous": {
        "description": "Daring, exploratory, boundary-pushing",
        "keywords": ["adventurous", "daring", "exploratory", "bold"],
        "examples": "Ready to explore uncharted territories?",
        "do": "Use adventure metaphors, encourage exploration, take risks",
        "dont": "Don't play it safe or sound cautious",
        "characteristics": ["Adventurous", "Daring", "Exploratory", "Bold"]
    },
    "Community-Focused": {
        "description": "Inclusive, collaborative, people-centered",
        "keywords": ["inclusive", "collaborative", "community", "people"],
        "examples": "Join thousands who are building something amazing together.",
        "do": "Emphasize community, highlight collaboration, use 'we' and 'our'",
        "dont": "Don't isolate or alienate parts of your audience",
        "characteristics": ["Inclusive", "Collaborative", "Community-oriented", "Supportive"]
    },
    "Luxury Premium": {
        "description": "High-end, opulent, status-driven",
        "keywords": ["luxury", "opulent", "exclusive", "status"],
        "examples": "For those who accept nothing but the finest.",
        "do": "Use prestige language, emphasize rarity, focus on quality",
        "dont": "Don't appear generic or mass-market",
        "characteristics": ["Opulent", "Exclusive", "Prestigious", "Elite"]
    },
    "Empathetic": {
        "description": "Compassionate, understanding, emotionally intelligent",
        "keywords": ["empathetic", "compassionate", "understanding", "caring"],
        "examples": "We understand your struggles and we're here to help.",
        "do": "Show genuine care, acknowledge challenges, validate feelings",
        "dont": "Don't dismiss concerns or sound indifferent",
        "characteristics": ["Compassionate", "Caring", "Understanding", "Thoughtful"]
    },
    "Rebellious": {
        "description": "Counter-culture, anti-establishment, rule-breaking",
        "keywords": ["rebellious", "anti-establishment", "disruptive", "nonconformist"],
        "examples": "Break free from the chains of conventional thinking.",
        "do": "Challenge norms, encourage independence, celebrate uniqueness",
        "dont": "Don't be offensive or purely provocative without substance",
        "characteristics": ["Rebellious", "Disruptive", "Bold", "Independent"]
    },
    "Mystical": {
        "description": "Mysterious, enchanting, spiritual, otherworldly",
        "keywords": ["mysterious", "enchanting", "spiritual", "mystical"],
        "examples": "Discover the hidden wisdom within yourself.",
        "do": "Use evocative language, create intrigue, embrace the unknown",
        "dont": "Don't be vague to the point of being unclear",
        "characteristics": ["Mysterious", "Enchanting", "Spiritual", "Introspective"]
    },
    "Urgent": {
        "description": "Time-sensitive, pressing, action-demanding",
        "keywords": ["urgent", "time-limited", "pressing", "action-oriented"],
        "examples": "Limited time offer: Don't miss out NOW!",
        "do": "Use action verbs, create FOMO, emphasize scarcity and time limits",
        "dont": "Don't overuse urgency or create false crises",
        "characteristics": ["Urgent", "Action-oriented", "Time-conscious", "Dynamic"]
    },
    "Analytical": {
        "description": "Logical, detailed, comprehensive, thorough",
        "keywords": ["analytical", "logical", "detailed", "comprehensive"],
        "examples": "Our methodology has been tested across 50 case studies.",
        "do": "Provide detailed explanations, use logic, support with evidence",
        "dont": "Don't oversimplify complex topics",
        "characteristics": ["Logical", "Detailed", "Thorough", "Evidence-based"]
    },
    "Playful": {
        "description": "Fun, lighthearted, game-like, joyful",
        "keywords": ["playful", "fun", "joyful", "lighthearted"],
        "examples": "Let's have some fun while we solve your problems!",
        "do": "Use wordplay, emojis, interactive elements, celebrate wins",
        "dont": "Don't trivialize serious topics",
        "characteristics": ["Playful", "Joyful", "Light-hearted", "Fun-loving"]
    },
    "Authoritative": {
        "description": "Expert, knowledgeable, commanding, definitive",
        "keywords": ["authoritative", "expert", "knowledgeable", "commanding"],
        "examples": "As industry leaders, we define the standards.",
        "do": "Demonstrate expertise, speak with confidence, cite credentials",
        "dont": "Don't come across as arrogant or dismissive",
        "characteristics": ["Expert", "Commanding", "Confident", "Knowledgeable"]
    },
    "Nurturing": {
        "description": "Supportive, protective, caring, developmental",
        "keywords": ["nurturing", "supportive", "protective", "caring"],
        "examples": "We'll guide you every step of the way.",
        "do": "Use supportive language, offer guidance, show care and patience",
        "dont": "Don't be patronizing or condescending",
        "characteristics": ["Supportive", "Protective", "Caring", "Developmental"]
    },
    "Satirical": {
        "description": "Ironic, sarcastic, witty critique, tongue-in-cheek",
        "keywords": ["satirical", "ironic", "sarcastic", "witty"],
        "examples": "Tired of solutions that don't solve anything? So are we.",
        "do": "Use irony and sarcasm cleverly, make social commentary",
        "dont": "Don't be mean-spirited or too obscure for your audience",
        "characteristics": ["Ironic", "Witty", "Clever", "Observational"]
    }
}

def get_tone_guide(tone_name):
    """Get detailed guide for a specific tone"""
    return BRAND_TONES.get(tone_name, {})

def get_all_tones():
    """Get list of all available tones"""
    return list(BRAND_TONES.keys())

def get_tone_description(tone_name):
    """Get description of a tone"""
    tone = BRAND_TONES.get(tone_name, {})
    return tone.get("description", "")

def get_tone_guidelines(tone_name):
    """Get do's and don'ts for a tone"""
    tone = BRAND_TONES.get(tone_name, {})
    return {
        "do": tone.get("do", ""),
        "dont": tone.get("dont", "")
    }
def get_tone_characteristics(tone_name):
    """Get characteristics of a tone"""
    tone = BRAND_TONES.get(tone_name, {})
    return tone.get("characteristics", [])

def get_tone_keywords(tone_name):
    """Get keywords associated with a tone"""
    tone = BRAND_TONES.get(tone_name, {})
    return tone.get("keywords", [])

def get_tone_example(tone_name):
    """Get an example of a tone in use"""
    tone = BRAND_TONES.get(tone_name, {})
    return tone.get("examples", "")
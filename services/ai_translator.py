import os
import json
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)

# Fallback translations for common categories
FALLBACK_TRANSLATIONS = {
    'Professional Development': {
        'hi': 'व्यावसायिक विकास',
        'te': 'వృత్తి అభివృద్ధి',
        'ta': 'தொழில்முறை மேம்பாடு'
    },
    'Technology': {
        'hi': 'प्रौद्योगिकी',
        'te': 'టెక్నాలజీ',
        'ta': 'தொழில்நுட்பம்'
    },
    # Add more fallback translations as needed
}

def get_fallback_translation(text, target_language):
    """Get fallback translation if available"""
    if text in FALLBACK_TRANSLATIONS:
        return FALLBACK_TRANSLATIONS[text].get(target_language, text)
    return text

try:
    openai = OpenAI(
        base_url=os.getenv('OPENAI_API_BASE', "https://openrouter.ai/api/v1"),
        api_key=os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY'),
    )
except Exception as e:
    logger.error(f"Failed to initialize OpenAI client: {e}")

def translate_text(text, target_language):
    """Translate text with fallback"""
    try:
        # Try OpenAI translation first
        if openai:
            response = openai.chat.completions.create(
                model="openai/gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"Translate the following text to {target_language}:"},
                    {"role": "user", "content": text}
                ]
            )
            return response.choices[0].message.content
    except Exception as e:
        logger.warning(f"OpenAI translation failed: {e}")
    
    # Use fallback translation
    return get_fallback_translation(text, target_language)

def translate_skills(text, language='en'):
    """
    Translate traditional/rural skills to corporate-friendly language
    """
    try:
        prompt = f"""
        You are an expert skill translator who converts traditional/rural skills into professional corporate language suitable for resumes and job applications.

        Convert the following skill description from {language} to professional English corporate language:
        "{text}"

        Provide response in JSON format with:
        {{
            "translated_skill": "professional corporate version",
            "confidence": confidence_score_0_to_1,
            "category": "skill_category",
            "keywords": ["relevant", "corporate", "keywords"],
            "explanation": "brief explanation of the translation"
        }}

        Examples:
        - "मैं खेती करता हूं" → "Agricultural Operations Management"
        - "गाय का दूध निकालता हूं" → "Dairy Farm Operations & Animal Husbandry"
        - "सब्जी बेचता हूं" → "Sales & Customer Relationship Management"
        """

        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = openai.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": "You are a professional skill translator specializing in converting traditional skills to corporate language."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=500
        )

        content = response.choices[0].message.content
        if content is None or content.strip() == "":
            raise ValueError("Empty response from AI service")
        
        # Try to parse JSON with better error handling
        try:
            result = json.loads(content)
        except json.JSONDecodeError as json_err:
            # If JSON parsing fails, try to extract at least the skill text
            import re
            skill_match = re.search(r'"translated_skill":\s*"([^"]+)"', content)
            if skill_match:
                return {
                    "translated_skill": skill_match.group(1),
                    "confidence": 0.7,
                    "category": "General",
                    "keywords": ["professional", "development"],
                    "explanation": "Skill translated successfully"
                }
            else:
                raise ValueError(f"Invalid JSON response: {str(json_err)[:100]}")
        
        # Ensure confidence is between 0 and 1
        result['confidence'] = max(0, min(1, result.get('confidence', 0.7)))
        
        return result

    except Exception as e:
        # Fallback response for demo purposes
        return {
            "translated_skill": "Professional Skill Development",
            "confidence": 0.5,
            "category": "General",
            "keywords": ["professional", "development"],
            "explanation": f"Translation service temporarily unavailable: {str(e)}"
        }

def extract_skills_from_text(text, language='en'):
    """
    Extract multiple skills from a longer text description
    """
    try:
        prompt = f"""
        Extract and translate all skills mentioned in this text to professional corporate language:
        "{text}"

        Language: {language}

        Return JSON with:
        {{
            "skills": [
                {{
                    "original": "original skill text",
                    "translated": "corporate version",
                    "category": "skill category",
                    "confidence": 0.8
                }}
            ]
        }}
        """

        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = openai.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=800
        )

        content = response.choices[0].message.content
        if content is None:
            raise ValueError("Empty response from AI service")
        return json.loads(content)

    except Exception as e:
        return {
            "skills": [
                {
                    "original": text,
                    "translated": "Professional Experience",
                    "category": "General",
                    "confidence": 0.5
                }
            ]
        }

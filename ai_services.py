import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure APIs
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

def translate_text(text, target_lang):
    """Translate text using Google Gemini with graceful fallback"""
    try:
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            return f"{text} (translated to {target_lang})"
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        prompt = f"Provide a literal word-for-word translation of the following text to {target_lang}: {text}"
        response = model.generate_content(prompt)
        return (response.text or '').strip() or f"{text} (translated to {target_lang})"
    except Exception:
        return f"{text} (translated to {target_lang})"

def generate_hashtags(text):
    """Generate hashtags using Google Gemini with fallback"""
    try:
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            return ["#social", "#feed", "#ai", "#tech"]
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        prompt = f"Generate 5-7 relevant hashtags for the following text. Return only hashtags separated by spaces, no other text or explanation: {text}"
        response = model.generate_content(prompt)
        if response and response.text:
            hashtags_text = response.text.strip()
            hashtags = [tag.strip() for tag in hashtags_text.split() if tag.strip()]
            hashtags = [tag if tag.startswith('#') else f'#{tag}' for tag in hashtags]
            return hashtags[:7]
        return ["#social", "#feed", "#ai", "#tech"]
    except Exception:
        return ["#social", "#feed", "#ai", "#tech"]

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure APIs
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

def translate_text(text, target_lang):
    """Translate text using Google Gemini"""
    try:
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            # Fallback when no API key is configured
            return f"{text} (translated to {target_lang})"
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        prompt = f"Provide a literal word-for-word translation of the following text to {target_lang}: {text}"
        response = model.generate_content(prompt)
        return (response.text or '').strip() or f"{text} (translated to {target_lang})"
    except Exception as e:
        return f"{text} (translated to {target_lang})"

def generate_hashtags(text):
    """Generate hashtags using Google Gemini"""
    try:
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            return ["#social", "#feed", "#ai", "#tech"]
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        prompt = f"Generate 5-7 relevant hashtags for the following text. Return only hashtags separated by spaces, no other text or explanation: {text}"
        response = model.generate_content(prompt)

        # Ensure we get the text content from the response
        if response and response.text:
            hashtags_text = response.text.strip()
            # Clean up the response and split into hashtags
            hashtags = [tag.strip() for tag in hashtags_text.split() if tag.strip()]
            # Filter to ensure they start with #
            hashtags = [tag if tag.startswith('#') else f'#{tag}' for tag in hashtags]
            return hashtags[:7]  # Limit to 7 hashtags
        else:
            return ["#social", "#feed", "#ai", "#tech"]  # Fallback

    except Exception as e:
        return ["#social", "#feed", "#ai", "#tech"]

    

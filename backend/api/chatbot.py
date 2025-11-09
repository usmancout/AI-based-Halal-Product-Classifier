"""
Chatbot service for Halal Product Identifier
Uses FAQ database with LLM fallback for generalization
"""
import os
import re
from .faq_data import FAQ_DATABASE, find_relevant_faq

def extract_feature_keywords(user_message):
    """
    Extract domain-specific keywords from user message to identify which feature they're asking about
    Returns a dict with detected features and their context
    """
    user_lower = user_message.lower()
    features = {
        'ecode': False,
        'barcode': False,
        'logo': False,
        'ingredient': False,
        'general': False
    }
    
    # E-code keywords
    ecode_patterns = ['e-code', 'e code', 'ecode', 'additive', 'e100', 'e200', 'e300', 'e400', 'e500', 'e600', 'e700', 'e800', 'e900']
    if any(pattern in user_lower for pattern in ecode_patterns):
        features['ecode'] = True
    
    # Barcode keywords
    barcode_patterns = ['barcode', 'bar code', 'upc', 'scan', 'scanner', 'camera']
    if any(pattern in user_lower for pattern in barcode_patterns):
        features['barcode'] = True
    
    # Logo keywords
    logo_patterns = ['logo', 'certification', 'certificate', 'halal logo', 'detect', 'detection', 'image', 'picture']
    if any(pattern in user_lower for pattern in logo_patterns):
        features['logo'] = True
    
    # Ingredient keywords
    ingredient_patterns = ['ingredient', 'ocr', 'text extraction', 'analyze', 'analysis', 'component']
    if any(pattern in user_lower for pattern in ingredient_patterns):
        features['ingredient'] = True
    
    # If no specific feature detected, mark as general
    if not any([features['ecode'], features['barcode'], features['logo'], features['ingredient']]):
        features['general'] = True
    
    return features

def get_feature_context(features):
    """
    Get detailed context about specific features based on detected keywords
    """
    context_parts = []
    
    if features['ecode']:
        context_parts.append("""
E-CODE VERIFICATION:
- E-codes are food additive codes (like E100, E621, E904) used in food products
- Many E-codes can be problematic for Halal diets because their source is unclear
- For example: E904 (Shellac) comes from insects, E441 (Gelatin) may be from pork, E120 (Cochineal) is from insects
- Our system has a comprehensive database that categorizes E-codes as Halal, Haram, or Check Required
- Users can enter any E-code and get instant verification with product name, category, and recommendations
- This helps identify non-Halal additives in food products before purchasing
""")
    
    if features['barcode']:
        context_parts.append("""
BARCODE SCANNING:
- Barcode scanning allows users to quickly verify products by scanning the barcode with their camera
- The system searches multiple databases (Open Food Facts, Barcode Lookup, UPC Database) to find product information
- It extracts product name, brand, ingredients, and certification status
- The system analyzes ingredients for Halal keywords and provides recommendations
- Works on any device with a camera (phone, tablet, laptop)
- Users can also manually enter barcodes if scanning doesn't work
""")
    
    if features['logo']:
        context_parts.append("""
LOGO DETECTION:
- Uses YOLO (You Only Look Once) object detection AI model to detect Halal certification logos
- Trained on over 1,300 images covering 51 different certification authorities worldwide
- Recognizes logos from JAKIM (Malaysia), MUI (Indonesia), MUIS (Singapore), and many others
- When a logo is detected, shows green bounding boxes with confidence scores
- If no logo is detected, doesn't necessarily mean non-Halal - logo might be on different side or not visible
- Users upload product images and get instant detection results
""")
    
    if features['ingredient']:
        context_parts.append("""
INGREDIENT ANALYSIS:
- Uses OCR (Optical Character Recognition) to extract text from product images
- Machine learning model (98.9% accuracy) analyzes extracted ingredients to predict Halal/Haram status
- Trained on over 500,000 ingredient samples using Logistic Regression with TF-IDF
- Users upload images of ingredient lists and get instant analysis with confidence scores
- Provides probabilities for Halal/Haram classification
- Best results with clear, well-lit images containing readable text
""")
    
    return "\n".join(context_parts)

def get_chatbot_response(user_message, use_llm=True):
    """
    Generate chatbot response using FAQ database and optionally LLM
    
    Args:
        user_message: User's question/query
        use_llm: Whether to use LLM for generalization (default True)
        
    Returns:
        str: Humanized response
    """
    user_message_lower = user_message.lower().strip()
    
    # Extract feature keywords to understand what the user is asking about
    features = extract_feature_keywords(user_message)
    
    # Check if it's a general question (not Halal-related)
    halal_keywords = ['halal', 'haram', 'logo', 'ingredient', 'e-code', 'barcode', 'certification', 
                      'product', 'verify', 'detect', 'scan', 'ecode', 'additive', 'help', 'how', 'what']
    is_halal_related = any(keyword in user_message_lower for keyword in halal_keywords)
    
    # For Halal-related questions, check FAQ with strict matching
    if is_halal_related:
        # First, check for exact question matches (most specific)
        for faq in FAQ_DATABASE:
            if faq["question"].lower().strip() == user_message_lower:
                return faq["answer"]
        
        # Then check for high-confidence keyword matches (more specific keywords)
        best_match = None
        best_score = 0
        
        for faq in FAQ_DATABASE:
            # Calculate match score based on specific keywords
            score = 0
            question_words = set(faq["question"].lower().split())
            user_words = set(user_message_lower.split())
            
            # Exact keyword matches (longer keywords = more specific)
            for keyword in faq["keywords"]:
                if len(keyword) > 4 and keyword in user_message_lower:
                    score += 3
                elif len(keyword) > 2 and keyword in user_message_lower:
                    score += 1
            
            # Question word matches
            common_words = question_words.intersection(user_words)
            # Remove common stop words
            stop_words = {'what', 'is', 'the', 'a', 'an', 'how', 'does', 'do', 'can', 'i', 'you', 'are', 'will', 'should'}
            common_words = common_words - stop_words
            score += len(common_words) * 2
            
            if score > best_score and score >= 4:  # Higher threshold for better matching
                best_score = score
                best_match = faq
        
        if best_match:
            return best_match["answer"]
        
        # Find relevant FAQs for context (but don't use directly unless very high score)
        relevant_faqs = find_relevant_faq(user_message, top_k=2)
    
    # Use LLM for generalization (preferred for better, unique responses)
    if use_llm:
        try:
            relevant_faqs = find_relevant_faq(user_message, top_k=2) if is_halal_related else []
            return get_llm_response(user_message, relevant_faqs, is_halal_related, features)
        except Exception as e:
            print(f"LLM error: {str(e)}")
            # Fallback to generic response
            return get_fallback_response(user_message, is_halal_related, features)
    
    # Fallback response
    return get_fallback_response(user_message, is_halal_related, features)


def get_llm_response(user_message, relevant_faqs=None, is_halal_related=True, features=None):
    """
    Get response from LLM (OpenAI) with context from FAQs and feature-specific information
    """
    try:
        from openai import OpenAI
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            # If no API key, use fallback
            return get_fallback_response(user_message, is_halal_related, features)
        
        client = OpenAI(api_key=api_key)
        
        # Build feature-specific context
        feature_context = ""
        if features:
            feature_context = get_feature_context(features)
        
        # Build context from relevant FAQs (only for Halal-related questions)
        faq_context = ""
        if is_halal_related and relevant_faqs:
            faq_context = "\n\nRelevant FAQ information:\n"
            for score, faq in relevant_faqs[:2]:
                faq_context += f"Q: {faq['question']}\nA: {faq['answer']}\n\n"
        
        # Combine all context
        context = ""
        if feature_context:
            context += f"\n{feature_context}\n"
        if faq_context:
            context += faq_context
        
        system_prompt = """You are a helpful and friendly AI assistant for the Halal Product Identifier application. You help users understand how to verify if products are Halal using four main features:

1. LOGO DETECTION: Uses YOLO AI to detect Halal certification logos in product images
2. INGREDIENT ANALYSIS: Uses OCR to extract text and ML to analyze if ingredients are Halal/Haram
3. E-CODE VERIFICATION: Checks food additive codes (E-codes) to determine if they're Halal, Haram, or need verification
4. BARCODE SCANNING: Scans product barcodes and searches databases to verify Halal status

When answering questions:
- Extract keywords from the user's question to identify which feature they're asking about
- Provide detailed, specific explanations about how that feature works and helps with Halal detection
- Be conversational, empathetic, and practical
- Keep responses informative but concise (3-5 sentences)
- Use examples when helpful
- If asked about a specific feature, focus your answer on that feature

For general questions about Halal verification, explain how the features work together.

Always maintain a warm, helpful tone. Use "I" and "you" to make it feel like a real conversation."""
        
        user_prompt = f"{context}User question: {user_message}\n\nBased on the context above, provide a helpful, detailed, and humanized response that directly addresses the user's question:"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=250,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except ImportError:
        return get_fallback_response(user_message, is_halal_related, features)
    except Exception as e:
        print(f"LLM API error: {str(e)}")
        return get_fallback_response(user_message, is_halal_related, features)


def get_fallback_response(user_message, is_halal_related=True, features=None):
    """
    Generate a helpful fallback response when LLM is not available
    Uses extracted features to provide specific answers
    """
    user_lower = user_message.lower()
    
    # General greetings and small talk
    if any(word in user_lower for word in ["hello", "hi", "hey", "greetings", "assalamu"]):
        return "Assalamu Alaikum! 👋 Hello! I'm here to help you with Halal product verification and answer your questions. How can I assist you today?"
    
    elif any(word in user_lower for word in ["thank", "thanks", "appreciate"]):
        return "You're very welcome! 😊 I'm glad I could help. Feel free to ask me anything else about Halal verification or anything else you'd like to know!"
    
    elif any(word in user_lower for word in ["bye", "goodbye", "see you", "farewell"]):
        return "Goodbye! Take care, and may you always find Halal products easily. Feel free to come back anytime you need help! 🙏"
    
    elif any(word in user_lower for word in ["how are you", "how's it going", "how do you do"]):
        return "I'm doing great, thank you for asking! 😊 I'm here and ready to help you with Halal product verification. What would you like to know?"
    
    # Halal-related fallback responses with feature-specific answers
    elif is_halal_related:
        # Use extracted features for more accurate responses
        if features and features.get('ecode'):
            return """E-code verification is a powerful tool for Halal detection! Here's how it helps:

E-codes are food additive codes (like E100, E621, E904) found on product labels. Many of these additives can be problematic for Halal diets because their source is unclear - they might come from pork, insects, or other non-Halal sources.

Our system has a comprehensive database that categorizes each E-code as:
- HALAL: Safe to consume
- HARAM: Not permissible (often from non-Halal sources)
- CHECK REQUIRED: Source needs verification

When you enter an E-code, you get instant verification with the product name, category, and specific recommendations. This helps you identify non-Halal additives before purchasing products. For example, E904 (Shellac) comes from insects, and E441 (Gelatin) may be from pork - our system flags these as Haram or Check Required.

This is especially useful because E-codes are often listed on products but their Halal status isn't obvious. By checking E-codes, you can avoid products with problematic additives!"""
        
        elif features and features.get('barcode'):
            return """Barcode scanning helps with Halal detection by quickly identifying products and their ingredients! Here's how it works:

When you scan a product's barcode (or enter it manually), our system searches multiple databases including Open Food Facts, Barcode Lookup, and UPC Database to find detailed product information. It extracts:
- Product name and brand
- Complete ingredient list
- Certification information
- E-codes present in the product

The system then analyzes the ingredients for Halal keywords and provides recommendations. This is much faster than manually reading labels and checking each ingredient. You can quickly verify multiple products while shopping!

The scanner works on any device with a camera - just point it at the barcode and get instant verification results. If scanning doesn't work, you can also enter the barcode manually."""
        
        elif features and features.get('logo'):
            return """Logo detection is a key feature for Halal verification! Here's how it helps:

Halal certification logos are official marks from recognized authorities (like JAKIM in Malaysia, MUI in Indonesia, MUIS in Singapore) that indicate a product is Halal certified. Our system uses YOLO (You Only Look Once) AI technology to automatically detect these logos in product images.

When you upload a product image, the AI scans it and:
- Identifies Halal certification logos from 51+ different authorities worldwide
- Draws green bounding boxes around detected logos
- Shows confidence scores for each detection
- Tells you which certification authority issued the logo

If a logo is detected, it's a strong indicator the product is Halal certified. If no logo is found, it doesn't necessarily mean non-Halal - the logo might be on a different side of the packaging or not visible in your photo. In that case, you can use other verification methods like ingredient analysis or E-code checking."""
        
        elif features and features.get('ingredient'):
            return """Ingredient analysis is crucial for Halal detection! Here's how it works:

Many products don't display Halal logos, but you can still verify them by analyzing the ingredient list. Our system uses two technologies:

1. OCR (Optical Character Recognition): Extracts text from images of ingredient lists
2. Machine Learning: Analyzes the extracted ingredients using a model trained on 500,000+ samples with 98.9% accuracy

When you upload an image of a product's ingredient list, the system:
- Extracts all text using OCR
- Analyzes ingredients for Halal/Haram classification
- Provides confidence scores and probabilities
- Gives recommendations based on the analysis

This is especially useful for products without visible Halal logos. You can quickly check if ingredients contain non-Halal components like pork derivatives, alcohol, or problematic additives. The system identifies patterns and keywords that indicate Halal or Haram status."""
        
        # Fallback to keyword-based matching if features not detected
        elif any(word in user_lower for word in ["logo", "detect", "image"]):
            return "I can help with logo detection! Upload an image of your product and our AI will scan for Halal certification logos. If a logo is found, you'll see green boxes around it. If not detected, try a clearer photo or check other sides of the packaging."
        
        elif any(word in user_lower for word in ["ingredient", "ocr", "text"]):
            return "For ingredient analysis, upload a clear image of the ingredient list. Our system uses OCR to extract text and AI to analyze if ingredients are Halal. Make sure the text is clear and readable for best results!"
        
        elif any(word in user_lower for word in ["e-code", "e code", "additive", "ecode"]):
            return "E-code verification helps check food additives. Enter an E-code (like E100, E621) and we'll tell you if it's Halal, Haram, or needs verification. Some E-codes like E904 and E441 can be problematic, so always check!"
        
        elif any(word in user_lower for word in ["barcode", "scan", "camera"]):
            return "Barcode scanning is easy! Click 'Start Scanner' and allow camera access. Point your camera at the product barcode - it will automatically detect and verify. You can also enter the barcode manually if scanning doesn't work."
        
        elif any(word in user_lower for word in ["help", "how", "what", "guide"]):
            return "I'm here to help! You can verify products in 4 ways: 1) Detect Halal logos by uploading product images, 2) Analyze ingredients using OCR, 3) Verify E-codes for food additives, 4) Scan barcodes with your camera. Try any method that works for your product!"
        
        else:
            return "I understand you're looking for help with Halal product verification. Our tool offers multiple ways to check products - logo detection, ingredient analysis, E-code verification, and barcode scanning. What specific aspect would you like to know more about? Feel free to ask me anything!"
    
    # General questions fallback
    else:
        return "I'm primarily designed to help with Halal product verification, but I'd be happy to chat! However, for the best answers to general questions, I'd recommend using an LLM service. For Halal-related questions, I'm your expert! What would you like to know?"


def get_suggested_questions():
    """
    Get a list of suggested questions for the chatbot
    """
    return [
        "What is Halal Product Identifier?",
        "How does logo detection work?",
        "What if no Halal logo is detected?",
        "How accurate is the ingredient analysis?",
        "What E-codes should I avoid?",
        "Can I scan barcodes from my phone?",
        "What countries' Halal logos are recognized?",
        "Is my data stored or shared?",
        "How do I know if a product is truly Halal?",
        "What's the difference between Halal and Haram?"
    ]


"""
FAQ Database for Halal Product Identifier Chatbot
Contains 15-16 common questions and humanized answers
"""
FAQ_DATABASE = [
    {
        "question": "What is Halal Product Identifier?",
        "answer": "Halal Product Identifier is an AI-powered web application that helps Muslims verify if food products are Halal certified. It combines four verification methods: logo detection using YOLO computer vision, ingredient analysis with OCR and machine learning, E-code verification for food additives, and barcode scanning. The tool is completely free to use and provides instant verification results to help you make informed Halal dietary choices.",
        "keywords": ["what", "halal", "product", "identifier", "tool", "purpose", "application", "what is"]
    },
    {
        "question": "How does logo detection work?",
        "answer": "Logo detection uses YOLO (You Only Look Once), a state-of-the-art object detection AI model. When you upload a product image, the system processes it through the YOLO neural network which has been trained on thousands of Halal certification logos. The AI identifies logo locations and draws green bounding boxes around detected logos, showing confidence percentages. It can detect logos from over 50 different certification authorities including JAKIM (Malaysia), MUI (Indonesia), MUIS (Singapore), and many others.",
        "keywords": ["logo", "detection", "how", "yolo", "detect", "works", "how does", "logo detection"]
    },
    {
        "question": "What if no Halal logo is detected?",
        "answer": "If no Halal logo is detected, don't worry - it doesn't necessarily mean the product is non-Halal. The logo might be on a different side of the packaging, the image quality might be poor, or the product could be certified but the logo isn't visible in your photo. I suggest: 1) Take a clearer, well-lit photo, 2) Check all sides of the packaging, 3) Try ingredient analysis or E-code verification as alternative methods, 4) Contact the manufacturer directly. Some products are Halal but don't display certification logos prominently.",
        "keywords": ["no", "logo", "detected", "not found", "missing", "absent", "what if", "no logo"]
    },
    {
        "question": "How accurate is the ingredient analysis?",
        "answer": "The ingredient analysis AI model achieves 98.9% accuracy on test datasets, trained on over 500,000 ingredient samples using Logistic Regression with TF-IDF vectorization. However, the overall accuracy depends on two factors: 1) OCR quality - clear images with readable text give better results, 2) Model prediction - the ML model itself is highly accurate. For critical dietary decisions, I recommend cross-checking with other verification methods or consulting a Halal certification authority.",
        "keywords": ["accuracy", "ingredient", "analysis", "reliable", "precise", "correct", "how accurate"]
    },
    {
        "question": "What E-codes should I avoid?",
        "answer": "E-codes that commonly require caution include: E904 (Shellac - often from insects), E441 (Gelatin - may be from pork), E120 (Cochineal/Carmine - from insects), E471 (Mono and diglycerides - source unclear), and E472 (Various esters - may contain non-Halal fats). E621 (MSG) is generally Halal but some people prefer to avoid it. Our system categorizes each E-code as Halal, Haram, or Check Required. When you see 'Check Required', it means the source needs verification - it's safest to avoid or consult a Halal authority.",
        "keywords": ["e-code", "avoid", "haram", "problematic", "which", "codes", "should i avoid", "ecode"]
    },
    {
        "question": "Can I scan barcodes from my phone?",
        "answer": "Absolutely! The barcode scanner works on any device with a camera - phones, tablets, or laptops. It uses the html5-qrcode library to access your device's camera directly through the browser. Simply click 'Start Scanner', grant camera permissions, and point your camera at the barcode. The system automatically detects the barcode and searches multiple databases (Open Food Facts, Barcode Lookup, UPC Database) to verify if the product is Halal. If scanning fails, there's also a manual entry option.",
        "keywords": ["barcode", "scan", "phone", "camera", "mobile", "can i scan", "barcode scanner"]
    },
    {
        "question": "What countries' Halal logos are recognized?",
        "answer": "The YOLO model recognizes Halal logos from 51 different certification authorities worldwide, including: Malaysia (JAKIM), Indonesia (MUI), Singapore (MUIS), UAE, Saudi Arabia, Turkey, Pakistan, India, Thailand, South Korea, Japan, China, Australia, New Zealand, South Africa, and many European countries. The model was trained on over 1,300 images covering various angles, lighting conditions, and logo variations to ensure robust detection across different packaging styles.",
        "keywords": ["countries", "logos", "recognized", "which", "malaysia", "indonesia", "what countries", "certification"]
    },
    {
        "question": "Is my data stored or shared?",
        "answer": "Your privacy and data security are our top priorities. All images you upload are processed in real-time and immediately discarded - they are never stored on our servers. We don't collect, store, or share any personal information or verification history. Each verification is completely independent and private. The only data temporarily held is during the active verification process, and it's cleared as soon as you close the results window.",
        "keywords": ["data", "privacy", "stored", "shared", "security", "personal", "is my data"]
    },
    {
        "question": "Why is my image not being analyzed?",
        "answer": "If image analysis isn't working, check these common issues: 1) File format - ensure it's JPG, PNG, or WEBP (not HEIC or other formats), 2) File size - very large images may timeout (try under 10MB), 3) Image quality - blurry or dark images may fail OCR, 4) Server connection - ensure backend is running on port 8000, 5) Browser compatibility - try a modern browser like Chrome or Firefox. For logo detection, ensure the image shows the product packaging clearly. For ingredient analysis, the text must be readable.",
        "keywords": ["image", "not working", "analyze", "error", "problem", "issue", "why", "not analyzed"]
    },
    {
        "question": "How do I know if a product is truly Halal?",
        "answer": "For absolute certainty about Halal status, use a multi-layered approach: 1) Use our tool's multiple verification methods together (logo detection + ingredient analysis + E-code check), 2) Look for official Halal certification marks from recognized authorities (JAKIM, MUI, etc.), 3) Contact the manufacturer directly to confirm certification, 4) Consult with your local Halal certification authority or Islamic scholar for critical decisions. Our AI tool is a helpful first step, but for products you consume regularly or have concerns about, expert verification provides the highest confidence.",
        "keywords": ["truly", "halal", "certain", "sure", "verify", "confirm", "how do i know", "truly halal"]
    },
    {
        "question": "What's the difference between Halal and Haram?",
        "answer": "Halal (حلال) means 'permissible' or 'lawful' in Arabic - these are foods and products allowed in Islam, such as properly slaughtered halal meat, fish, fruits, vegetables, and products with Halal-certified ingredients. Haram (حرام) means 'forbidden' or 'unlawful' - these include pork, alcohol, blood, carnivorous animals, and products containing non-Halal ingredients like pork gelatin or alcohol-based flavorings. There's also a third category: 'Check Required' or 'Mashbooh' - items where the source is unclear and needs verification. Our tool helps classify products into these categories.",
        "keywords": ["difference", "halal", "haram", "what", "meaning", "definition", "what's the difference", "between"]
    },
    {
        "question": "Can I use this for restaurant food?",
        "answer": "Our tool is primarily designed for packaged products with visible labels, barcodes, or ingredient lists. For restaurant food, it's more challenging because: 1) You typically can't see ingredient lists, 2) Certification logos may not be visible, 3) Barcodes aren't available for prepared meals. However, you can: ask restaurants to show their Halal certification certificate and use logo detection on it, check if they display Halal certification logos, or verify their certification number with the certifying authority. For restaurant verification, direct communication with the establishment and checking official certification is most reliable.",
        "keywords": ["restaurant", "food", "dining", "can", "use", "eat", "restaurant food"]
    },
    {
        "question": "How often is the database updated?",
        "answer": "The E-code database contains comprehensive information that's periodically reviewed and updated. The ingredient analysis model (98.9% accuracy) was trained on a large dataset and doesn't require frequent updates as it learns patterns. The logo detection YOLO model recognizes current certification logos from 51 authorities. However, since Halal certification standards and new products emerge regularly, I recommend: 1) Cross-checking very new products with certification authorities, 2) Verifying E-codes from official sources if uncertain, 3) Using multiple verification methods for confidence. The tool is designed to be current, but for absolute certainty on new products, consult official sources.",
        "keywords": ["update", "database", "current", "latest", "new", "recent", "how often", "updated"]
    },
    {
        "question": "What should I do if I get conflicting results?",
        "answer": "Conflicting results can happen when different verification methods give different answers. Here's what to do: 1) Re-verify with clearer images - poor image quality can cause errors, 2) Check all sides of packaging - logos or ingredients might be on different sides, 3) Prioritize ingredient analysis if logo isn't found - ingredients are more definitive, 4) Look for official certification numbers and verify with the certifying authority, 5) Contact the manufacturer for clarification, 6) When in doubt, err on the side of caution and avoid the product. Remember: if any method shows Haram or Check Required, it's safest to avoid until verified.",
        "keywords": ["conflicting", "different", "results", "conflict", "disagree", "mismatch", "conflicting results"]
    },
    {
        "question": "Is this tool free to use?",
        "answer": "Yes, absolutely! The Halal Product Identifier is 100% free with no hidden costs, subscriptions, or usage limits. You can verify unlimited products - whether it's logo detection, ingredient analysis, E-code checking, or barcode scanning. There are no premium features, no paywalls, and no registration required. We built this tool to make Halal verification accessible to everyone in the Muslim community. The only optional cost would be if you choose to use the LLM-powered chatbot (requires OpenAI API key), but even without it, all core features work perfectly with the FAQ system.",
        "keywords": ["free", "cost", "price", "money", "payment", "charge", "is this free", "free to use"]
    },
    {
        "question": "Can I use this offline?",
        "answer": "No, the tool requires an active internet connection to work. This is because: 1) Logo detection uses YOLO models that run on the backend server, 2) Ingredient analysis requires OCR processing and ML model inference on the server, 3) E-code and barcode verification need to query online databases and APIs. The AI models are computationally intensive and run on the server, not in your browser. However, once you receive verification results, you can view them offline. For offline verification, you'd need to wait until you have internet access, or use traditional methods like checking certification labels manually.",
        "keywords": ["offline", "internet", "connection", "without", "network", "online", "can i use offline"]
    },
    {
        "question": "What makes this better than other Halal verification apps?",
        "answer": "What sets our tool apart: 1) Four-in-one verification - combines logo detection, ingredient analysis, E-code checking, and barcode scanning in a single platform, 2) Advanced AI - uses YOLO object detection (state-of-the-art) and ML models with 98.9% accuracy, 3) No app download - web-based, works instantly on any device with a browser, 4) Comprehensive coverage - recognizes 51+ certification authorities and analyzes thousands of E-codes, 5) Detailed results - provides confidence scores, recommendations, and explanations, not just yes/no answers, 6) Completely free - no subscriptions or hidden costs. Most apps only do one thing - we do it all!",
        "keywords": ["better", "comparison", "other", "apps", "advantages", "why", "what makes", "better than"]
    }
]

def find_relevant_faq(user_query, top_k=3):
    """
    Find relevant FAQs based on keyword matching and similarity
    Returns top_k most relevant FAQs
    """
    query_lower = user_query.lower()
    query_words = set(query_lower.split())
    
    scored_faqs = []
    for faq in FAQ_DATABASE:
        score = 0
        # Check keyword matches
        for keyword in faq["keywords"]:
            if keyword in query_lower:
                score += 2
        # Check question word matches
        question_words = set(faq["question"].lower().split())
        common_words = query_words.intersection(question_words)
        score += len(common_words) * 1.5
        
        if score > 0:
            scored_faqs.append((score, faq))
    
    # Sort by score and return top_k
    scored_faqs.sort(key=lambda x: x[0], reverse=True)
    return [faq for score, faq in scored_faqs[:top_k]]


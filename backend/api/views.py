from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from django.views.decorators.csrf import csrf_exempt
import requests
from bs4 import BeautifulSoup
import re
import json
from .ocr_utils import extract_text_from_image
from .model_loader import predict_ingredient, load_model
from .yolo_logo_detector import detect_halal_logo
from .chatbot import get_chatbot_response, get_suggested_questions

@api_view(['POST'])
def verify_ecode(request):
    """
    Verify E-Code by scraping halal verification websites
    """
    try:
        ecode = request.data.get('code', '').strip().upper()
        
        if not ecode:
            return Response({
                'success': False,
                'error': 'E-Code is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate E-Code format
        if not re.match(r'^E\d{3,4}$', ecode):
            return Response({
                'success': False,
                'error': 'Invalid E-Code format. Please use format like E100, E621'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Scrape E-Code information
        halal_status, name, description, category, recommendations = scrape_ecode_info(ecode)
        
        return Response({
            'success': True,
            'data': {
                'code': ecode,
                'name': name,
                'halalStatus': halal_status,
                'category': category,
                'description': description,
                'recommendations': recommendations
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error verifying E-Code: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def verify_barcode(request):
    """
    Verify barcode using Open Food Facts API (better than scraping)
    """
    try:
        barcode = request.data.get('barcode', '').strip()
        
        if not barcode:
            return Response({
                'success': False,
                'error': 'Barcode is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate barcode format (8, 12, or 13 digits)
        if not re.match(r'^\d{8,13}$', barcode):
            return Response({
                'success': False,
                'error': 'Invalid barcode format. Please enter 8-13 digit barcode'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Try Open Food Facts API first
        product_info = get_product_from_barcode(barcode)
        
        # If not found, try scraping
        if not product_info:
            product_info = scrape_barcode_info(barcode)
        
        if not product_info:
            return Response({
                'success': False,
                'error': 'Product not found. Tried multiple sources but could not find product information for this barcode.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': True,
            'data': product_info
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error verifying barcode: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def scrape_ecode_info(ecode):
    """
    Scrape E-Code information from halal verification sources
    Returns: (status, name, description, category, recommendations)
    """
    # Comprehensive E-Code database with name, category, origin, and halal status
    ecode_database = {
        # HALAL - Colors
        'E100': ('HALAL', 'Curcumin', 'Natural color derived from turmeric', 'Food Colorant', 'Plant-based origin'),
        'E101': ('HALAL', 'Riboflavin (Vitamin B2)', 'Natural vitamin, plant or synthetic origin', 'Food Colorant / Vitamin', 'Safe for Halal consumption'),
        'E140': ('HALAL', 'Chlorophyll', 'Natural green color from plants', 'Food Colorant', 'Plant-based origin'),
        'E160a': ('HALAL', 'Beta-Carotene', 'Natural orange color from plants (carrots, etc.)', 'Food Colorant', 'Plant-based colorant'),
        'E160c': ('HALAL', 'Paprika Extract', 'Natural red color from paprika', 'Food Colorant', 'Plant-based origin'),
        'E163': ('HALAL', 'Anthocyanins', 'Natural color from fruits and vegetables', 'Food Colorant', 'Plant-based origin'),
        
        # HALAL - Preservatives
        'E200': ('HALAL', 'Sorbic Acid', 'Natural preservative from berries', 'Preservative', 'Natural origin'),
        'E202': ('HALAL', 'Potassium Sorbate', 'Salt of sorbic acid, natural preservative', 'Preservative', 'Safe for Halal consumption'),
        'E260': ('HALAL', 'Acetic Acid', 'Vinegar acid, plant-based', 'Acidulant', 'Plant-based origin'),
        'E270': ('HALAL', 'Lactic Acid', 'Naturally occurring acid, plant or dairy-based', 'Acidulant', 'Generally Halal'),
        'E300': ('HALAL', 'Ascorbic Acid (Vitamin C)', 'Natural antioxidant, plant-based or synthetic', 'Antioxidant / Vitamin', 'Safe for Halal consumption'),
        'E301': ('HALAL', 'Sodium Ascorbate', 'Salt of Vitamin C, antioxidant', 'Antioxidant', 'Safe for Halal consumption'),
        'E330': ('HALAL', 'Citric Acid', 'Natural acid from citrus fruits', 'Acidulant', 'Plant-based origin'),
        
        # HALAL - Other
        'E153': ('HALAL', 'Carbon Black', 'Natural charcoal-based color', 'Food Colorant', 'Generally Halal'),
        'E170': ('HALAL', 'Calcium Carbonate', 'Natural mineral from rocks or shells', 'Mineral', 'Safe for Halal consumption'),
        'E325': ('HALAL', 'Sodium Lactate', 'Salt of lactic acid', 'Acidulant', 'Generally Halal'),
        'E440': ('HALAL', 'Pectin', 'Natural gelling agent from fruits', 'Gelling Agent', 'Plant-based origin'),
        'E500': ('HALAL', 'Sodium Carbonates', 'Natural mineral salt, chemical/plant origin', 'Acidity Regulator', 'Chemical/plant origin'),
        'E951': ('HALAL', 'Aspartame', 'Synthetic sweetener, does not contain animal products', 'Sweetener', 'Synthetic sweetener'),
        
        # CHECK_REQUIRED - Source Dependent
        'E322': ('CHECK_REQUIRED', 'Lecithin', 'Emulsifier, can be from soy (Halal) or egg (check) or pork (Haram)', 'Emulsifier', 'Source must be verified - check if from soy or animal'),
        'E621': ('CHECK_REQUIRED', 'Monosodium Glutamate (MSG)', 'Flavor enhancer, source-dependent', 'Flavor Enhancer', 'Check manufacturing source'),
        'E471': ('CHECK_REQUIRED', 'Mono and Diglycerides of Fatty Acids', 'Emulsifier, source-dependent (may be from animal fats)', 'Emulsifier', 'Source must be verified - may contain animal fats'),
        'E904': ('CHECK_REQUIRED', 'Shellac', 'Resin from insects (lac bugs)', 'Glazing Agent', 'Insect-derived - requires verification per Islamic dietary laws'),
        'E441': ('CHECK_REQUIRED', 'Gelatin', 'Protein from animal bones/skin - must check source', 'Gelling Agent', 'Source must be verified - Haram if from pork, Halal if from Halal-certified animals'),
        'E120': ('CHECK_REQUIRED', 'Cochineal / Carmine', 'Red color from insects (cochineal bugs)', 'Food Colorant', 'Insect-derived - requires verification'),
        
        # HARAM
        'E542': ('HARAM', 'Edible Bone Phosphate', 'Phosphate derived from animal bones', 'Mineral', 'Derived from bones - not Halal'),
    }
    
    # Check database first
    if ecode in ecode_database:
        status, name, description, category, origin = ecode_database[ecode]
        
        if status == 'HALAL':
            recommendations = [
                'Safe to consume for Halal dietary requirements',
                f'{name} is derived from {origin.lower()}',
                'No verification needed'
            ]
        elif status == 'CHECK_REQUIRED':
            recommendations = [
                'Contact product manufacturer for source verification',
                'Check with Halal certification authority',
                f'{name} source must be verified - {origin.lower()}',
                'If source cannot be verified, avoid the product'
            ]
        else:  # HARAM
            recommendations = [
                'Avoid this product - not Halal',
                f'{name} is {origin.lower()}',
                'Contains non-Halal ingredients',
                'Do not consume'
            ]
        
        full_description = f"{name} - {description}. Origin: {origin}."
        return status, name, full_description, category, recommendations
    
    # Try scraping from ecodehalalcheck.com
    try:
        url = f'https://www.ecodehalalcheck.com/search?q={ecode}'
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text().lower()
            
            # Extract product name if possible
            name = None
            name_elements = soup.find_all(['h1', 'h2', 'h3', 'strong', 'b'], string=re.compile(rf'{ecode}|E-code', re.I))
            if name_elements:
                for elem in name_elements:
                    text_elem = elem.get_text()
                    if ecode.upper() in text_elem:
                        # Try to extract name after E-Code
                        parts = text_elem.split(ecode.upper(), 1)
                        if len(parts) > 1:
                            name = parts[1].strip().split('\n')[0].strip()
                            if not name or len(name) > 100:
                                name = None
                        break
            
            # Determine category based on common patterns
            category = 'Food Additive'
            if any(word in text for word in ['color', 'colour', 'dye']):
                category = 'Food Colorant'
            elif any(word in text for word in ['preservative', 'preserve']):
                category = 'Preservative'
            elif any(word in text for word in ['emulsifier', 'emulsion']):
                category = 'Emulsifier'
            elif any(word in text for word in ['sweetener', 'sugar']):
                category = 'Sweetener'
            elif any(word in text for word in ['acid', 'acidulant']):
                category = 'Acidulant'
            elif any(word in text for word in ['gel', 'gelling']):
                category = 'Gelling Agent'
            
            # Check for halal status
            if 'haram' in text and ('halal' not in text or text.find('haram') < text.find('halal')):
                status = 'HARAM'
                description = f'{ecode} is not Halal according to verification sources'
                recommendations = [
                    'Avoid this product - not Halal',
                    'Contains non-Halal ingredients',
                    'Do not consume'
                ]
            elif 'halal' in text and ('haram' not in text or text.find('halal') < text.find('haram')):
                status = 'HALAL'
                description = f'{ecode} is verified as Halal'
                recommendations = [
                    'Safe to consume for Halal dietary requirements',
                    'No verification needed'
                ]
            elif any(word in text for word in ['doubtful', 'check', 'verify', 'depends', 'source']):
                status = 'CHECK_REQUIRED'
                description = f'{ecode} requires source verification'
                recommendations = [
                    'Contact product manufacturer for source verification',
                    'Check with Halal certification authority',
                    'Review ingredient source'
                ]
            else:
                status = 'CHECK_REQUIRED'
                description = f'{ecode} status unclear from sources'
                recommendations = [
                    'Contact product manufacturer',
                    'Check with Halal certification authority'
                ]
            
            product_name = name if name else f'E-Code {ecode}'
            return status, product_name, description, category, recommendations
            
    except Exception as e:
        print(f"Error scraping ecodehalalcheck.com: {str(e)}")
        pass
    
    # Try international-halal.com
    try:
        url = f'https://international-halal.com/ecodes/{ecode.lower()}/'
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text().lower()
            
            # Extract name
            name = None
            title = soup.find('title')
            if title:
                title_text = title.get_text()
                if ecode.upper() in title_text:
                    name = title_text.split('-')[0].strip() if '-' in title_text else f'E-Code {ecode}'
            
            if 'haram' in text:
                status = 'HARAM'
                description = f'{ecode} is not Halal'
                category = 'Food Additive'
                recommendations = ['Avoid this product', 'Not Halal']
            elif 'halal' in text:
                status = 'HALAL'
                description = f'{ecode} is listed as Halal'
                category = 'Food Additive'
                recommendations = ['Safe to consume']
            else:
                status = 'CHECK_REQUIRED'
                description = f'{ecode} requires verification'
                category = 'Food Additive'
                recommendations = ['Check with manufacturer']
            
            product_name = name if name else f'E-Code {ecode}'
            return status, product_name, description, category, recommendations
            
    except Exception as e:
        print(f"Error scraping international-halal.com: {str(e)}")
        pass
    
    # Default response for unknown E-Codes
    return 'CHECK_REQUIRED', f'E-Code {ecode}', f'{ecode} status unknown. Requires further investigation.', 'Food Additive', [
        'Contact product manufacturer for verification',
        'Check with Halal certification authority',
        'Review product label and ingredient list',
        'When in doubt, avoid the product'
    ]


def get_product_from_barcode(barcode):
    """
    Get product information from Open Food Facts API
    """
    try:
        # Open Food Facts API endpoint
        url = f'https://world.openfoodfacts.org/api/v0/product/{barcode}.json'
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('status') == 1 and data.get('product'):
                product = data['product']
                
                # Extract product information
                product_name = product.get('product_name', product.get('product_name_en', 'Unknown Product'))
                brand = product.get('brands', 'Unknown Brand')
                categories = product.get('categories', '')
                ingredients = product.get('ingredients_text', product.get('ingredients_text_en', 'Not available'))
                
                # Check for halal certifications
                labels = product.get('labels', '').lower()
                certifications = product.get('certifications', '').lower()
                additifs = product.get('additives', [])
                
                # Determine halal status
                halal_status = 'CHECK_REQUIRED'
                logo_type = None
                certification = None
                description = 'Product information found. Halal status requires verification.'
                
                # Check for halal labels/certifications
                halal_keywords = ['halal', 'islamic', 'jakim', 'hfsaa', 'ifsan', 'halal-turkey']
                
                for keyword in halal_keywords:
                    if keyword in labels or keyword in certifications:
                        halal_status = 'HALAL'
                        if 'jakim' in labels or 'jakim' in certifications:
                            logo_type = 'MY (Malaysia)'
                            certification = 'Certified by Malaysia JAKIM'
                        elif 'hfsaa' in labels or 'hfsaa' in certifications:
                            logo_type = 'SG (Singapore)'
                            certification = 'Certified by Singapore HFSAA'
                        elif 'halal-turkey' in labels or 'halal-turkey' in certifications:
                            logo_type = 'TR (Turkey)'
                            certification = 'Certified by Turkey Halal Authority'
                        else:
                            certification = 'Halal Certified'
                        description = f'Product is certified Halal. {certification}'
                        break
                
                # Check additives (E-codes)
                e_codes = []
                if additifs:
                    e_codes = [f"E{code}" for code in additifs]
                
                # If no halal certification found, check ingredients for haram items
                if halal_status == 'CHECK_REQUIRED':
                    haram_keywords = ['gelatin', 'lard', 'pork', 'alcohol', 'wine', 'beer']
                    ingredients_lower = ingredients.lower()
                    
                    for keyword in haram_keywords:
                        if keyword in ingredients_lower:
                            halal_status = 'CHECK_REQUIRED'
                            description = 'Product contains ingredients that require verification. Please review carefully.'
                            break
                
                return {
                    'barcode': barcode,
                    'productName': product_name,
                    'brand': brand,
                    'halalStatus': halal_status,
                    'logoType': logo_type,
                    'certification': certification,
                    'description': description,
                    'eCode': ', '.join(e_codes) if e_codes else 'Not available',
                    'ingredients': ingredients if ingredients != 'Not available' else 'Ingredients list not available',
                    'categories': categories
                }
        
        return None
        
    except Exception as e:
        print(f"Error fetching from Open Food Facts: {str(e)}")
        return None


def scrape_barcode_info(barcode):
    """
    Scrape product information from various barcode lookup websites
    """
    # Try multiple barcode lookup websites
    sources = [
        {
            'url': f'https://www.barcodelookup.com/{barcode}',
            'name': 'Barcode Lookup'
        },
        {
            'url': f'https://www.upcdatabase.com/item/{barcode}',
            'name': 'UPC Database'
        },
        {
            'url': f'https://barcode.tec-it.com/en/EAN13?data={barcode}',
            'name': 'Tec-IT'
        }
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    
    for source in sources:
        try:
            response = requests.get(source['url'], headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                text = soup.get_text()
                
                # Try to extract product name
                product_name = None
                brand = None
                ingredients = None
                
                # Look for product name in various HTML elements
                name_selectors = [
                    'h1', 'h2', 'h3', 
                    '.product-name', '.product-title', '.title',
                    '[itemprop="name"]', '[class*="product"]', '[class*="name"]'
                ]
                
                for selector in name_selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        elem_text = elem.get_text().strip()
                        if elem_text and len(elem_text) < 200 and barcode not in elem_text:
                            product_name = elem_text
                            break
                    if product_name:
                        break
                
                # Look for brand
                brand_selectors = [
                    '[itemprop="brand"]', '[class*="brand"]', '.brand'
                ]
                for selector in brand_selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        elem_text = elem.get_text().strip()
                        if elem_text and len(elem_text) < 100:
                            brand = elem_text
                            break
                    if brand:
                        break
                
                # Look for ingredients
                ingredients_selectors = [
                    '[itemprop="ingredients"]', '[class*="ingredient"]', 
                    'p:contains("ingredient")', 'div:contains("ingredient")'
                ]
                for selector in ingredients_selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        elem_text = elem.get_text().strip()
                        if 'ingredient' in elem_text.lower() and len(elem_text) < 500:
                            ingredients = elem_text
                            break
                    if ingredients:
                        break
                
                # Analyze ingredients for halal status
                halal_status = 'CHECK_REQUIRED'
                description = 'Product information found. Halal status requires verification.'
                certification = None
                logo_type = None
                
                if ingredients:
                    ingredients_lower = ingredients.lower()
                    
                    # Check for haram ingredients
                    haram_keywords = ['gelatin', 'lard', 'pork', 'alcohol', 'wine', 'beer', 'porcine', 'pork fat']
                    for keyword in haram_keywords:
                        if keyword in ingredients_lower:
                            halal_status = 'HARAM'
                            description = f'Product contains {keyword} - not Halal'
                            break
                    
                    # Check for halal indicators
                    if halal_status == 'CHECK_REQUIRED':
                        halal_keywords = ['halal', 'jakim', 'hfsaa', 'mui', 'islamic']
                        for keyword in halal_keywords:
                            if keyword in ingredients_lower or keyword in text.lower():
                                halal_status = 'HALAL'
                                if 'jakim' in text.lower():
                                    certification = 'Certified by Malaysia JAKIM'
                                    logo_type = 'MY (Malaysia)'
                                elif 'hfsaa' in text.lower():
                                    certification = 'Certified by Singapore HFSAA'
                                    logo_type = 'SG (Singapore)'
                                elif 'mui' in text.lower():
                                    certification = 'Certified by MUI (Indonesia)'
                                    logo_type = 'ID (Indonesia)'
                                else:
                                    certification = 'Halal Certified'
                                description = f'Product appears to be Halal certified'
                                break
                
                # Extract E-Codes from text
                e_codes = re.findall(r'E\d{3,4}', text)
                e_code_str = ', '.join(sorted(set(e_codes))) if e_codes else 'Not detected'
                
                if product_name:
                    return {
                        'barcode': barcode,
                        'productName': product_name,
                        'brand': brand or 'Unknown Brand',
                        'halalStatus': halal_status,
                        'logoType': logo_type,
                        'certification': certification,
                        'description': description,
                        'eCode': e_code_str,
                        'ingredients': ingredients or 'Ingredients not available from source',
                        'categories': 'Product information scraped from web source',
                        'source': source['name']
                    }
                    
        except Exception as e:
            print(f"Error scraping {source['name']}: {str(e)}")
            continue
    
    # Try Google search as last resort
    try:
        search_url = f'https://www.google.com/search?q={barcode}+product+barcode'
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Extract first few search results
            results = soup.find_all('h3', limit=3)
            if results:
                # Try to get product info from search results
                product_name = results[0].get_text().strip() if results else f'Product {barcode}'
                
                return {
                    'barcode': barcode,
                    'productName': product_name,
                    'brand': 'Unknown',
                    'halalStatus': 'CHECK_REQUIRED',
                    'logoType': None,
                    'certification': None,
                    'description': 'Limited information available. Please verify manually.',
                    'eCode': 'Not available',
                    'ingredients': 'Not available',
                    'categories': 'Limited information from search',
                    'source': 'Google Search'
                }
    except Exception:
        pass
    
    return None


@api_view(['POST'])
def analyze_ingredients(request):
    """
    Analyze ingredients from uploaded image using OCR and ML model
    """
    try:
        # Check if image file is provided
        if 'image' not in request.FILES:
            return Response({
                'success': False,
                'error': 'No image file provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        image_file = request.FILES['image']
        
        # Validate file type
        if not image_file.content_type.startswith('image/'):
            return Response({
                'success': False,
                'error': 'Invalid file type. Please upload an image file.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Extract text using OCR
        try:
            extracted_text = extract_text_from_image(image_file)
            
            if not extracted_text or len(extracted_text.strip()) < 5:
                return Response({
                    'success': False,
                    'error': 'Could not extract text from image. Please ensure the image contains clear, readable ingredient text.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'OCR failed: {str(e)}. Please ensure Tesseract OCR is installed.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Load model (will be cached after first load)
        try:
            model, vectorizer = load_model()
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Model loading failed: {str(e)}. Please ensure model files are available.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Predict using ML model
        try:
            prediction, confidence, probabilities = predict_ingredient(extracted_text, model, vectorizer)
            
            # Determine halal status
            halal_status = prediction  # Should be 'HALAL' or 'HARAM'
            
            # Create description
            if halal_status == 'HALAL':
                description = f'Ingredients analyzed: {extracted_text[:200]}... The model predicts these ingredients are HALAL with {confidence*100:.1f}% confidence.'
            elif halal_status == 'HARAM':
                description = f'Ingredients analyzed: {extracted_text[:200]}... The model predicts these ingredients are HARAM with {confidence*100:.1f}% confidence.'
            else:
                description = f'Ingredients analyzed: {extracted_text[:200]}... Status requires further verification.'
            
            # Create recommendations
            if halal_status == 'HALAL':
                recommendations = [
                    'Ingredients appear to be Halal',
                    f'Confidence: {confidence*100:.1f}%',
                    'Safe to consume for Halal dietary requirements'
                ]
            elif halal_status == 'HARAM':
                recommendations = [
                    'Ingredients contain non-Halal components',
                    f'Confidence: {confidence*100:.1f}%',
                    'Avoid this product',
                    'Do not consume'
                ]
            else:
                recommendations = [
                    'Status unclear - requires manual verification',
                    'Check with Halal certification authority',
                    'Review ingredient list carefully'
                ]
            
            return Response({
                'success': True,
                'data': {
                    'extractedText': extracted_text,
                    'halalStatus': halal_status,
                    'confidence': confidence,
                    'probabilities': probabilities,
                    'description': description,
                    'recommendations': recommendations,
                    'prediction': prediction
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Prediction failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error analyzing ingredients: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def detect_logo(request):
    """
    Detect Halal certification logo in uploaded image using YOLO
    Returns HALAL if logo detected, HARAM if not
    """
    try:
        # Check if image file is provided
        if 'image' not in request.FILES:
            return Response({
                'success': False,
                'error': 'No image file provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        image_file = request.FILES['image']
        
        # Validate file type
        if not image_file.content_type.startswith('image/'):
            return Response({
                'success': False,
                'error': 'Invalid file type. Please upload an image file.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Detect halal logo using YOLO
        try:
            detection_result = detect_halal_logo(image_file, confidence_threshold=0.25)
            
            # Determine detection status
            if detection_result['detected']:
                detection_status = 'Detected'
                description = (
                    f"Halal certification logo detected with {detection_result['confidence']*100:.1f}% confidence. "
                    f"Found {detection_result['logo_count']} logo(s) in the image."
                )
                if detection_result['logo_type']:
                    description += f" Logo type: {detection_result['logo_type']}"
                
                recommendations = [
                    'Halal certification logo detected',
                    f'Confidence: {detection_result["confidence"]*100:.1f}%',
                    'Product appears to be Halal certified',
                    'Safe to consume for Halal dietary requirements',
                    'Verify the certification is valid and not expired'
                ]
            else:
                detection_status = 'Not Detected'
                description = (
                    "No Halal certification logo detected in the image. "
                    "The product may not be Halal certified or the logo may not be visible."
                )
                recommendations = [
                    'No Halal logo detected in this image',
                    'Product may not be Halal certified',
                    'Try taking a clearer photo of the product packaging',
                    'Check other sides of the packaging for Halal logo',
                    'Consider checking with Halal certification authority'
                ]
            
            return Response({
                'success': True,
                'data': {
                    'detectionStatus': detection_status,
                    'detected': detection_result['detected'],
                    'confidence': detection_result['confidence'],
                    'logoCount': detection_result['logo_count'],
                    'logoType': detection_result['logo_type'],
                    'boxes': detection_result['boxes'],
                    'description': description,
                    'recommendations': recommendations
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Logo detection failed: {str(e)}. Please ensure YOLO model (best.pt) is available and ultralytics is installed.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error detecting logo: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def chatbot(request):
    """
    Chatbot endpoint for FAQ and general questions
    """
    try:
        user_message = request.data.get('message', '').strip()
        
        if not user_message:
            return Response({
                'success': False,
                'error': 'Message is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get chatbot response
        use_llm = request.data.get('use_llm', True)  # Default to True
        response = get_chatbot_response(user_message, use_llm=use_llm)
        
        return Response({
            'success': True,
            'response': response,
            'message': user_message
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error processing chat message: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def chatbot_suggestions(request):
    """
    Get suggested questions for the chatbot
    """
    try:
        suggestions = get_suggested_questions()
        return Response({
            'success': True,
            'suggestions': suggestions
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Error getting suggestions: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


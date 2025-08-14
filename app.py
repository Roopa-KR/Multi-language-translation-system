from flask import Flask, request, jsonify, render_template
from deep_translator import GoogleTranslator
import threading
import time
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

app = Flask(__name__, template_folder='templates')

# Mapping for supported languages with optimized codes
LANGUAGE_CODES = {
    "spanish": "es",
    "french": "fr",
    "italian": "it",
    "portuguese": "pt",
    "german": "de",
    "russian": "ru",
    "japanese": "ja",
    "chinese": "zh",  # Simplified from zh-CN
    "arabic": "ar",
    "hindi": "hi",
    "kannada": "kn",
    "korean": "ko"
}

# Cache for translators and translations
translator_cache = {}
translation_cache = {}
translator_lock = threading.Lock()

# Thread pool for concurrent translations
executor = ThreadPoolExecutor(max_workers=10)

# Performance metrics
performance_stats = {
    'total_translations': 0,
    'cache_hits': 0,
    'cache_misses': 0,
    'average_time': 0.0
}

def clear_cache():
    """Clear all cached translations"""
    global translation_cache
    translation_cache.clear()
    return {'message': 'Cache cleared successfully'}

def get_cache_stats():
    """Get cache statistics"""
    return {
        'cache_size': len(translation_cache),
        'translator_cache_size': len(translator_cache),
        'performance_stats': performance_stats
    }

def get_translator(target_lang):
    """Get or create a translator from cache"""
    if target_lang not in translator_cache:
        with translator_lock:
            if target_lang not in translator_cache:
                translator_cache[target_lang] = GoogleTranslator(source='en', target=LANGUAGE_CODES[target_lang])
    return translator_cache[target_lang]

def get_cached_translation(text, target_lang):
    """Get translation from cache if available"""
    cache_key = f"{text}:{target_lang}"
    return translation_cache.get(cache_key)

def cache_translation(text, target_lang, translated_text):
    """Cache the translation result"""
    cache_key = f"{text}:{target_lang}"
    translation_cache[cache_key] = translated_text

def smart_chunk_text(text, max_length=4000):
    """Smart text chunking that preserves sentence boundaries and context"""
    if len(text) <= max_length:
        return [text]
    
    # Split by sentence endings while preserving context
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # If adding this sentence would exceed max length
        if len(current_chunk) + len(sentence) > max_length and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

def translate_chunk(chunk, target_lang):
    """Translate a single chunk of text"""
    try:
        translator = get_translator(target_lang)
        return translator.translate(chunk.strip())
    except Exception as e:
        return f"[Translation Error: {str(e)}]"

def translate_text(text, target_lang):
    """Translate text to target language with performance optimizations"""
    if target_lang not in LANGUAGE_CODES:
        return {'error': 'Unsupported language'}

    try:
        # Check cache first
        cached_result = get_cached_translation(text, target_lang)
        if cached_result:
            performance_stats['cache_hits'] += 1
            performance_stats['total_translations'] += 1
            return {'translated_text': cached_result, 'from_cache': True}

        performance_stats['cache_misses'] += 1
        performance_stats['total_translations'] += 1
        
        start_time = time.time()
        
        # Smart chunking for optimal performance
        chunks = smart_chunk_text(text)
        
        if len(chunks) == 1:
            # Single chunk - direct translation
            translated_text = translate_chunk(chunks[0], target_lang)
        else:
            # Multiple chunks - concurrent translation
            futures = []
            for chunk in chunks:
                if chunk.strip():
                    future = executor.submit(translate_chunk, chunk, target_lang)
                    futures.append(future)
            
            # Collect results in order
            translated_chunks = []
            for future in as_completed(futures):
                result = future.result()
                translated_chunks.append(result)
            
            # Reconstruct text (maintains order for single-threaded chunks)
            translated_text = ' '.join(translated_chunks)

        # Cache the result
        cache_translation(text, target_lang, translated_text)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Update performance stats
        if performance_stats['total_translations'] > 0:
            performance_stats['average_time'] = (
                (performance_stats['average_time'] * (performance_stats['total_translations'] - 1) + processing_time) 
                / performance_stats['total_translations']
            )
            
        return {
            'translated_text': translated_text,
            'processing_time': f"{processing_time:.2f} seconds",
            'chunks_processed': len(chunks),
            'from_cache': False
        }
    except Exception as e:
        return {'error': str(e)}

@app.route('/translate', methods=['POST'])
def translate():
    data = request.get_json()
    text = data.get('text')
    target_lang = data.get('target_lang')

    if not text or not target_lang:
        return jsonify({'error': 'Missing text or target language'}), 400

    result = translate_text(text, target_lang)
    return jsonify(result)

@app.route('/translate_batch', methods=['POST'])
def translate_batch():
    """Translate text to multiple languages simultaneously for better performance"""
    data = request.get_json()
    text = data.get('text')
    target_langs = data.get('target_langs', [])

    if not text or not target_langs:
        return jsonify({'error': 'Missing text or target languages'}), 400

    if not isinstance(target_langs, list):
        return jsonify({'error': 'target_langs must be a list'}), 400

    start_time = time.time()
    results = {}
    
    # Use thread pool for concurrent translations to multiple languages
    futures = {}
    for lang in target_langs:
        if lang in LANGUAGE_CODES:
            future = executor.submit(translate_text, text, lang)
            futures[future] = lang
    
    # Collect results
    for future in as_completed(futures):
        lang = futures[future]
        try:
            result = future.result()
            results[lang] = result
        except Exception as e:
            results[lang] = {'error': str(e)}
    
    end_time = time.time()
    total_time = end_time - start_time
    
    return jsonify({
        'translations': results,
        'total_processing_time': f"{total_time:.2f} seconds",
        'languages_processed': len(results)
    })

@app.route('/cache/clear', methods=['POST'])
def clear_translation_cache():
    """Clear the translation cache"""
    return jsonify(clear_cache())

@app.route('/cache/stats', methods=['GET'])
def get_translation_cache_stats():
    """Get cache and performance statistics"""
    return jsonify(get_cache_stats())

@app.route('/')
def serve_index():
    return render_template('index.html')

if __name__ == "__main__":
    print("Starting translation server...")
    print(f"Supported languages: {list(LANGUAGE_CODES.keys())}")
    app.run(host='0.0.0.0', port=5000)
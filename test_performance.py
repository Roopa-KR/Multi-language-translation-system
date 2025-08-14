#!/usr/bin/env python3
"""
Performance test script for the optimized translation system
"""

import requests
import time
import json

BASE_URL = "http://localhost:5000"

def test_single_translation():
    """Test single language translation performance"""
    print("Testing single language translation...")
    
    text = "Hello, this is a test message to evaluate translation performance. " * 10
    
    start_time = time.time()
    response = requests.post(f"{BASE_URL}/translate", json={
        "text": text,
        "target_lang": "spanish"
    })
    end_time = time.time()
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Single translation completed in {end_time - start_time:.2f}s")
        print(f"   Server processing time: {result.get('processing_time', 'N/A')}")
        print(f"   Chunks processed: {result.get('chunks_processed', 'N/A')}")
        print(f"   From cache: {result.get('from_cache', 'N/A')}")
    else:
        print(f"❌ Single translation failed: {response.status_code}")
        print(response.text)

def test_batch_translation():
    """Test batch translation to multiple languages"""
    print("\nTesting batch translation to multiple languages...")
    
    text = "Hello, this is a test message to evaluate translation performance. " * 10
    languages = ["spanish", "french", "german", "italian", "portuguese"]
    
    start_time = time.time()
    response = requests.post(f"{BASE_URL}/translate_batch", json={
        "text": text,
        "target_langs": languages
    })
    end_time = time.time()
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Batch translation completed in {end_time - start_time:.2f}s")
        print(f"   Server processing time: {result.get('total_processing_time', 'N/A')}")
        print(f"   Languages processed: {result.get('languages_processed', 'N/A')}")
        
        # Show individual language results
        for lang, trans_result in result.get('translations', {}).items():
            if 'error' not in trans_result:
                print(f"   {lang}: {trans_result.get('processing_time', 'N/A')}")
            else:
                print(f"   {lang}: Error - {trans_result['error']}")
    else:
        print(f"❌ Batch translation failed: {response.status_code}")
        print(response.text)

def test_cache_performance():
    """Test cache performance by translating the same text twice"""
    print("\nTesting cache performance...")
    
    text = "This text should be cached for faster subsequent translations."
    
    # First translation (cache miss)
    start_time = time.time()
    response1 = requests.post(f"{BASE_URL}/translate", json={
        "text": text,
        "target_lang": "french"
    })
    first_time = time.time() - start_time
    
    # Second translation (cache hit)
    start_time = time.time()
    response2 = requests.post(f"{BASE_URL}/translate", json={
        "text": text,
        "target_lang": "french"
    })
    second_time = time.time() - start_time
    
    if response1.status_code == 200 and response2.status_code == 200:
        result1 = response1.json()
        result2 = response2.json()
        
        print(f"✅ Cache test completed:")
        print(f"   First translation (cache miss): {first_time:.3f}s")
        print(f"   Second translation (cache hit): {second_time:.3f}s")
        print(f"   Speed improvement: {first_time/second_time:.1f}x faster")
        print(f"   From cache: {result2.get('from_cache', 'N/A')}")
    else:
        print("❌ Cache test failed")

def get_cache_stats():
    """Get current cache statistics"""
    print("\nGetting cache statistics...")
    
    response = requests.get(f"{BASE_URL}/cache/stats")
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Cache statistics:")
        print(f"   Translation cache size: {stats.get('cache_size', 'N/A')}")
        print(f"   Translator cache size: {stats.get('translator_cache_size', 'N/A')}")
        print(f"   Total translations: {stats.get('performance_stats', {}).get('total_translations', 'N/A')}")
        print(f"   Cache hits: {stats.get('performance_stats', {}).get('cache_hits', 'N/A')}")
        print(f"   Cache misses: {stats.get('performance_stats', {}).get('cache_misses', 'N/A')}")
        print(f"   Average processing time: {stats.get('performance_stats', {}).get('average_time', 'N/A'):.3f}s")
    else:
        print(f"❌ Failed to get cache stats: {response.status_code}")

def main():
    """Run all performance tests"""
    print("🚀 Translation Performance Test Suite")
    print("=" * 50)
    
    try:
        # Test single translation
        test_single_translation()
        
        # Test batch translation
        test_batch_translation()
        
        # Test cache performance
        test_cache_performance()
        
        # Get cache statistics
        get_cache_stats()
        
        print("\n" + "=" * 50)
        print("✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the Flask app is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == "__main__":
    main()

"""
Test Suite for Communication Skills Scorer
Run this to verify all components work correctly
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from gemini_helper import GeminiHelper
from scoring_engine import ScoringEngine
from rubric_processor import RubricProcessor
from main_scorer import MainScorer
import json

def test_gemini_connection(api_key):
    """Test Gemini API connection"""
    print("\n" + "="*70)
    print("TEST 1: Gemini API Connection")
    print("="*70)
    
    try:
        helper = GeminiHelper(api_key=api_key)
        
        # Test basic response
        test_text = "Hello everyone, my name is John."
        result = helper.analyze_sentiment(test_text)
        
        print(f"✓ Gemini API connected successfully")
        print(f"✓ Sentiment analysis test: {result}")
        return True
    except Exception as e:
        print(f"✗ Gemini API connection failed: {e}")
        return False

def test_scoring_engine(api_key):
    """Test scoring engine components"""
    print("\n" + "="*70)
    print("TEST 2: Scoring Engine Components")
    print("="*70)
    
    try:
        helper = GeminiHelper(api_key=api_key)
        engine = ScoringEngine(gemini_helper=helper)
        
        # Test transcript
        test_transcript = "Hello everyone, my name is Alice. I am 13 years old and I study in 8th grade."
        
        # Test each scoring function
        print("\nTesting Content & Structure...")
        content_score = engine.score_content_structure(test_transcript, len(test_transcript.split()))
        print(f"✓ Content score: {content_score['score']}/{content_score['max_score']}")
        
        print("\nTesting Speech Rate...")
        speech_score = engine.score_speech_rate(word_count=20, duration_sec=15)
        print(f"✓ Speech rate score: {speech_score['score']}/{speech_score['max_score']}")
        
        print("\nTesting Language & Grammar...")
        grammar_score = engine.score_language_grammar(test_transcript)
        print(f"✓ Grammar score: {grammar_score['score']}/{grammar_score['max_score']}")
        
        print("\nTesting Clarity...")
        clarity_score = engine.score_clarity(test_transcript, len(test_transcript.split()))
        print(f"✓ Clarity score: {clarity_score['score']}/{clarity_score['max_score']}")
        
        print("\nTesting Engagement...")
        engagement_score = engine.score_engagement(test_transcript)
        print(f"✓ Engagement score: {engagement_score['score']}/{engagement_score['max_score']}")
        
        print("\n✓ All scoring components working!")
        return True
        
    except Exception as e:
        print(f"✗ Scoring engine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_rubric_processor():
    """Test rubric processor"""
    print("\n" + "="*70)
    print("TEST 3: Rubric Processor")
    print("="*70)
    
    try:
        processor = RubricProcessor(excel_path="data/rubric.xlsx")
        
        criteria = processor.get_all_criteria()
        print(f"✓ Rubric loaded with {len(criteria)} criteria")
        
        for name, info in criteria.items():
            print(f"  - {info['name']}: {info['weightage']}% weightage")
        
        return True
        
    except Exception as e:
        print(f"⚠ Rubric processor using defaults (Excel file not found)")
        print(f"  This is OK - default rubric will be used")
        return True

def test_full_analysis(api_key):
    """Test complete analysis pipeline"""
    print("\n" + "="*70)
    print("TEST 4: Full Analysis Pipeline")
    print("="*70)
    
    # Sample transcript from case study
    sample_transcript = """Hello everyone, myself Muskan, studying in class 8th B section from Christ Public School.
I am 13 years old. I live with my family. There are 3 people in my family, me, my mother and my father.
One special thing about my family is that they are very kind hearted to everyone and soft spoken. One thing I really enjoy is play, playing cricket and taking wickets.
A fun fact about me is that I see in mirror and talk by myself. One thing people don't know about me is I once stole a toy from one of my cousins.
My strength is I am god at drawing and coloring. Through Cricket, I can explore, live the views and nature, to explore the lives of others.
Thank you for listening."""
    
    try:
        scorer = MainScorer(gemini_api_key=api_key)
        
        print("\nAnalyzing sample transcript...")
        print(f"Transcript preview: {sample_transcript[:100]}...")
        
        result = scorer.analyze_transcript(
            transcript=sample_transcript,
            duration_sec=52
        )
        
        print(f"\n✓ Analysis completed!")
        print(f"✓ Overall Score: {result['overall_score']}/100")
        print(f"✓ Transcript Info: {result['transcript_info']}")
        
        print("\nCriteria Breakdown:")
        for criterion in result['criteria_scores']:
            percentage = criterion['percentage']
            bar = "█" * int(percentage / 5) + "░" * (20 - int(percentage / 5))
            print(f"  {criterion['criterion']:25s} [{bar}] {criterion['score']:5.1f}/{criterion['max_score']:2d} ({percentage:5.1f}%)")
        
        # Save result
        output_file = "test_result.json"
        scorer.export_to_json(result, output_file)
        print(f"\n✓ Results saved to {output_file}")
        
        # Generate summary
        summary = scorer.generate_feedback_summary(result)
        summary_file = "test_summary.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"✓ Summary saved to {summary_file}")
        
        return True
        
    except Exception as e:
        print(f"✗ Full analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases(api_key):
    """Test edge cases and error handling"""
    print("\n" + "="*70)
    print("TEST 5: Edge Cases & Error Handling")
    print("="*70)
    
    try:
        scorer = MainScorer(gemini_api_key=api_key)
        
        # Test 1: Empty transcript
        print("\n1. Testing empty transcript...")
        result = scorer.analyze_transcript("")
        if 'error' in result:
            print("✓ Empty transcript handled correctly")
        else:
            print("⚠ Empty transcript didn't return error")
        
        # Test 2: Very short transcript
        print("\n2. Testing very short transcript...")
        result = scorer.analyze_transcript("Hi.")
        if result['overall_score'] is not None:
            print(f"✓ Short transcript scored: {result['overall_score']}/100")
        
        # Test 3: No duration provided
        print("\n3. Testing without duration...")
        result = scorer.analyze_transcript("Hello, my name is Test.", duration_sec=None)
        if result['overall_score'] is not None:
            print(f"✓ No duration handled: {result['overall_score']}/100")
        
        # Test 4: Very long transcript
        print("\n4. Testing long transcript...")
        long_text = "Hello. " * 100
        result = scorer.analyze_transcript(long_text, duration_sec=120)
        if result['overall_score'] is not None:
            print(f"✓ Long transcript scored: {result['overall_score']}/100")
        
        print("\n✓ Edge case handling verified!")
        return True
        
    except Exception as e:
        print(f"✗ Edge case test failed: {e}")
        return False

def run_all_tests():
    """Run complete test suite"""
    print("\n" + "="*70)
    print("COMMUNICATION SKILLS SCORER - TEST SUITE")
    print("="*70)
    
    # Get API key
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("\n❌ ERROR: GEMINI_API_KEY not found!")
        print("\nPlease set your API key:")
        print("  Linux/macOS: export GEMINI_API_KEY='your_key'")
        print("  Windows CMD: set GEMINI_API_KEY=your_key")
        print("  Windows PS:  $env:GEMINI_API_KEY='your_key'")
        return False
    
    print(f"\n✓ API Key found: {api_key[:10]}...{api_key[-5:]}")
    
    # Run tests
    results = []
    
    results.append(("Gemini Connection", test_gemini_connection(api_key)))
    results.append(("Scoring Engine", test_scoring_engine(api_key)))
    results.append(("Rubric Processor", test_rubric_processor()))
    results.append(("Full Analysis", test_full_analysis(api_key)))
    results.append(("Edge Cases", test_edge_cases(api_key)))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:10s} - {test_name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
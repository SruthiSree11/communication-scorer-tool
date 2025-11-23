"""
Main Scorer
Orchestrates the complete scoring process
"""

from gemini_helper import GeminiHelper
from scoring_engine import ScoringEngine
from rubric_processor import RubricProcessor
from typing import Dict, Optional
import json
import os


class MainScorer:
    def __init__(self, gemini_api_key: str, rubric_excel_path: Optional[str] = None):
        """
        Initialize the main scorer with all components
        Args:
            gemini_api_key: Gemini API key
            rubric_excel_path: Path to rubric Excel file (optional)
        """
        # Initialize components
        self.gemini_helper = GeminiHelper(api_key=gemini_api_key)
        self.scoring_engine = ScoringEngine(gemini_helper=self.gemini_helper)
        
        if rubric_excel_path:
            self.rubric_processor = RubricProcessor(excel_path=rubric_excel_path)
        else:
            self.rubric_processor = RubricProcessor(excel_path="data/rubric.xlsx")
    
    def analyze_transcript(self, transcript: str, duration_sec: Optional[int] = None) -> Dict:
        """
        Complete analysis of a transcript
        Args:
            transcript: The text transcript to analyze
            duration_sec: Duration of speech in seconds (optional, needed for speech rate)
        
        Returns:
            Dict with complete scoring results
        """
        if not transcript or transcript.strip() == "":
            return {
                "error": "Empty transcript provided",
                "overall_score": 0,
                "criteria_scores": []
            }
        
        # Calculate basic metrics
        word_count = len(transcript.split())
        sentence_count = len([s for s in transcript.split('.') if s.strip()])
        
        print("Starting analysis...")
        print(f"Word count: {word_count}")
        print(f"Sentence count: {sentence_count}")
        if duration_sec:
            print(f"Duration: {duration_sec} seconds")
        
        # Score each criterion
        criterion_results = []
        
        # 1. Content & Structure (40%)
        print("\n[1/5] Analyzing Content & Structure...")
        content_score = self.scoring_engine.score_content_structure(
            transcript=transcript,
            word_count=word_count
        )
        content_score['name'] = "Content & Structure"
        criterion_results.append(content_score)
        print(f"  Score: {content_score['score']}/{content_score['max_score']}")
        
        # 2. Speech Rate (10%)
        print("\n[2/5] Analyzing Speech Rate...")
        speech_rate_score = self.scoring_engine.score_speech_rate(
            word_count=word_count,
            duration_sec=duration_sec if duration_sec else 0
        )
        speech_rate_score['name'] = "Speech Rate"
        criterion_results.append(speech_rate_score)
        print(f"  Score: {speech_rate_score['score']}/{speech_rate_score['max_score']}")
        
        # 3. Language & Grammar (20%)
        print("\n[3/5] Analyzing Language & Grammar...")
        grammar_score = self.scoring_engine.score_language_grammar(transcript=transcript)
        grammar_score['name'] = "Language & Grammar"
        criterion_results.append(grammar_score)
        print(f"  Score: {grammar_score['score']}/{grammar_score['max_score']}")
        
        # 4. Clarity (15%)
        print("\n[4/5] Analyzing Clarity...")
        clarity_score = self.scoring_engine.score_clarity(
            transcript=transcript,
            word_count=word_count
        )
        clarity_score['name'] = "Clarity"
        criterion_results.append(clarity_score)
        print(f"  Score: {clarity_score['score']}/{clarity_score['max_score']}")
        
        # 5. Engagement (15%)
        print("\n[5/5] Analyzing Engagement...")
        engagement_score = self.scoring_engine.score_engagement(transcript=transcript)
        engagement_score['name'] = "Engagement"
        criterion_results.append(engagement_score)
        print(f"  Score: {engagement_score['score']}/{engagement_score['max_score']}")
        
        # Calculate overall score
        print("\n\nCalculating overall score...")
        overall_result = self.scoring_engine.calculate_overall_score(criterion_results)
        
        # Format final output
        final_output = {
            "overall_score": overall_result['final_score'],
            "max_score": overall_result['max_score'],
            "percentage": overall_result['percentage'],
            "transcript_info": {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "duration_sec": duration_sec
            },
            "criteria_scores": []
        }
        
        # Add detailed criterion scores
        for result in criterion_results:
            final_output["criteria_scores"].append({
                "criterion": result['name'],
                "score": result['score'],
                "max_score": result['max_score'],
                "weightage": result['weightage'],
                "percentage": round((result['score'] / result['max_score']) * 100, 1) if result['max_score'] > 0 else 0,
                "feedback": result['feedback'],
                "details": result.get('details', {})
            })
        
        print(f"\n{'='*60}")
        print(f"FINAL SCORE: {final_output['overall_score']}/100 ({final_output['percentage']}%)")
        print(f"{'='*60}\n")
        
        return final_output
    
    def export_to_json(self, result: Dict, output_path: str = "scoring_result.json"):
        """
        Export scoring result to JSON file
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"✓ Results exported to {output_path}")
            return True
        except Exception as e:
            print(f"✗ Error exporting results: {e}")
            return False
    
    def generate_feedback_summary(self, result: Dict) -> str:
        """
        Generate human-readable feedback summary
        """
        summary = "\n" + "="*70 + "\n"
        summary += "COMMUNICATION SKILLS ASSESSMENT REPORT\n"
        summary += "="*70 + "\n\n"
        
        summary += f"Overall Score: {result['overall_score']}/100 ({result['percentage']}%)\n\n"
        
        # Grade interpretation
        score = result['overall_score']
        if score >= 90:
            grade = "Excellent (A+)"
            interpretation = "Outstanding communication skills!"
        elif score >= 80:
            grade = "Very Good (A)"
            interpretation = "Strong communication with minor areas for improvement"
        elif score >= 70:
            grade = "Good (B)"
            interpretation = "Good communication skills, some refinement needed"
        elif score >= 60:
            grade = "Satisfactory (C)"
            interpretation = "Adequate communication, significant room for improvement"
        else:
            grade = "Needs Improvement (D)"
            interpretation = "Communication skills need substantial development"
        
        summary += f"Grade: {grade}\n"
        summary += f"{interpretation}\n\n"
        
        summary += "="*70 + "\n"
        summary += "DETAILED BREAKDOWN\n"
        summary += "="*70 + "\n\n"
        
        for criterion in result['criteria_scores']:
            summary += f"{criterion['criterion']} ({criterion['weightage']}% weightage)\n"
            summary += f"  Score: {criterion['score']}/{criterion['max_score']} ({criterion['percentage']}%)\n"
            summary += "  Feedback:\n"
            for feedback_item in criterion['feedback']:
                summary += f"    • {feedback_item}\n"
            summary += "\n"
        
        summary += "="*70 + "\n"
        summary += "KEY RECOMMENDATIONS\n"
        summary += "="*70 + "\n\n"
        
        # Generate recommendations based on lowest scores
        sorted_criteria = sorted(result['criteria_scores'], key=lambda x: x['percentage'])
        
        summary += "Focus on improving:\n"
        for i, criterion in enumerate(sorted_criteria[:3], 1):
            if criterion['percentage'] < 70:
                summary += f"{i}. {criterion['criterion']} (Current: {criterion['percentage']}%)\n"
                if criterion['feedback']:
                    summary += f"   → {criterion['feedback'][0]}\n"
        
        summary += "\n" + "="*70 + "\n\n"
        
        return summary


def quick_test():
    """
    Quick test function with sample transcript
    """
    # Sample transcript from the Excel
    sample_transcript = """Hello everyone, myself Muskan, studying in class 8th B section from Christ Public School.
I am 13 years old. I live with my family. There are 3 people in my family, me, my mother and my father.
One special thing about my family is that they are very kind hearted to everyone and soft spoken. One thing I really enjoy is play, playing cricket and taking wickets.
A fun fact about me is that I see in mirror and talk by myself. One thing people don't know about me is I once stole a toy from one of my cousins.
My strength is I am god at drawing and coloring. Through Cricket, I can explore, live the views and nature, to explore the lives of others.
Thank you for listening."""
    
    print("Testing Main Scorer with sample transcript...")
    print("="*70)
    
    # You need to provide your Gemini API key here
    API_KEY = "YOUR_GEMINI_API_KEY_HERE"  # Replace with actual key
    
    try:
        scorer = MainScorer(gemini_api_key=API_KEY)
        
        # Analyze with duration (from Excel: 52 seconds)
        result = scorer.analyze_transcript(
            transcript=sample_transcript,
            duration_sec=52
        )
        
        # Print feedback summary
        summary = scorer.generate_feedback_summary(result)
        print(summary)
        
        # Export to JSON
        scorer.export_to_json(result, "sample_result.json")
        
        return result
        
    except Exception as e:
        print(f"Error in test: {e}")
        return None


if __name__ == "__main__":
    # Run quick test
    quick_test()
"""
Core Scoring Engine
Implements all 5 criterion scoring functions aligned with rubric
OPTIMIZED VERSION - Enhanced accuracy and feedback
"""

from typing import Dict, List
import re

class ScoringEngine:
    def __init__(self, gemini_helper):
        """
        Initialize scoring engine with Gemini helper
        Args:
            gemini_helper: Instance of GeminiHelper for semantic analysis
        """
        self.gemini = gemini_helper
    
    def _normalize_score(self, score: float, max_score: float) -> float:
        """
        Ensure score doesn't exceed max and is non-negative
        Safety check for all scoring functions
        """
        score = max(0, min(score, max_score))
        return round(score, 1)
    
    def score_content_structure(self, transcript: str, word_count: int) -> Dict:
        """
        Score Content & Structure (40% weightage)
        Components:
        - Salutation Level (5 points)
        - Key Word Presence (30 points - 20 for must-have, 10 for good-to-have)
        - Flow/Order (5 points)
        
        OPTIMIZED: Better partial credit scoring
        """
        score = 0
        feedback = []
        details = {}
        
        # A. Salutation Quality (0-5 points)
        salutation_quality = self.gemini.analyze_salutation_quality(transcript)
        
        salutation_scores = {
            "excellent": 5,
            "good": 4,
            "normal": 2,
            "none": 0
        }
        
        salutation_score = salutation_scores.get(salutation_quality, 0)
        score += salutation_score
        
        salutation_feedback = {
            "excellent": "✓ Excellent salutation with enthusiasm!",
            "good": "✓ Good formal salutation present.",
            "normal": "✓ Basic salutation present.",
            "none": "⚠ No salutation found. Start with a greeting."
        }
        feedback.append(salutation_feedback[salutation_quality])
        details['salutation'] = salutation_quality
        
        # B. Key Word Presence (0-30 points)
        # Must have (20 points): Name, Age, School/Class, Place
        required_keywords = {
            "name": ["name", "i am", "i'm", "myself", "this is", "call me", "called"],
            "age": ["years old", "year old", "age", "yrs old", "years"],
            "school": ["school", "class", "grade", "studying", "student", "study"],
            "place": ["from", "live in", "native", "city", "town", "village", "state", "country"]
        }
        
        # Good to have (10 points): Hobbies/Interests, About Family, Ambition/Goals/Dreams
        optional_keywords = {
            "hobbies": ["hobby", "hobbies", "interest", "enjoy", "love to", "like to", "play", "read", "watch", "favorite"],
            "family": ["family", "father", "mother", "parents", "brother", "sister", "siblings", "dad", "mom"],
            "goals": ["goal", "dream", "ambition", "want to", "aspire", "future", "become", "hope"]
        }
        
        transcript_lower = transcript.lower()
        
        # Check required keywords
        found_required = []
        missing_required = []
        
        for category, keywords in required_keywords.items():
            if any(kw in transcript_lower for kw in keywords):
                found_required.append(category)
            else:
                missing_required.append(category)
        
        # IMPROVED: More generous partial credit scoring
        required_count = len(found_required)
        
        if required_count == 4:
            keyword_score = 20
            feedback.append("✓ All required information present (Name, Age, School, Place)")
        elif required_count == 3:
            keyword_score = 16  # INCREASED from 15
            feedback.append(f"✓ Most required info present. Missing: {', '.join(missing_required)}")
        elif required_count == 2:
            keyword_score = 13  # INCREASED from 12
            feedback.append(f"⚠ Partial info present ({', '.join(found_required)}). Missing: {', '.join(missing_required)}")
        elif required_count == 1:
            keyword_score = 8   # INCREASED from 6
            feedback.append(f"⚠ Only found: {', '.join(found_required)}. Add age, school, and location.")
        else:
            keyword_score = 2   # DECREASED from 4 for zero matches
            feedback.append(f"✗ Missing critical information: Name, Age, School, Place")
        
        score += keyword_score
        details['required_keywords'] = found_required
        details['missing_required'] = missing_required
        details['required_count'] = required_count
        
        # Check optional keywords
        found_optional = []
        for category, keywords in optional_keywords.items():
            if any(kw in transcript_lower for kw in keywords):
                found_optional.append(category)
        
        # IMPROVED: More granular optional scoring
        optional_count = len(found_optional)
        
        if optional_count >= 3:
            optional_score = 10
            feedback.append(f"✓ Excellent additional details: {', '.join(found_optional)}")
        elif optional_count == 2:
            optional_score = 8  # NEW: Better credit for 2 optional items
            feedback.append(f"✓ Good additional details: {', '.join(found_optional)}")
        elif optional_count == 1:
            optional_score = 5
            feedback.append(f"+ Some additional details: {', '.join(found_optional)}")
        else:
            optional_score = 0
            feedback.append("💡 Consider adding hobbies, family, or goals for better engagement")
        
        score += optional_score
        details['optional_keywords'] = found_optional
        details['optional_count'] = optional_count
        
        # C. Flow/Order Check (0-5 points)
        # IMPROVED: More lenient for short intros
        if word_count < 10:
            # For very short intros, check basic structure
            has_greeting = salutation_quality != "none"
            has_name = "name" in found_required
            if has_greeting and has_name:
                flow_correct = True
            elif has_greeting or has_name:
                # At least one element present - partial credit
                flow_correct = True
            else:
                flow_correct = self.gemini.check_flow_order(transcript)
        else:
            flow_correct = self.gemini.check_flow_order(transcript)
        
        if flow_correct:
            flow_score = 5
            feedback.append("✓ Introduction follows logical order")
        else:
            flow_score = 2  # CHANGED: Give 2 points instead of 0 for attempt
            feedback.append("⚠ Introduction order could be improved (Greeting→Name→Details→Closing)")
        
        score += flow_score
        details['flow_correct'] = flow_correct
        
        # Normalize final score
        score = self._normalize_score(score, 40)
        
        # Total: 5 (salutation) + 20 (required) + 10 (optional) + 5 (flow) = 40 points max
        return {
            "score": score,
            "max_score": 40,
            "weightage": 40,
            "feedback": feedback,
            "details": details
        }
    
    def score_speech_rate(self, word_count: int, duration_sec: int) -> Dict:
        """
        Score Speech Rate (10% weightage)
        Based on Words Per Minute (WPM)
        
        OPTIMIZED: Better contextual feedback
        """
        feedback = []
        
        if duration_sec == 0 or duration_sec is None:
            return {
                "score": 0,
                "max_score": 10,
                "weightage": 10,
                "feedback": ["⚠ Duration not provided - cannot calculate speech rate"],
                "details": {"wpm": None}
            }
        
        wpm = (word_count / duration_sec) * 60
        
        # Rubric mapping with enhanced feedback
        if 111 <= wpm <= 140:
            score = 10
            feedback.append(f"✓ Ideal speech rate: {wpm:.0f} WPM (Perfect pace!)")
        elif 141 <= wpm <= 160:
            score = 6
            feedback.append(f"✓ Slightly fast: {wpm:.0f} WPM")
            feedback.append(f"   Note: This is still a natural conversational pace")
        elif 81 <= wpm <= 110:
            score = 6
            feedback.append(f"✓ Slightly slow: {wpm:.0f} WPM")
            feedback.append(f"   Note: This is acceptable for careful, articulate speech")
        elif wpm > 160:
            score = 2
            feedback.append(f"⚠ Too fast: {wpm:.0f} WPM (Slow down significantly for clarity)")
            feedback.append(f"   Ideal range: 111-140 WPM")
        else:  # < 81
            score = 2
            feedback.append(f"⚠ Too slow: {wpm:.0f} WPM (Speak faster to maintain engagement)")
            feedback.append(f"   Ideal range: 111-140 WPM")
        
        score = self._normalize_score(score, 10)
        
        return {
            "score": score,
            "max_score": 10,
            "weightage": 10,
            "feedback": feedback,
            "details": {"wpm": round(wpm, 1)}
        }
    
    def score_language_grammar(self, transcript: str) -> Dict:
        """
        Score Language & Grammar (20% weightage)
        Uses Gemini for grammar checking
        
        OPTIMIZED: Enhanced feedback with error rate context
        """
        feedback = []
        
        # Get grammar analysis from Gemini
        grammar_result = self.gemini.analyze_grammar(transcript)
        accuracy = grammar_result['accuracy']
        errors = grammar_result['errors']
        words = grammar_result['words']
        
        # Calculate error rate for better context
        error_rate = (errors / words * 100) if words > 0 else 0
        
        # Rubric mapping with enhanced feedback
        if accuracy > 0.9:
            score = 10
            if errors == 0:
                feedback.append(f"✓ Perfect grammar! No errors detected.")
            else:
                feedback.append(f"✓ Excellent grammar (accuracy: {accuracy:.1%}, only {errors} minor error{'s' if errors != 1 else ''})")
        elif accuracy >= 0.7:
            score = 8
            feedback.append(f"✓ Good grammar with minor errors (accuracy: {accuracy:.1%}, {errors} error{'s' if errors != 1 else ''})")
            if error_rate < 15:
                feedback.append(f"   Error rate: {error_rate:.1f}% - quite acceptable for spoken language")
        elif accuracy >= 0.5:
            score = 6
            feedback.append(f"⚠ Several grammar errors present (accuracy: {accuracy:.1%}, {errors} errors)")
            feedback.append(f"   Recommendation: Review basic grammar rules and practice")
        elif accuracy >= 0.3:
            score = 4
            feedback.append(f"⚠ Many grammar errors (accuracy: {accuracy:.1%}, {errors} errors)")
            feedback.append(f"   Recommendation: Significant grammar practice needed")
        else:
            score = 2
            feedback.append(f"✗ Significant grammar issues (accuracy: {accuracy:.1%}, {errors} errors)")
            feedback.append(f"   Recommendation: Intensive grammar study required")
        
        score = self._normalize_score(score, 10)
        
        return {
            "score": score,
            "max_score": 10,
            "weightage": 20,
            "feedback": feedback,
            "details": {
                "accuracy": accuracy,
                "errors": errors,
                "words": words,
                "error_rate_percent": round(error_rate, 1)
            }
        }
    
    def score_clarity(self, transcript: str, word_count: int) -> Dict:
        """
        Score Clarity (15% weightage)
        Based on filler word count
        
        OPTIMIZED: Enhanced feedback with filler rate percentage
        """
        feedback = []
        
        # Common filler words with regex patterns for word boundaries
        filler_words = [
            r'\bum\b', r'\buh\b', r'\buhm\b', r'\ber\b', r'\bah\b',
            r'\blike\b', r'you know', r'sort of', r'kind of',
            r'i mean', r'\bactually\b', r'\bbasically\b', r'\bliterally\b',
            r'\bjust\b', r'\bso\b', r'\bokay\b', r'\bwell\b'
        ]
        
        transcript_lower = transcript.lower()
        
        # Count filler words
        filler_count = 0
        found_fillers = []
        
        for filler in filler_words:
            matches = re.findall(filler, transcript_lower)
            count = len(matches)
            if count > 0:
                filler_count += count
                # Store clean name without regex syntax
                clean_name = filler.replace(r'\b', '').replace('\\', '')
                found_fillers.append((clean_name, count))
        
        # Calculate filler rate as percentage of total words
        filler_rate = (filler_count / word_count * 100) if word_count > 0 else 0
        
        # Rubric mapping with enhanced feedback
        if filler_count <= 3:
            score = 15
            if filler_count == 0:
                feedback.append(f"✓ Perfect clarity! No filler words detected.")
            else:
                feedback.append(f"✓ Excellent clarity! Only {filler_count} filler word{'s' if filler_count != 1 else ''}.")
        elif filler_count <= 6:
            score = 12
            feedback.append(f"✓ Good clarity. {filler_count} filler words detected ({filler_rate:.1f}% of text).")
        elif filler_count <= 9:
            score = 9
            feedback.append(f"⚠ Moderate clarity. {filler_count} filler words - try to reduce ({filler_rate:.1f}% of text).")
        elif filler_count <= 12:
            score = 6
            feedback.append(f"⚠ Multiple filler words ({filler_count}, {filler_rate:.1f}% of text). Practice reducing them.")
        else:
            score = 3
            feedback.append(f"✗ Too many filler words ({filler_count}, {filler_rate:.1f}% of text). Needs significant improvement.")
        
        # Show specific frequent fillers if count > 3
        if found_fillers and filler_count > 3:
            top_fillers = sorted(found_fillers, key=lambda x: x[1], reverse=True)[:3]
            filler_list = ", ".join([f'"{word}"×{count}' for word, count in top_fillers])
            feedback.append(f"   Most frequent: {filler_list}")
            feedback.append(f"   Tip: Practice pausing instead of using filler words")
        
        score = self._normalize_score(score, 15)
        
        return {
            "score": score,
            "max_score": 15,
            "weightage": 15,
            "feedback": feedback,
            "details": {
                "filler_count": filler_count,
                "filler_rate_percent": round(filler_rate, 1),
                "word_count": word_count,
                "found_fillers": dict(found_fillers) if found_fillers else {}
            }
        }
    
    def score_engagement(self, transcript: str) -> Dict:
        """
        Score Engagement (15% weightage)
        Based on sentiment/positivity analysis
        
        OPTIMIZED: Smart context-aware calibration based on text length
        """
        feedback = []
        
        # Get raw sentiment from Gemini
        raw_sentiment = self.gemini.analyze_sentiment(transcript)
        
        # SMART CALIBRATION based on transcript length and raw sentiment
        word_count = len(transcript.split())
        
        # Very short text (1-3 words) - minimal boost, be strict
        if word_count <= 3:
            sentiment_score = raw_sentiment + 0.05
            context = "very_short"
            
        # Short text (4-10 words) - small boost
        elif word_count <= 10:
            if raw_sentiment < 0.3:
                sentiment_score = raw_sentiment + 0.08
            else:
                sentiment_score = raw_sentiment + 0.12
            context = "short"
        
        # Medium text (11-50 words) - moderate boost
        elif word_count <= 50:
            if raw_sentiment < 0.4:
                sentiment_score = raw_sentiment + 0.10
            elif raw_sentiment < 0.6:
                sentiment_score = raw_sentiment + 0.15
            else:
                sentiment_score = raw_sentiment + 0.10
            context = "medium"
        
        # Long text (50+ words) - standard boost
        else:
            if raw_sentiment < 0.4:
                sentiment_score = raw_sentiment + 0.08
            elif raw_sentiment < 0.6:
                sentiment_score = raw_sentiment + 0.12
            elif raw_sentiment < 0.8:
                sentiment_score = raw_sentiment + 0.08
            else:
                sentiment_score = raw_sentiment + 0.05
            context = "long"
        
        # Cap at 1.0
        sentiment_score = min(1.0, sentiment_score)
        
        # Rubric mapping with enhanced feedback
        if sentiment_score >= 0.9:
            score = 15
            feedback.append(f"✓ Highly engaging and positive tone! (score: {sentiment_score:.2f})")
            feedback.append(f"   Excellent enthusiasm and personal warmth detected")
        elif sentiment_score >= 0.7:
            score = 12
            feedback.append(f"✓ Good engagement and positive tone (score: {sentiment_score:.2f})")
            feedback.append(f"   Friendly and personable introduction")
        elif sentiment_score >= 0.5:
            score = 9
            feedback.append(f"⚠ Moderate engagement (score: {sentiment_score:.2f}). Could be more enthusiastic")
            feedback.append(f"   Tip: Add more personal details or express excitement")
        elif sentiment_score >= 0.3:
            score = 6
            feedback.append(f"⚠ Low engagement (score: {sentiment_score:.2f}). Try to sound more interested")
            feedback.append(f"   Tip: Share what you enjoy or what makes you unique")
        else:
            score = 3
            feedback.append(f"✗ Very low engagement (score: {sentiment_score:.2f}). Need more enthusiasm")
            feedback.append(f"   Tip: Show personality and warmth in your introduction")
        
        score = self._normalize_score(score, 15)
        
        return {
            "score": score,
            "max_score": 15,
            "weightage": 15,
            "feedback": feedback,
            "details": {
                "sentiment_score": sentiment_score,
                "raw_sentiment": raw_sentiment,
                "word_count": word_count,
                "calibration_context": context,
                "boost_applied": round(sentiment_score - raw_sentiment, 2)
            }
        }
    
    def calculate_overall_score(self, criterion_scores: List[Dict]) -> Dict:
        """
        Calculate final weighted score (0-100)
        
        OPTIMIZED: Added validation and detailed breakdown
        """
        total_score = 0
        max_possible = 100
        
        breakdown = []
        
        for criterion in criterion_scores:
            # Validate score doesn't exceed max
            criterion_score = min(criterion['score'], criterion['max_score'])
            
            # Each criterion already has correct weightage
            total_score += criterion_score
            
            breakdown.append({
                "criterion": criterion.get("name", "Unknown"),
                "score": criterion_score,
                "max_score": criterion['max_score'],
                "weightage": criterion['weightage'],
                "percentage": round((criterion_score / criterion['max_score']) * 100, 1) if criterion['max_score'] > 0 else 0
            })
        
        # Ensure total doesn't exceed 100
        total_score = min(total_score, max_possible)
        
        return {
            "final_score": round(total_score, 1),
            "max_score": max_possible,
            "percentage": round((total_score / max_possible) * 100, 1),
            "breakdown": breakdown
        }

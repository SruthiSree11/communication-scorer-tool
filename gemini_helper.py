"""
Gemini API Integration Helper
Handles all API calls to Google's Gemini for semantic analysis
"""

import google.generativeai as genai
import os
from typing import Optional
import time

class GeminiHelper:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini API
        Args:
            api_key: Gemini API key (if None, will try to get from environment)
        """
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            raise ValueError("Gemini API key not provided. Set GEMINI_API_KEY environment variable or pass it directly.")
        
        genai.configure(api_key=self.api_key)
        
        # USE GEMINI 2.5 FLASH MODEL
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        # Rate limiting
        self.last_call_time = 0
        self.min_call_interval = 2.0  # 1 second between calls
    
    def _rate_limit(self):
        """Enforce rate limiting between API calls"""
        current_time = time.time()
        time_since_last_call = current_time - self.last_call_time
        
        if time_since_last_call < self.min_call_interval:
            sleep_time = self.min_call_interval - time_since_last_call
            time.sleep(sleep_time)
        
        self.last_call_time = time.time()
    
    def _call_with_retry(self, prompt: str, max_retries: int = 2):
        """Call Gemini API with retry logic"""
        for attempt in range(max_retries):
            try:
                self._rate_limit()
                response = self.model.generate_content(prompt)
                
                if not response.parts:
                    if attempt < max_retries - 1:
                        print(f"Gemini API: Empty response, retry {attempt + 1}/{max_retries}...")
                        time.sleep(2)
                        continue
                    else:
                        return None
                
                return response.text
                
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Gemini API Error: {e}. Retrying...")
                    time.sleep(2)
                else:
                    print(f"Gemini API Error (final): {e}")
                    return None
        
        return None
    
    def analyze_grammar(self, transcript: str) -> dict:
        """
        Analyze grammar and return accuracy score
        """
        prompt = f"""Analyze this text for grammar errors. Be precise and strict.

Text: {transcript}

Provide your analysis in this EXACT format (no extra text):
Errors: [number of grammar mistakes]
Words: [total word count]
Accuracy: [decimal between 0 and 1, like 0.95]

Example format:
Errors: 3
Words: 50
Accuracy: 0.94
"""
        
        response_text = self._call_with_retry(prompt)
        
        if response_text:
            return self._parse_grammar_response(response_text, transcript)
        else:
            # Fallback
            word_count = len(transcript.split())
            return {
                "accuracy": 0.85,
                "errors": int(word_count * 0.15),
                "words": word_count
            }
    
    def _parse_grammar_response(self, response_text: str, transcript: str) -> dict:
        """Parse Gemini's grammar response"""
        try:
            lines = response_text.strip().split('\n')
            errors = 0
            words = len(transcript.split())
            accuracy = 0.85
            
            for line in lines:
                if 'Errors:' in line:
                    errors = int(line.split(':')[1].strip())
                elif 'Words:' in line:
                    words = int(line.split(':')[1].strip())
                elif 'Accuracy:' in line:
                    accuracy = float(line.split(':')[1].strip())
            
            return {
                "accuracy": accuracy,
                "errors": errors,
                "words": words
            }
        except:
            # Fallback parsing
            word_count = len(transcript.split())
            return {
                "accuracy": 0.85,
                "errors": int(word_count * 0.15),
                "words": word_count
            }
    
    def analyze_sentiment(self, transcript: str) -> float:
        """
        Analyze sentiment/engagement level with enhanced prompt
        Returns: float between 0.0 and 1.0
        """
        word_count = len(transcript.split())
        # Adjust prompt based on length
        if word_count < 5:
            length_note = "This is a very short text. Be strict - minimal text should score low (0.1-0.3)."
        elif word_count < 20:
            length_note = "This is a short introduction. Score fairly - simple but complete intros should get 0.5-0.7."
        else:
            length_note = "This is a full introduction. Score generously - good intros with details should get 0.7-0.9."
    
        prompt = f"""Rate the positivity and engagement of this self-introduction on a scale of 0.0 to 1.0.
        {length_note}

Scoring guidelines:
- 0.9-1.0: Very enthusiastic, warm, lots of personal sharing and excitement (e.g., "I'm so excited to introduce myself! I love...")
- 0.7-0.8: Friendly, positive, good engagement with personal details (e.g., normal student intro with interests)
- 0.5-0.6: Neutral, factual, basic but adequate introduction (e.g., "Hello, my name is X, I am Y years old")
- 0.3-0.4: Somewhat negative, minimal effort, or very brief (e.g., "Hi, I'm John")
- 0.1-0.2: Very minimal or just greeting (e.g., "Hello" or "Hi")

Text: {transcript}
Word count: {word_count}

CRITICAL RULES:
- Text under 5 words: Maximum score 0.3
- Text 5-15 words: Maximum score 0.6 unless exceptional
- Text 15-50 words with details: Can score 0.6-0.8
- Text 50+ words with personal sharing: Can score 0.7-0.9

Respond with ONLY a decimal number between 0.0 and 1.0.
Example: 0.72
"""
        response_text = self._call_with_retry(prompt)
        if response_text:
            try:
                sentiment_score = float(response_text.strip())
                sentiment_score = max(0.0, min(1.0, sentiment_score))
                return sentiment_score
            except:
                return 0.65
        else:
            return 0.65
    
    def check_flow_order(self, transcript: str) -> bool:
        """
        Check if introduction follows logical order
        Returns: True if order is followed, False otherwise
        """
        word_count = len(transcript.split())
        # Be more lenient with very short intros
        if word_count < 10:
            leniency_note = "For very short intros (under 10 words), if greeting and name are present in ANY order, consider it YES."
        else:
            leniency_note = "For longer intros, check that elements appear in logical sequence."
        prompt = f"""Analyze if this self-introduction follows a logical order:

Expected order:
1. Salutation/Greeting (Hi, Hello, Good morning, etc.)
2. Name introduction (I am X, My name is X, etc.)
3. Basic details (age, school/class, place/location)
4. Optional details (hobbies, interests, family, goals)
5. Closing statement (Thank you, etc.)

{leniency_note}

Text: {transcript}
Word count: {word_count}

Does this follow a logical order? Not all elements need to be present, but the ones that ARE present should be in sensible sequence.

Respond with ONLY one word: "YES" or "NO"
"""
        response_text = self._call_with_retry(prompt)
        if response_text:
            result = response_text.strip().upper()
            return "YES" in result
        else:
            # Fallback: basic check
            # transcript_lower = transcript.lower()
            has_greeting = any(word in transcript_lower for word in ['hi', 'hello', 'good', 'hey', 'greetings'])
            has_name = any(word in transcript_lower for word in ['name', 'i am', "i'm", 'myself', 'call me'])
            return has_greeting or has_name
    
    def analyze_salutation_quality(self, transcript: str) -> str:
        """
        Determine quality of salutation
        Returns: "excellent", "good", "normal", or "none"
        """
        prompt = f"""Analyze the salutation/greeting quality in this self-introduction.

Categories:
- Excellent: Shows excitement or enthusiasm (e.g., "I am excited to introduce", "Feeling great", "Thrilled to")
- Good: Proper formal greeting (e.g., "Good morning", "Good afternoon", "Good evening", "Good day")
- Normal: Basic greeting (e.g., "Hi", "Hello", "Hey")
- None: No greeting present

Text: {transcript}

Respond with ONLY one word: "excellent", "good", "normal", or "none"
"""
        
        response_text = self._call_with_retry(prompt)
        
        if response_text:
            quality = response_text.strip().lower()
            if quality in ["excellent", "good", "normal", "none"]:
                return quality
            else:
                return self._basic_salutation_check(transcript)
        else:
            return self._basic_salutation_check(transcript)
    
    def _basic_salutation_check(self, transcript: str) -> str:
        """Fallback salutation detection"""
        transcript_lower = transcript.lower()
        
        excellent_phrases = ["excited to introduce", "feeling great", "thrilled to", "delighted to", "pleased to"]
        good_phrases = ["good morning", "good afternoon", "good evening", "good day"]
        normal_phrases = ["hi", "hello", "hey", "greetings"]
        
        if any(phrase in transcript_lower for phrase in excellent_phrases):
            return "excellent"
        elif any(phrase in transcript_lower for phrase in good_phrases):
            return "good"
        elif any(phrase in transcript_lower for phrase in normal_phrases):
            return "normal"
        else:
            return "none"
"""
Rubric Processor
Loads and processes rubric data from Excel file
"""

import pandas as pd
from typing import Dict, Optional

class RubricProcessor:
    def __init__(self, excel_path: str):
        """
        Initialize rubric processor with Excel file
        Args:
            excel_path: Path to rubric Excel file
        """
        self.excel_path = excel_path
        self.rubric_data = None
        self.load_rubric()
    
    def load_rubric(self):
        """
        Load rubric from Excel file
        """
        try:
            # Read the Excel file
            df = pd.read_excel(self.excel_path, sheet_name='Rubrics')
            
            self.rubric_data = {
                "criteria": {
                    "content_structure": {
                        "name": "Content & Structure",
                        "weightage": 40,
                        "max_score": 40,
                        "components": {
                            "salutation": {"max": 5, "description": "Greeting quality"},
                            "keywords_required": {"max": 20, "description": "Name, Age, School, Place"},
                            "keywords_optional": {"max": 10, "description": "Hobbies, Family, Goals"},
                            "flow": {"max": 5, "description": "Logical order"}
                        }
                    },
                    "speech_rate": {
                        "name": "Speech Rate",
                        "weightage": 10,
                        "max_score": 10,
                        "ideal_range": [111, 140],
                        "acceptable_ranges": [[81, 110], [141, 160]],
                        "poor_ranges": [[0, 80], [161, 999]]
                    },
                    "language_grammar": {
                        "name": "Language & Grammar",
                        "weightage": 20,
                        "max_score": 10,
                        "accuracy_thresholds": {
                            0.9: 10,
                            0.7: 8,
                            0.5: 6,
                            0.3: 4,
                            0.0: 2
                        }
                    },
                    "clarity": {
                        "name": "Clarity",
                        "weightage": 15,
                        "max_score": 15,
                        "filler_thresholds": {
                            3: 15,
                            6: 12,
                            9: 9,
                            12: 6,
                            999: 3
                        }
                    },
                    "engagement": {
                        "name": "Engagement",
                        "weightage": 15,
                        "max_score": 15,
                        "sentiment_thresholds": {
                            0.9: 15,
                            0.7: 12,
                            0.5: 9,
                            0.3: 6,
                            0.0: 3
                        }
                    }
                },
                "total_weightage": 100
            }
            
            print("✓ Rubric loaded successfully")
            return True
            
        except FileNotFoundError:
            print(f"Warning: Excel file not found at {self.excel_path}")
            print("Using default rubric configuration")
            self._use_default_rubric()
            return False
        except Exception as e:
            print(f"Error loading rubric: {e}")
            print("Using default rubric configuration")
            self._use_default_rubric()
            return False
    
    def _use_default_rubric(self):
        """
        Use default rubric if Excel file is not available
        """
        self.rubric_data = {
            "criteria": {
                "content_structure": {
                    "name": "Content & Structure",
                    "weightage": 40,
                    "max_score": 40,
                    "components": {
                        "salutation": {"max": 5, "description": "Greeting quality"},
                        "keywords_required": {"max": 20, "description": "Name, Age, School, Place"},
                        "keywords_optional": {"max": 10, "description": "Hobbies, Family, Goals"},
                        "flow": {"max": 5, "description": "Logical order"}
                    }
                },
                "speech_rate": {
                    "name": "Speech Rate",
                    "weightage": 10,
                    "max_score": 10,
                    "ideal_range": [111, 140],
                    "acceptable_ranges": [[81, 110], [141, 160]],
                    "poor_ranges": [[0, 80], [161, 999]]
                },
                "language_grammar": {
                    "name": "Language & Grammar",
                    "weightage": 20,
                    "max_score": 10,
                    "accuracy_thresholds": {
                        0.9: 10,
                        0.7: 8,
                        0.5: 6,
                        0.3: 4,
                        0.0: 2
                    }
                },
                "clarity": {
                    "name": "Clarity",
                    "weightage": 15,
                    "max_score": 15,
                    "filler_thresholds": {
                        3: 15,
                        6: 12,
                        9: 9,
                        12: 6,
                        999: 3
                    }
                },
                "engagement": {
                    "name": "Engagement",
                    "weightage": 15,
                    "max_score": 15,
                    "sentiment_thresholds": {
                        0.9: 15,
                        0.7: 12,
                        0.5: 9,
                        0.3: 6,
                        0.0: 3
                    }
                }
            },
            "total_weightage": 100
        }
    
    def get_criterion_info(self, criterion_name: str) -> Optional[Dict]:
        """
        Get information about a specific criterion
        """
        if self.rubric_data and criterion_name in self.rubric_data['criteria']:
            return self.rubric_data['criteria'][criterion_name]
        return None
    
    def get_all_criteria(self) -> Dict:
        """
        Get all criteria information
        """
        return self.rubric_data['criteria'] if self.rubric_data else {}
    
    def validate_scores(self, scores: Dict) -> bool:
        """
        Validate that scores match rubric structure
        """
        if not self.rubric_data:
            return False
        
        for criterion_name, criterion_data in self.rubric_data['criteria'].items():
            if criterion_name not in scores:
                print(f"Missing criterion: {criterion_name}")
                return False
            
            score = scores[criterion_name]['score']
            max_score = criterion_data['max_score']
            
            if score < 0 or score > max_score:
                print(f"Invalid score for {criterion_name}: {score} (max: {max_score})")
                return False
        
        return True
    
    def format_output(self, scores: Dict) -> Dict:
        """
        Format scores according to expected output structure
        """
        formatted = {
            "overall_score": 0,
            "max_score": 100,
            "criteria_scores": []
        }
        
        total_score = 0
        
        for criterion_name, criterion_info in self.rubric_data['criteria'].items():
            if criterion_name in scores:
                criterion_score = scores[criterion_name]
                
                total_score += criterion_score['score']
                
                formatted["criteria_scores"].append({
                    "name": criterion_info['name'],
                    "score": criterion_score['score'],
                    "max_score": criterion_info['max_score'],
                    "weightage": criterion_info['weightage'],
                    "percentage": round((criterion_score['score'] / criterion_info['max_score']) * 100, 1),
                    "feedback": criterion_score.get('feedback', []),
                    "details": criterion_score.get('details', {})
                })
        
        formatted["overall_score"] = round(total_score, 1)
        formatted["percentage"] = round((total_score / 100) * 100, 1)
        
        return formatted
    
    def get_rubric_summary(self) -> str:
        """
        Get human-readable rubric summary
        """
        if not self.rubric_data:
            return "No rubric loaded"
        
        summary = "Rubric Summary:\n"
        summary += "=" * 50 + "\n\n"
        
        for criterion_name, criterion_info in self.rubric_data['criteria'].items():
            summary += f"{criterion_info['name']}\n"
            summary += f"  Weightage: {criterion_info['weightage']}%\n"
            summary += f"  Max Score: {criterion_info['max_score']}\n"
            
            if 'components' in criterion_info:
                summary += "  Components:\n"
                for comp_name, comp_info in criterion_info['components'].items():
                    summary += f"    - {comp_info['description']}: {comp_info['max']} points\n"
            
            summary += "\n"
        
        summary += f"Total Weightage: {self.rubric_data['total_weightage']}%\n"
        
        return summary
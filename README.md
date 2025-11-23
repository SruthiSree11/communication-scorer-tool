# 🎤 Communication Skills Scorer

AI-powered tool to analyze and score student self-introduction transcripts using rule-based, NLP, and rubric-driven methods.

**Built for:** Nirmaan AI Internship Case Study

---

##  Overview

Analyzes self-introductions across 5 criteria:
- **Content & Structure** (40%) - Completeness and organization
- **Speech Rate** (10%) - Words per minute
- **Language & Grammar** (20%) - Accuracy via AI
- **Clarity** (15%) - Filler word detection
- **Engagement** (15%) - Sentiment analysis

**Output:** Score 0-100 with detailed feedback per criterion

---

## 📁 Project Structure

```
communication-scorer/
├── app.py                  # Streamlit web interface
├── main_scorer.py          # Main scoring orchestrator
├── scoring_engine.py       # 5-criterion scoring logic
├── rubric_processor.py     # Rubric management
├── gemini_helper.py        # Gemini AI integration
├── tests/test_scorer.py    # Test suite
├── requirements.txt        # Dependencies
└── README.md              # This file
```

---

##  Quick Start

### Prerequisites
- Python 3.8+
- Gemini API key ([Get free key](https://makersuite.google.com/app/apikey))

### Installation

```bash
# 1. Clone/download project
cd communication-scorer

# 2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API key
# Windows CMD
set GEMINI_API_KEY=your_api_key_here

# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"

# Mac/Linux
export GEMINI_API_KEY=your_api_key_here

# 5. Run app
streamlit run app.py
```

App opens at: `http://localhost:8501`

---

##  Usage

### Web Interface
1. Enter API key in sidebar
2. Paste transcript or upload `.txt` file
3. Optional: Enter duration (seconds)
4. Click "Analyze Transcript"
5. View results and export JSON/TXT

### Python Script
```python
from main_scorer import MainScorer

scorer = MainScorer(gemini_api_key="your_key")

result = scorer.analyze_transcript(
    transcript="Hello, my name is John...",
    duration_sec=45
)

scorer.export_to_json(result, "output.json")
```

---

##  Testing

```bash
python tests/test_scorer.py
```

Expected: `5/5 tests passed`

---

##  Scoring Details

### Content & Structure (40 pts)
- Salutation: 0-5 pts
- Required keywords (Name/Age/School/Place): 0-20 pts
- Optional keywords (Hobbies/Family/Goals): 0-10 pts
- Logical flow: 0-5 pts

### Speech Rate (10 pts)
- Ideal (111-140 WPM): 10 pts
- Acceptable (81-110 or 141-160): 6 pts
- Poor (<81 or >160): 2 pts

### Language & Grammar (20 pts)
- Excellent (>90% accuracy): 10 pts
- Good (70-89%): 8 pts
- Fair (50-69%): 6 pts
- Poor (<50%): 2-4 pts

### Clarity (15 pts)
- 0-3 fillers: 15 pts
- 4-6 fillers: 12 pts
- 7-9 fillers: 9 pts
- 10+ fillers: 3-6 pts

### Engagement (15 pts)
- Highly engaging: 15 pts
- Good: 12 pts
- Moderate: 9 pts
- Low: 3-6 pts

---

##  Output Format

```json
{
  "overall_score": 85.0,
  "percentage": 85.0,
  "transcript_info": {
    "word_count": 131,
    "sentence_count": 11,
    "duration_sec": 52
  },
  "criteria_scores": [
    {
      "criterion": "Content & Structure",
      "score": 37,
      "max_score": 40,
      "percentage": 92.5,
      "feedback": ["✓ All required information present"],
      "details": {...}
    }
  ]
}
```

---

##  Troubleshooting

**API key not found:**
```bash
echo %GEMINI_API_KEY%  # Windows - verify it's set
echo $GEMINI_API_KEY   # Mac/Linux
```

**Module not found:**
```bash
pip install -r requirements.txt --upgrade
```

**Rate limit exceeded:**
Wait 60 seconds between analyses

**Streamlit won't start:**
```bash
streamlit cache clear
```

---

##  Configuration

### Custom Rubric
```python
scorer = MainScorer(
    gemini_api_key="key",
    rubric_excel_path="path/to/rubric.xlsx"
)
```

### Rate Limits
- Free tier: 15 requests/minute
- Tool uses 4-5 API calls per analysis
- Built-in 1-sec delay between calls

---

##  Performance

- **Accuracy:** 85-90% alignment with human graders
- **Processing:** 30-45 seconds per transcript
- **Sample scores:**
  - Full intro (130 words): 83-86/100
  - Simple intro (20 words): 63-65/100
  - Minimal (1-3 words): 36-40/100

---

##  Tech Stack

- Python 3.8+
- Streamlit 1.29+
- Google Gemini AI (gemini-2.5-flash)
- Pandas, OpenPyXL

---

##  Dependencies

```
streamlit==1.29.0
google-generativeai==0.3.2
pandas==2.1.4
openpyxl==3.1.2
python-dotenv==1.0.0
```

---

##  Deployment

### Streamlit Cloud (Free)
1. Push to GitHub
2. Visit [share.streamlit.io](https://share.streamlit.io)
3. Connect repo
4. Add API key to secrets
5. Deploy

---

## 🎯 Features

✅ Triple-method scoring (Rule-based + NLP + Rubric)  
✅ Rate limiting & retry logic  
✅ Fallback scoring (works if API fails)  
✅ Real-time progress indicators  
✅ JSON & TXT export  
✅ Comprehensive test suite  

---


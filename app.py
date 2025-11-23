"""
Streamlit Web Application
Main UI for Communication Skills Scorer
"""

import streamlit as st
from main_scorer import MainScorer
import json
import os

# Page configuration
st.set_page_config(
    page_title="Communication Skills Scorer",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .score-box {
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    .excellent {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    .good {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }
    .average {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
    }
    .needs-improvement {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        color: white;
    }
    .score-number {
        font-size: 3rem;
        font-weight: bold;
        margin: 0;
    }
    .score-label {
        font-size: 1.2rem;
        margin-top: 0.5rem;
    }
    .criterion-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .feedback-item {
        padding: 0.5rem;
        margin: 0.3rem 0;
        background-color: white;
        border-radius: 5px;
        border-left: 3px solid #28a745;
    }
    .warning-feedback {
        border-left-color: #ffc107;
    }
    .error-feedback {
        border-left-color: #dc3545;
    }
    </style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'api_key_set' not in st.session_state:
        st.session_state.api_key_set = False
    if 'scorer' not in st.session_state:
        st.session_state.scorer = None
    if 'results' not in st.session_state:
        st.session_state.results = None

def get_grade_info(score):
    """Get grade and color class based on score"""
    if score >= 90:
        return "Excellent (A+)", "excellent", "🌟"
    elif score >= 80:
        return "Very Good (A)", "good", "✨"
    elif score >= 70:
        return "Good (B)", "average", "👍"
    elif score >= 60:
        return "Satisfactory (C)", "average", "👌"
    else:
        return "Needs Improvement (D)", "needs-improvement", "📈"

def render_overall_score(result):
    """Render the overall score section"""
    score = result['overall_score']
    grade, color_class, emoji = get_grade_info(score)
    
    st.markdown(f"""
        <div class="score-box {color_class}">
            <p class="score-number">{score}/100</p>
            <p class="score-label">{emoji} {grade}</p>
        </div>
    """, unsafe_allow_html=True)

def render_criterion_score(criterion):
    """Render individual criterion score card"""
    percentage = criterion['percentage']
    
    # Progress bar color based on percentage
    if percentage >= 80:
        color = "🟢"
    elif percentage >= 60:
        color = "🟡"
    else:
        color = "🔴"
    
    with st.container():
        st.markdown(f"""
            <div class="criterion-card">
                <h4>{criterion['criterion']} {color}</h4>
                <p><strong>Score:</strong> {criterion['score']}/{criterion['max_score']} 
                   ({criterion['percentage']}%) | <strong>Weightage:</strong> {criterion['weightage']}%</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Progress bar
        st.progress(percentage / 100)
        
        # Feedback
        if criterion['feedback']:
            with st.expander("📋 Detailed Feedback", expanded=True):
                for feedback in criterion['feedback']:
                    # Determine feedback type
                    if "✓" in feedback or "Excellent" in feedback or "Good" in feedback:
                        feedback_class = "feedback-item"
                    elif "⚠" in feedback or "could" in feedback.lower():
                        feedback_class = "feedback-item warning-feedback"
                    elif "✗" in feedback or "Missing" in feedback:
                        feedback_class = "feedback-item error-feedback"
                    else:
                        feedback_class = "feedback-item"
                    
                    st.markdown(f'<div class="{feedback_class}">{feedback}</div>', unsafe_allow_html=True)
        
        # Show details if available
        if criterion.get('details'):
            with st.expander("🔍 Technical Details"):
                st.json(criterion['details'])

def main():
    """Main application"""
    initialize_session_state()
    
    # Header
    st.markdown('<p class="main-header">🎤 Communication Skills Scorer</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar for API key and settings
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key Input
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=os.getenv('GEMINI_API_KEY', ''),
            help="Enter your Google Gemini API key. Get one at https://makersuite.google.com/app/apikey"
        )
        
        if api_key:
            try:
                if not st.session_state.api_key_set or st.session_state.scorer is None:
                    st.session_state.scorer = MainScorer(gemini_api_key=api_key)
                    st.session_state.api_key_set = True
                st.success("✓ API Key configured")
            except Exception as e:
                st.error(f"✗ API Key error: {str(e)}")
                st.session_state.api_key_set = False
        
        st.markdown("---")
        
        # About
        st.header("ℹ️ About")
        st.info("""
        This tool analyzes self-introduction transcripts using:
        - **Rule-based** keyword matching
        - **NLP-based** semantic analysis
        - **Rubric-driven** weighted scoring
        
        **Criteria (100 points):**
        - Content & Structure (40%)
        - Speech Rate (10%)
        - Language & Grammar (20%)
        - Clarity (15%)
        - Engagement (15%)
        """)
        
        st.markdown("---")
        st.markdown("**Made for Nirmaan AI Internship**")
    
    # Main content area
    if not st.session_state.api_key_set:
        st.warning("⚠️ Please enter your Gemini API key in the sidebar to begin.")
        st.info("💡 **Tip:** You can also set the `GEMINI_API_KEY` environment variable.")
        return
    
    # Input tabs
    tab1, tab2 = st.tabs(["📝 Text Input", "📁 File Upload"])
    
    transcript = ""
    duration = 0
    
    with tab1:
        st.subheader("Enter Transcript Text")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            transcript = st.text_area(
                "Transcript",
                height=200,
                placeholder="Paste the self-introduction transcript here...",
                help="Enter or paste the text transcript of the student's self-introduction"
            )
        
        with col2:
            duration = st.number_input(
                "Duration (seconds)",
                min_value=0,
                max_value=300,
                value=0,
                help="Optional: Enter speech duration for speech rate analysis"
            )
            
            st.info("💡 Duration is optional but recommended for accurate speech rate scoring")
    
    with tab2:
        st.subheader("Upload Text File")
        uploaded_file = st.file_uploader(
            "Choose a text file",
            type=['txt'],
            help="Upload a .txt file containing the transcript"
        )
        
        if uploaded_file is not None:
            transcript = uploaded_file.read().decode('utf-8')
            st.text_area("Preview", transcript, height=150, disabled=True)
            
            duration = st.number_input(
                "Duration (seconds)",
                min_value=0,
                max_value=300,
                value=0,
                key="file_duration"
            )
    
    # Sample transcript button
    if st.button("📋 Load Sample Transcript"):
        sample_transcript = """Hello everyone, myself Muskan, studying in class 8th B section from Christ Public School.
I am 13 years old. I live with my family. There are 3 people in my family, me, my mother and my father.
One special thing about my family is that they are very kind hearted to everyone and soft spoken. One thing I really enjoy is play, playing cricket and taking wickets.
A fun fact about me is that I see in mirror and talk by myself. One thing people don't know about me is I once stole a toy from one of my cousins.
My strength is I am god at drawing and coloring. Through Cricket, I can explore, live the views and nature, to explore the lives of others.
Thank you for listening."""
        transcript = sample_transcript
        duration = 52
        st.rerun()
    
    st.markdown("---")
    
    # Analyze button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        analyze_button = st.button("🚀 Analyze Transcript", type="primary", use_container_width=True)
    
    # Analysis
    if analyze_button:
        if not transcript or transcript.strip() == "":
            st.error("❌ Please enter or upload a transcript first!")
            return
        
        with st.spinner("🔄 Analyzing transcript... This may take 30-60 seconds..."):
            try:
                # Progress indicators
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("Initializing analysis...")
                progress_bar.progress(10)
                
                # Run analysis
                result = st.session_state.scorer.analyze_transcript(
                    transcript=transcript,
                    duration_sec=duration if duration > 0 else None
                )
                
                progress_bar.progress(100)
                status_text.text("✓ Analysis complete!")
                
                # Store results
                st.session_state.results = result
                
                st.success("✅ Analysis completed successfully!")
                
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.exception(e)
                return
    
    # Display results
    if st.session_state.results:
        st.markdown("---")
        st.header("📊 Results")
        
        result = st.session_state.results
        
        # Overall Score
        st.subheader("Overall Score")
        render_overall_score(result)
        
        # Transcript Info
        with st.expander("📝 Transcript Information"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Word Count", result['transcript_info']['word_count'])
            with col2:
                st.metric("Sentence Count", result['transcript_info']['sentence_count'])
            with col3:
                duration_display = result['transcript_info'].get('duration_sec', 'N/A')
                st.metric("Duration (sec)", duration_display if duration_display else 'N/A')
        
        st.markdown("---")
        
        # Criterion Scores
        st.subheader("Detailed Criterion Scores")
        
        for criterion in result['criteria_scores']:
            render_criterion_score(criterion)
        
        st.markdown("---")
        
        # Export options
        st.subheader("📥 Export Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # JSON export
            json_str = json.dumps(result, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Download as JSON",
                data=json_str,
                file_name="scoring_result.json",
                mime="application/json"
            )
        
        with col2:
            # Text summary export
            summary = st.session_state.scorer.generate_feedback_summary(result)
            st.download_button(
                label="📝 Download Summary (TXT)",
                data=summary,
                file_name="scoring_summary.txt",
                mime="text/plain"
            )


if __name__ == "__main__":
    main()



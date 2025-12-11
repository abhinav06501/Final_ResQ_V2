"""
Main Streamlit application for ResQ-Net.
Provides the user interface for disaster response coordination.
"""

import sys
from pathlib import Path

# Fix import path for Streamlit
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

import streamlit as st
from datetime import datetime
import json

from src.agents.coordinator_agent import CoordinatorAgent
from src.agents.vision_agent import VisionAgent
from src.models.llm_client import get_whisper_client
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Page configuration
st.set_page_config(
    page_title="ResQ-Net - Disaster Response Coordinator",
    page_icon="🚁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom theme styling for professional, soothing appearance
st.markdown("""
    <style>
        /* Main background - light, neutral color */
        .main {
            background-color: #f8f9fa;
            color: #000000;
            font-weight: 500;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #ecf0f3;
        }
        
        [data-testid="stSidebar"] .sidebar-content {
            background-color: #ecf0f3;
        }
        
        /* Sidebar text - bold and black */
        [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] .stRadio label {
            color: #000000 !important;
            font-weight: 600 !important;
        }
        
        /* Titles and headers - pure black, bold */
        h1, h2, h3, h4, h5, h6 {
            color: #000000 !important;
            font-weight: 700 !important;
        }
        
        /* Main text - pure black for visibility */
        body, .stText, .stMarkdown {
            color: #000000 !important;
            font-weight: 500 !important;
        }
        
        /* Subheaders - allow original color */
        .stSubheader {
            font-weight: 700 !important;
        }
        
        /* All text - ensure pure black color except where overridden */
        p, span, div, label, h1, h2, h3, h4, h5, h6 {
            color: #000000 !important;
        }
        
        /* Buttons - professional blue tones, bold text */
        .stButton > button {
            background-color: #3498db;
            color: white;
            border: none;
            border-radius: 6px;
            font-weight: 700 !important;
            padding: 10px 20px;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            background-color: #2980b9;
            box-shadow: 0 4px 8px rgba(52, 152, 219, 0.2);
        }
        
        /* File uploader */
        .stFileUploader {
            background-color: #ffffff;
            border: 2px dashed #3498db;
            border-radius: 8px;
            padding: 20px;
        }
        
        /* File uploader text - bold and black */
        .stFileUploader .stMarkdown {
            color: #000000 !important;
            font-weight: 600 !important;
        }
        
        /* File uploader drag and drop area - white text and symbols */
        [data-testid="stFileUploadDropzone"] {
            background-color: #2c3e50 !important;
            border-color: #3498db !important;
        }
        
        /* Drag and drop text in white */
        [data-testid="stFileUploadDropzone"] span,
        [data-testid="stFileUploadDropzone"] p,
        [data-testid="stFileUploadDropzone"] div {
            color: #ffffff !important;
        }
        
        /* Upload symbol/icon in white */
        [data-testid="stFileUploadDropzone"] svg {
            color: #ffffff !important;
            fill: #ffffff !important;
        }
        
        /* Browse button styling */
        [data-testid="stFileUploadDropzone"] button {
            background-color: #34495e !important;
            color: #ffffff !important;
            border-color: #3498db !important;
        }
        
        /* Info boxes */
        .stAlert {
            background-color: #e8f4f8;
            color: #000000 !important;
            border-left: 4px solid #3498db;
            font-weight: 600 !important;
        }
        
        /* Success messages */
        .stSuccess {
            background-color: #e8f8f5;
            color: #005522 !important;
            border-left: 4px solid #27ae60;
            font-weight: 600 !important;
        }
        
        /* Error messages */
        .stError {
            background-color: #fadbd8;
            color: #660000 !important;
            border-left: 4px solid #c0392b;
            font-weight: 600 !important;
        }
        
        /* Warning messages */
        .stWarning {
            background-color: #fdebd0;
            color: #664d00 !important;
            border-left: 4px solid #f39c12;
            font-weight: 600 !important;
        }
        
        /* Metrics */
        .stMetric {
            background-color: #ffffff;
            border-radius: 8px;
            padding: 15px;
            border: 1px solid #ecf0f3;
        }
        
        /* Metrics text - bold and black */
        .stMetric .stText, .stMetric label {
            color: #000000 !important;
            font-weight: 600 !important;
        }
        
        /* Text input fields and selectors */
        .stTextInput input, .stNumberInput input, .stSelectbox select {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 1px solid #bdc3c7 !important;
            font-weight: 500 !important;
        }
        
        /* Input labels - bold and black */
        .stTextInput label, .stNumberInput label, .stSelectbox label {
            color: #000000 !important;
            font-weight: 700 !important;
        }
        
        /* Divider lines */
        hr {
            border-color: #bdc3c7;
        }
        
        /* Expanders - bold headers */
        .stExpander {
            background-color: #ffffff;
            border: 1px solid #ecf0f3;
            border-radius: 6px;
        }
        
        .stExpander .stButton button {
            font-weight: 700 !important;
            color: #000000 !important;
        }
        
        /* Radio buttons and checkboxes - bold and black */
        .stRadio > label, .stCheckbox > label {
            color: #000000 !important;
            font-weight: 600 !important;
        }
        
        /* Text area - black text */
        .stTextArea textarea {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 1px solid #bdc3c7 !important;
            font-weight: 500 !important;
            caret-color: #000000 !important;
        }
        
        /* Disabled text area - ensure black text */
        .stTextArea textarea:disabled {
            background-color: #ffffff !important;
            color: #000000 !important;
            opacity: 1 !important;
            -webkit-text-fill-color: #000000 !important;
        }
        
        /* Text area container - ensure content is black */
        .stTextArea {
            color: #000000 !important;
        }
        
        /* Text area all content */
        .stTextArea * {
            color: #000000 !important;
        }
        
        /* Text area container and labels */
        .stTextArea label {
            color: #000000 !important;
            font-weight: 700 !important;
        }
        
        /* Spinners and loading messages */
        .stSpinner {
            color: #3498db !important;
        }
        
        /* Divider styling */
        .stMarkdown hr {
            border-top: 2px solid #bdc3c7;
            margin: 10px 0;
        }
        
        /* Markdown styling - compact and professional */
        .stMarkdown {
            text-align: left !important;
        }
        
        .stMarkdown p {
            margin: 8px 0 !important;
            line-height: 1.6 !important;
        }
        
        .stMarkdown ul, .stMarkdown ol {
            margin: 8px 0 !important;
            padding-left: 20px !important;
        }
        
        .stMarkdown li {
            margin: 4px 0 !important;
        }
        
        /* Text wrapping for output sections */
        .stText {
            word-wrap: break-word !important;
            overflow-wrap: break-word !important;
            white-space: pre-wrap !important;
            width: 100% !important;
            max-width: 100% !important;
            margin: 8px 0 !important;
        }
        
        /* Monospace text wrapping */
        pre, code {
            word-wrap: break-word !important;
            overflow-wrap: break-word !important;
            white-space: pre-wrap !important;
            width: 100% !important;
            max-width: 100% !important;
            overflow-x: auto !important;
        }
        
        /* Container and element wrapping */
        [data-testid="stText"],
        [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            word-wrap: break-word !important;
            overflow-wrap: break-word !important;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "coordinator" not in st.session_state:
    st.session_state.coordinator = CoordinatorAgent()
    st.session_state.vision_agent = VisionAgent()
    st.session_state.messages = []

# Sidebar configuration
st.sidebar.title("🚁 ResQ-Net")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["Analysis"]
)

st.sidebar.markdown("---")

# Main content area
if page == "Analysis":
    st.title("🔍 Integrated Analysis")
    st.markdown("Analyze drone imagery and/or audio recordings for comprehensive situational assessment")
    
    # Create two columns for file uploads
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📷 Upload Drone Image (Optional)")
        uploaded_image = st.file_uploader(
            "Choose an image", 
            type=["jpg", "jpeg", "png"],
            key="image_uploader"
        )
    
    with col2:
        st.subheader("🎙️ Upload Audio Recording (Optional)")
        uploaded_audio = st.file_uploader(
            "Choose an audio file", 
            type=["mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"],
            key="audio_uploader"
        )
    
    # Validate that at least one file is uploaded
    if uploaded_image is None and uploaded_audio is None:
        st.markdown(
            """
            <div style='background-color: #e8f4f8; padding: 15px; border-radius: 8px; border-left: 4px solid #3498db;'>
                <p style='color: #000000; font-weight: 600; margin: 0; font-size: 16px;'>
                    📝 Please upload at least one file (image and/or audio) to proceed with analysis.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        # Save uploaded files
        temp_image_path = None
        temp_audio_path = None
        
        if uploaded_image is not None:
            temp_image_path = Path(config.cache_dir) / uploaded_image.name
            with open(temp_image_path, "wb") as f:
                f.write(uploaded_image.getbuffer())
        
        if uploaded_audio is not None:
            temp_audio_path = Path(config.cache_dir) / uploaded_audio.name
            with open(temp_audio_path, "wb") as f:
                f.write(uploaded_audio.getbuffer())
        
        # Display uploaded files
        st.markdown("---")
        st.subheader("📂 Uploaded Files")
        
        file_col1, file_col2 = st.columns(2)
        with file_col1:
            if uploaded_image is not None:
                st.image(uploaded_image, caption="Uploaded Image", use_column_width=True)
        
        with file_col2:
            if uploaded_audio is not None:
                st.audio(uploaded_audio, format="audio/wav")
        
        st.markdown("---")
        
        # Analyze button
        if st.button("🚀 Analyze Files", use_container_width=True):
            with st.spinner("Processing files..."):
                analysis_results = {}
                combined_context = []
                
                # Step 1: Analyze image if provided
                if uploaded_image is not None:
                    st.subheader("📸 Image Analysis")
                    with st.spinner("Analyzing image..."):
                        try:
                            result = st.session_state.vision_agent.run_iteration(str(temp_image_path))
                            if result and "decision" in result:
                                decision = result["decision"]
                                analysis_results["image"] = decision
                                combined_context.append(f"Image Analysis:\n{decision.get('reasoning', 'No analysis available')}")
                                
                                # Display image analysis results
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    priority = decision.get("priority", "N/A")
                                    if hasattr(priority, 'value'):
                                        priority = priority.value.upper()
                                    st.metric("Priority", priority)
                                with col2:
                                    confidence = decision.get('confidence_score', 0.8)
                                    st.metric("Confidence", f"{float(confidence):.0%}")
                                with col3:
                                    decision_type = decision.get("decision_type", "N/A").replace("_", " ").title()
                                    st.metric("Decision Type", decision_type)
                                
                                st.divider()
                                
                                st.write("**Image Findings:**")
                                reasoning = decision.get("reasoning", "")
                                st.markdown(reasoning)
                                
                                if decision.get("evidence"):
                                    with st.expander("Analysis Details"):
                                        for idx, evidence in enumerate(decision["evidence"], 1):
                                            st.markdown(f"• {evidence}")
                            else:
                                st.warning("No analysis result for image")
                        except Exception as e:
                            st.error(f"Error analyzing image: {e}")
                
                # Step 2: Analyze audio if provided
                if uploaded_audio is not None:
                    st.subheader("🎙️ Audio Analysis")
                    with st.spinner("Transcribing audio..."):
                        try:
                            whisper_client = get_whisper_client()
                            transcription = whisper_client.transcribe_audio(str(temp_audio_path))
                            
                            if "Error" not in transcription and "failed" not in transcription.lower():
                                st.text_area("Transcribed Text", transcription, height=100, disabled=True)
                                combined_context.append(f"Audio Transcription:\n{transcription}")
                                
                                with st.spinner("Analyzing audio content..."):
                                    analysis = whisper_client.analyze_transcription(transcription)
                                    analysis_results["audio"] = analysis
                                    combined_context.append(f"Audio Analysis:\n{analysis}")
                                    
                                    st.write("**Audio Findings:**")
                                    st.markdown(analysis)
                            else:
                                st.error(f"Transcription failed: {transcription}")
                        except Exception as e:
                            st.error(f"Error processing audio: {e}")
                
                # Step 3: Generate combined analysis if both files are provided
                if uploaded_image is not None and uploaded_audio is not None:
                    st.markdown("---")
                    st.subheader("🔗 Integrated Analysis")
                    with st.spinner("Generating integrated analysis..."):
                        try:
                            llm_client = st.session_state.vision_agent.llm_client
                            
                            combined_prompt = f"""Based on the following drone image analysis and audio communication transcription, provide an integrated assessment for emergency response:

{chr(10).join(combined_context)}

Please provide:
1. Overall situation assessment
2. Critical priorities (combining both sources)
3. Integrated resource requirements
4. Recommended immediate actions
5. Any discrepancies or additional context from combining both sources

Be concise and actionable."""
                            
                            integrated_analysis = llm_client.generate_text(combined_prompt)
                            st.write("**Integrated Assessment:**")
                            st.markdown(integrated_analysis)
                        except Exception as e:
                            st.error(f"Error generating integrated analysis: {e}")
                
                # Display unified summary
                st.markdown("---")
                st.subheader("📋 Summary & Recommendations")
                
                # Extract key information from available analyses
                if "image" in analysis_results:
                    image_decision = analysis_results["image"]
                    if image_decision.get("suggested_resources"):
                        st.write("**Required Resources from Image Analysis:**")
                        for resource in image_decision["suggested_resources"]:
                            st.write(f"  • {resource}")
                    if image_decision.get("follow_up_actions"):
                        st.write("**Follow-up Actions from Image Analysis:**")
                        for action in image_decision["follow_up_actions"]:
                            st.write(f"  • {action}")
                
                # Save combined analysis
                if st.button("💾 Save Analysis Report"):
                    try:
                        report_file = Path(config.cache_dir) / f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                        
                        with open(report_file, "w") as f:
                            f.write("RESQ-NET INTEGRATED ANALYSIS REPORT\n")
                            f.write("=" * 50 + "\n\n")
                            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                            f.write(f"Image Analyzed: {uploaded_image is not None}\n")
                            f.write(f"Audio Analyzed: {uploaded_audio is not None}\n\n")
                            
                            if uploaded_image is not None:
                                f.write("IMAGE ANALYSIS:\n")
                                f.write("-" * 50 + "\n")
                                if "image" in analysis_results:
                                    image_data = analysis_results["image"]
                                    if isinstance(image_data, dict):
                                        f.write(str(image_data.get("reasoning", "No analysis")))
                                    else:
                                        f.write(str(image_data))
                                else:
                                    f.write("No image analysis available")
                                f.write("\n\n")
                            
                            if uploaded_audio is not None:
                                f.write("AUDIO ANALYSIS:\n")
                                f.write("-" * 50 + "\n")
                                if "audio" in analysis_results:
                                    audio_data = analysis_results["audio"]
                                    f.write(str(audio_data))
                                else:
                                    f.write("No audio analysis available")
                                f.write("\n\n")
                        
                        st.success(f"✅ Report saved to {report_file.name}")
                        logger.info(f"Analysis report saved to {report_file}")
                    except Exception as e:
                        st.error(f"❌ Failed to save report: {str(e)}")
                        logger.error(f"Error saving report: {e}")


# Footer with professional styling
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; padding: 20px 0; border-top: 2px solid #ecf0f3;'>
        <p style='color: #000000; font-size: 16px; font-weight: 700; margin-bottom: 5px;'>
            🚁 ResQ-Net v0.1.0 | Autonomous Disaster Response Coordination
        </p>
        <p style='color: #333333; font-size: 14px; font-weight: 600; margin-top: 5px;'>
            Built for resilience. Designed for life-saving.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

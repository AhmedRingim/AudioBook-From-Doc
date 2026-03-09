import streamlit as st
from utils import extract_text, split_into_chapters, generate_audio

# Page configuration
st.set_page_config(
    page_title="AI Audiobook Generator v3.0",
    page_icon="🎧",
    layout="wide"
)

# Initialize session state for managing generation state
if 'generating' not in st.session_state:
    st.session_state.generating = False

# Header
st.title("🎧 AI Audiobook Generator v3.0")
st.write("Create professional audiobooks from documents")

# Sidebar settings
with st.sidebar:
    st.header("Settings")
    
    language = st.selectbox(
        "Language",
        ["en", "fr", "es", "de", "it"],
        format_func=lambda x: {"en": "English", "fr": "French", "es": "Spanish", 
                               "de": "German", "it": "Italian"}[x]
    )
    
    voice = st.selectbox(
        "Voice Style",
        ["female", "male"],
        format_func=lambda x: x.capitalize()
    )
    
    st.markdown("---")
    st.markdown("### Tips")
    st.markdown("""
    - 📄 Supported formats: TXT, PDF, DOCX
    - 🎯 Maximum file size: 200MB
    - 🌍 Different voices work better with specific languages
    - 📖 PDFs with scanned images may not work properly
    """)

# Main content
uploaded_file = st.file_uploader(
    "Upload your document",
    type=["txt", "pdf", "docx"],
    help="Upload a TXT, PDF, or DOCX file (max 200MB)"
)

if uploaded_file:
    # Extract text
    with st.spinner("Extracting text from document..."):
        try:
            text = extract_text(uploaded_file)
            if text:
                st.success(f"✅ Text extracted successfully ({len(text)} characters)")
            else:
                st.error("No text could be extracted from the file. The file might be empty or contain only images.")
                st.stop()
        except Exception as e:
            st.error(f"Error extracting text: {str(e)}")
            st.stop()
    
    # Preview text
    with st.expander("Preview Extracted Text", expanded=False):
        preview_text = text[:2000] + ("..." if len(text) > 2000 else "")
        st.text_area("Content preview", preview_text, height=200, disabled=True)
    
    # Split into chapters
    chapters = split_into_chapters(text)
    st.info(f"📑 Detected **{len(chapters)}** chapter(s)")
    
    # Chapter preview
    if len(chapters) > 1:
        with st.expander("View Chapters"):
            for i, chapter in enumerate(chapters):
                st.markdown(f"**Chapter {i+1}** ({len(chapter)} chars)")
                st.text(chapter[:200] + ("..." if len(chapter) > 200 else ""))
                st.markdown("---")
    
    # Generate button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_button = st.button(
            "🎬 Generate Audiobook",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.generating
        )
    
    if generate_button:
        st.session_state.generating = True
        audio_files = []
        failed_chapters = []
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Generate audio for each chapter
        for i, chapter in enumerate(chapters):
            chapter_num = i + 1
            
            # Update status
            status_text.text(f"🔄 Generating chapter {chapter_num}/{len(chapters)}...")
            progress_bar.progress((i) / len(chapters))
            
            try:
                # Check if chapter has content
                if not chapter or len(chapter.strip()) < 10:
                    st.warning(f"⚠️ Chapter {chapter_num} is too short or empty, skipping...")
                    failed_chapters.append(chapter_num)
                    continue
                
                # Generate audio
                audio_bytes = generate_audio(chapter, language, voice)
                
                # Validate audio
                if audio_bytes and len(audio_bytes) > 100:  # Minimum valid MP3 size
                    audio_files.append(audio_bytes)
                else:
                    failed_chapters.append(chapter_num)
                    st.warning(f"⚠️ Chapter {chapter_num} generated invalid audio data")
                    
            except Exception as e:
                failed_chapters.append(chapter_num)
                st.error(f"❌ Error generating chapter {chapter_num}: {str(e)}")
            
            # Update progress
            progress_bar.progress((i + 1) / len(chapters))
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        st.session_state.generating = False
        
        # Show results
        if audio_files:
            st.success(f"✅ Successfully generated {len(audio_files)} out of {len(chapters)} chapters!")
            
            # Show failed chapters if any
            if failed_chapters:
                st.warning(f"⚠️ Failed to generate {len(failed_chapters)} chapter(s): {failed_chapters}")
            
            # Individual chapter players
            st.subheader("🎵 Individual Chapters")
            for i, audio in enumerate(audio_files):
                with st.container():
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        st.markdown(f"**Chapter {i+1}**")
                    with col2:
                        st.audio(audio, format='audio/mp3')
            
            # Full audiobook download
            st.subheader("📥 Download Full Audiobook")
            
            try:
                # Combine all audio files
                combined_audio = b"".join(audio_files)
                total_size_mb = len(combined_audio) / (1024 * 1024)
                
                st.info(f"Total size: {total_size_mb:.2f} MB")
                
                # Download button
                st.download_button(
                    label="📀 Download Complete Audiobook (MP3)",
                    data=combined_audio,
                    file_name=f"audiobook_{language}_{voice}.mp3",
                    mime="audio/mpeg",
                    use_container_width=True
                )
                
                # Preview full audiobook
                with st.expander("Preview Full Audiobook"):
                    st.audio(combined_audio, format='audio/mp3')
                    
            except Exception as e:
                st.error(f"Error creating combined audiobook: {str(e)}")
                st.info("You can still download individual chapters above")
        
        else:
            st.error("❌ No audio files were generated successfully. Please try:")
            st.markdown("""
            - Using a different file format
            - Checking if the text contains readable content
            - Trying a different language or voice setting
            - Reducing the chunk size in settings
            """)

else:
    # Welcome message when no file is uploaded
    st.info("👆 Please upload a document to get started!")
    
    # Sample display
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 📄 TXT Files")
        st.markdown("Plain text files")
    with col2:
        st.markdown("#### 📑 PDF Files")
        st.markdown("Text-based PDFs")
    with col3:
        st.markdown("#### 📝 DOCX Files")
        st.markdown("Word documents")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "AI Audiobook Generator v3.0 • Convert your documents to speech"
    "</div>",
    unsafe_allow_html=True
)
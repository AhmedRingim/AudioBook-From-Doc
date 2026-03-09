from PyPDF2 import PdfReader
import docx
from gtts import gTTS
from io import BytesIO

def extract_text(file):
    """Extract text from uploaded file (TXT, PDF, or DOCX)"""
    try:
        if file.type == "text/plain":
            return file.read().decode("utf-8")
        
        elif file.type == "application/pdf":
            reader = PdfReader(file)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text.strip()
        
        elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            doc = docx.Document(file)
            text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
            return text.strip()
        
        else:
            return ""
            
    except Exception as e:
        raise Exception(f"Error extracting text: {str(e)}")

def split_into_chapters(text, min_chapter_length=100):
    """Split text into chapters based on 'CHAPTER' keyword"""
    if not text or len(text.strip()) < min_chapter_length:
        return [text] if text else []
    
    # Split by "CHAPTER" (case insensitive)
    import re
    chapters = re.split(r'(CHAPTER\s+\d+|\bChapter\s+\d+\b)', text, flags=re.IGNORECASE)
    
    # Recombine chapter titles with content
    formatted_chapters = []
    i = 0
    while i < len(chapters):
        if re.match(r'CHAPTER\s+\d+|\bChapter\s+\d+\b', chapters[i], re.IGNORECASE):
            # This is a chapter title
            chapter_title = chapters[i]
            chapter_content = chapters[i + 1] if i + 1 < len(chapters) else ""
            formatted_chapters.append(f"{chapter_title}\n{chapter_content}".strip())
            i += 2
        else:
            # This is content without a chapter title
            if chapters[i].strip():
                formatted_chapters.append(chapters[i].strip())
            i += 1
    
    # If no chapters detected, return the whole text as one chapter
    if not formatted_chapters:
        return [text.strip()]
    
    return [ch for ch in formatted_chapters if ch.strip()]

def generate_audio(text, lang, voice):
    """Generate audio from text using gTTS and return bytes"""
    if not text or not text.strip():
        return b""
    
    try:
        # Map voice selection to TLD (top-level domain) for slight voice variation
        tld_map = {
            'en': {'female': 'com', 'male': 'co.uk'},      # US English vs UK English
            'fr': {'female': 'fr', 'male': 'ca'},          # France French vs Canadian French
            'es': {'female': 'es', 'male': 'com.mx'},      # Spain Spanish vs Mexican Spanish
            'de': {'female': 'de', 'male': 'at'},           # German vs Austrian German
            'it': {'female': 'it', 'male': 'it'}            # Italian (same for both)
        }
        
        # Get TLD based on language and voice
        tld = tld_map.get(lang, {}).get(voice, 'com')
        
        # Create gTTS object
        tts = gTTS(text=text, lang=lang, tld=tld, slow=False)
        
        # Save to BytesIO buffer
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        
        # Return bytes
        audio_buffer.seek(0)
        return audio_buffer.read()
        
    except Exception as e:
        raise Exception(f"Error generating audio: {str(e)}")
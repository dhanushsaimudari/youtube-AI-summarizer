import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
import re
import time
from google import genai
from google.genai import errors # <-- Added error handling import

# 🔑 PUT YOUR NEW API KEY HERE
client = genai.Client(api_key="AIzaSyDf5Dt3pB6-2LeDWCaqSvjATecHl9vjsz4")

# -------------------------------
# Extract Video ID
# -------------------------------
def extract_video_id(url):
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
    return match.group(1) if match else None

# -------------------------------
# Get Transcript
# -------------------------------
def get_transcript(video_id):
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        return [{"text": t.text, "start": t.start} for t in transcript]

    except TranscriptsDisabled:
        return "Error: Transcripts are disabled."
    except NoTranscriptFound:
        return "Error: No transcript found."
    except Exception as e:
        return f"Error: {str(e)}"

# -------------------------------
# Format Timestamp
# -------------------------------
def format_time(seconds):
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"

# -------------------------------
# Chunk Text (FAST version)
# -------------------------------
def chunk_text(transcript, chunk_size=1200):
    chunks = []
    current_text = ""
    start_time = 0

    for item in transcript:
        if current_text == "":
            start_time = item["start"]

        current_text += " " + item["text"]

        if len(current_text) >= chunk_size:
            chunks.append({
                "text": current_text.strip(),
                "start": start_time
            })
            current_text = ""

    if current_text:
        chunks.append({
            "text": current_text.strip(),
            "start": start_time
        })

    return chunks

# -------------------------------
# Clean duplicate sentences
# -------------------------------
def clean_text(text):
    sentences = list(dict.fromkeys(text.split(". ")))
    return ". ".join(sentences)


# -------------------------------
# Summarize chunks (Gemini)
# -------------------------------
def summarize_chunks_api(chunks):
    summaries = []

    for chunk in chunks:
        prompt = f"""
        You are an expert note-taking assistant.
        Convert this transcript into structured notes.

        Format:
        - Use bullet points
        - Each point = one idea
        - Keep it short and clear

        Rules:
        - No repetition
        - No filler words
        - No copying sentences
        - Focus on insights, not narration

        Transcript:
        {chunk}
        """

        try:
            response = client.models.generate_content(
               model="gemini-2.5-flash",
                contents=prompt
            )
            summaries.append(clean_text(response.text))
            time.sleep(0.3)  

        except Exception as e:
            summaries.append("Error generating summary")

    return summaries


# -------------------------------
# Final Summary
# -------------------------------
def final_summary_api(summaries):
    combined = "\n".join(summaries)

    prompt = f"""
    Create a structured summary:

    Sections:
    - Key Ideas
    - Lessons
    - Takeaways

    Rules:
    - No repetition
    - Merge similar ideas
    - Keep it clean and readable

    Notes:
    {combined}
    """

    # <-- Added try-except block here to prevent 503 crashes
    try:
        response = client.models.generate_content(
          model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except errors.ServerError as e:
        if e.code == 503:
            st.warning("The AI is currently experiencing a high volume of requests. Take a deep breath and try again in a few seconds! 🚦")
        else:
            st.error(f"An unexpected server error occurred: {e.message}")
        return None
    except Exception as e:
        st.error(f"Something went wrong: {e}")
        return None


# -------------------------------
# Main Logic
# -------------------------------
def generate_video_notes(video_url, progress_bar=None):
    video_id = extract_video_id(video_url)

    if not video_id:
        return None, "Invalid YouTube URL.", None

    transcript = get_transcript(video_id)
    if isinstance(transcript, str):
        return None, transcript, None

    # limit for speed
    transcript = transcript[:800]
    chunks = chunk_text(transcript)

    # limit API usage (important for free tier)
    chunks = chunks[:4]
    summaries = []
    notes = []
    total = len(chunks)

    for i, chunk in enumerate(chunks):
        chunk_summary = summarize_chunks_api([chunk["text"]])[0]

        timestamp = format_time(chunk["start"])
        notes.append(f"[{timestamp}] {chunk_summary}")

        summaries.append(chunk_summary)

        if progress_bar:
            progress_bar.progress((i + 1) / total)

    final_notes = final_summary_api(summaries)

    # <-- Added safety check to stop cleanly if final_notes fails
    if final_notes is None:
        return None, "Server overloaded. Could not generate final summary. Please try again.", None

    return notes, final_notes, chunks

# -------------------------------
# STREAMLIT UI
# -------------------------------
st.title("🎬 YouTube AI Summarizer")
st.caption("Summarize any video in seconds using AI 🚀")

st.set_page_config(
    page_title="YouTube AI Summarizer",
    page_icon="🎬",
    layout="wide"
)

video_url = st.text_input("Paste YouTube URL")

# VIDEO DISPLAY 
if "show_video" not in st.session_state:
    st.session_state.show_video = False

video_id = extract_video_id(video_url)

if video_url and video_id:
    if st.button("▶ Play Video"):
        st.session_state.show_video = True

if st.session_state.show_video:
    st.video(video_url)

if st.button("Generate Notes"):
    if not video_url:
        st.warning("Please enter a URL")
    else:
        with st.spinner("Processing video..."):
            progress = st.progress(0)
            notes, final_notes, chunks = generate_video_notes(video_url, progress)

        if notes is None:
            st.error(final_notes)
        else:
            st.success("Done!")

            st.subheader("📝 Notes")

            video_id = extract_video_id(video_url)

            for note, chunk in zip(notes, chunks):
                seconds = int(chunk["start"])
                st.markdown(
                    f"[▶ {note}](https://www.youtube.com/watch?v={video_id}&t={seconds}s)"
                )

            st.subheader("📌 Final Summary")
            st.write(final_notes)

            st.download_button(
                label="📥 Download Notes",
                data="\n".join(notes),
                file_name="notes.txt",
                mime="text/plain"
            )
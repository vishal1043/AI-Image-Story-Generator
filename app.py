import os
import time
import base64
from mimetypes import guess_type
from typing import Any
from pathlib import Path

import streamlit as st
from dotenv import find_dotenv, load_dotenv
from openai import OpenAI
from gtts import gTTS

# --------- FOLDERS FOR FILES ----------
IMG_DIR = Path("img")
AUDIO_DIR = Path("img-audio")

IMG_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)

# your custom CSS module (if you have it); if not, remove this import or define css_code = ""
try:
    from utils.custom import css_code
except Exception:
    css_code = ""

# -------------------- Load env --------------------
load_dotenv(find_dotenv())
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")  # preferred for OpenRouter
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")          # optional: direct OpenAI key

if not (OPENROUTER_API_KEY or OPENAI_API_KEY):
    raise RuntimeError("Please set OPENROUTER_API_KEY or OPENAI_API_KEY in your .env")

# Initialize OpenAI client:
# If OPENROUTER_API_KEY exists, point to OpenRouter base; otherwise, use official OpenAI.
if OPENROUTER_API_KEY:
    client = OpenAI(api_key=OPENROUTER_API_KEY, base_url="https://openrouter.ai/api/v1")
else:
    client = OpenAI(api_key=OPENAI_API_KEY)


# -------------------- Helpers --------------------
def progress_bar(amount_of_time: int) -> None:
    """Simple progress bar for UX."""
    progress_text = "Please wait — generative models are working..."
    my_bar = st.progress(0, text=progress_text)
    for percent_complete in range(amount_of_time):
        time.sleep(0.03)
        my_bar.progress(percent_complete + 1, text=progress_text)
    time.sleep(0.6)
    my_bar.empty()


def _encode_image_to_data_url(path: str) -> str:
    """
    Read a local image file and convert it to a data: URL (base64)
    so it can be sent to vision models via image_url.
    """
    mime_type, _ = guess_type(path)
    if mime_type is None:
        mime_type = "image/png"

    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime_type};base64,{b64}"


# Image -> Text using Vision (OpenAI / OpenRouter)
def generate_text_from_image(path: str) -> str:
    """
    Use a vision-capable chat model (e.g., gpt-4o-mini) to generate a
    short description for the uploaded image.
    """
    try:
        data_url = _encode_image_to_data_url(path)

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # same family you use for story; must support vision
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "You are an assistant that describes images. "
                                "Describe this image in 1–3 sentences focusing on the scene, "
                                "main subjects, emotions, and important objects. "
                                "The description will be used as a prompt to write a story."
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": data_url},
                        },
                    ],
                }
            ],
            max_tokens=200,
        )

        msg = response.choices[0].message
        content = getattr(msg, "content", "")

        # Some providers return content as a plain string, some as a list of parts
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    parts.append(part.get("text", ""))
            return " ".join(parts).strip()

        return str(content).strip()

    except Exception as e:
        st.error(f"Image captioning failed: {e}")
        raise


# Robust extractor for chat completion choices (handles attribute and dict shapes)
def _extract_text_from_choice(choice) -> str:
    try:
        msg = getattr(choice, "message", None)
        if msg is not None:
            # attribute style (msg.content)
            if hasattr(msg, "content"):
                return msg.content.strip()
            # dict-like
            if isinstance(msg, dict):
                return msg.get("content", "").strip()
    except Exception:
        pass

    # dict-like choice
    try:
        if isinstance(choice, dict):
            m = choice.get("message")
            if isinstance(m, dict):
                return m.get("content", "").strip()
            text = choice.get("content") or choice.get("text")
            if isinstance(text, str):
                return text.strip()
    except Exception:
        pass

    return str(choice).strip()


# Text -> Story via OpenRouter/OpenAI
def generate_story_from_text(scenario: str, model_name: str = "gpt-4o-mini") -> str:
    """
    Generate a 200-300 word story from the scenario using the OpenAI client.
    """
    prompt = f"""
You are a skilled creative writer.
Write a clear, engaging, and well-structured short story of between 200 and 300 words based on the scenario below.
Use full sentences, natural flow, and proper punctuation. Produce one coherent story (not a list).
Do NOT repeat the scenario verbatim; instead, expand it into a narrative suitable for general audiences.

SCENARIO:
{scenario}

STORY:
"""
    try:
        resp = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=700,
        )
    except Exception as e:
        st.error(f"Story generation failed: {e}")
        raise

    choice = resp.choices[0]
    story = _extract_text_from_choice(choice)
    return story.strip()


# Text -> Speech using gTTS
def generate_speech_from_text(message: str) -> None:
    """
    Generate speech using gTTS (Google Text-to-Speech).
    Saves output as img-audio/generated_audio.mp3.
    """

    audio_path = AUDIO_DIR / "generated_audio.mp3"

    # Remove old audio file
    try:
        audio_path.unlink(missing_ok=True)
    except Exception:
        pass

    if not message or not message.strip():
        st.error("Cannot generate audio: text is empty.")
        return

    try:
        st.info("Generating speech with gTTS...")

        tts = gTTS(text=message, lang="en", slow=False)
        tts.save(str(audio_path))

        st.success("Audio generated successfully ✔")
        return

    except Exception as e:
        st.error(f"TTS generation failed: {e}")
        return


# -------------------- Streamlit App --------------------
def main() -> None:
    st.set_page_config(page_title="Image → Story Converter", page_icon="🖼️")
    if css_code:
        st.markdown(css_code, unsafe_allow_html=True)

    with st.sidebar:
        try:
            st.image("img/vishalumathlogo.png")
        except Exception:
            pass
        st.write("---")
        st.write("AI App created by @ Vishal Umath")

    st.header("Image → Story Converter (200–300 words)")

    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
    if uploaded_file is None:
        st.info("Upload an image to generate a story.")
        return

    # -------- Save uploaded image into img/ folder --------
    img_filename = uploaded_file.name
    local_path = IMG_DIR / img_filename

    with open(local_path, "wb") as f:
        f.write(uploaded_file.getvalue())

    st.image(str(local_path), caption="Uploaded Image", width="stretch")

    progress_bar(100)

    # 1) Image -> text (scenario)
    try:
        scenario = generate_text_from_image(str(local_path))
    except Exception:
        return

    if not scenario:
        st.error("Could not generate a description from the image.")
        return

    # 2) Text -> story
    try:
        story = generate_story_from_text(scenario)
    except Exception:
        return

    # 3) Story -> speech (saved in img-audio/)
    generate_speech_from_text(story)

    # Output
    with st.expander("Generated Image scenario"):
        st.write(scenario)

    with st.expander("Generated Story (approx. 200–300 words)"):
        st.write(story)

    # -------- Play audio from img-audio/ folder --------
    mp3_path = AUDIO_DIR / "generated_audio.mp3"
    if mp3_path.exists():
        st.audio(str(mp3_path))
    else:
        st.warning("No audio generated.")


if __name__ == "__main__":
    main()

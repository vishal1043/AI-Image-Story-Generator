🖼️ Image → Story Narrator AI with Voice Generation.

Upload an image → AI generates a detailed story → Converts it into speech → Saves audio & image automatically.
---

## 🚀 Overview

This project is an AI-powered application that **reads an uploaded image, generates a creative 200–300 word story**, and then **converts that story into speech audio automatically**.

It can be used for storytelling, audiobooks, narration apps, accessibility tools, and more.

---

## ✨ Features

✔ Upload any image in JPG/PNG format  
✔ AI Vision describes and understands the image  
✔ AI writes an engaging 200–300 word story  
✔ Converts story to speech using gTTS  
✔ Audio auto-saves to `/img-audio/`  
✔ Uploaded images auto-saved to `/img/`  
✔ Streamlit UI — simple, clean & fast  
✔ Works locally with no cloud storage needed  

---

## 🧠 Tech Stack

| Component | Technology |
|----------|------------|
| Frontend/Interface | Streamlit |
| Image Understanding | GPT Vision (gpt-4o-mini) |
| Story Generation | OpenAI / OpenRouter |
| Text to Speech | gTTS (Google Text-to-Speech) |
| File Storage | Local disk (`img/`, `img-audio/`) |

---

## 📂 Project Structure

├── app.py # Main application code
├── .env # API keys (do not share)
├── LICENSE # MIT License
├── README.md # Documentation
│
├── img/ # Uploaded images saved here
├── img-audio/ # Generated audio files saved here
│
├── utils/
│ └── custom.py # Optional CSS styling file
│
└── venv/ # Virtual environment

---

## 🛠 Installation & Setup

### 1️⃣ Clone project

git clone <your-repo-url>
cd <project-folder>


### 2️⃣ Create Virtual Environment

python -m venv venv
venv\Scripts\activate    # Windows
OR
source venv/bin/activate  # Mac/Linux


### 3️⃣ Install requirements

pip install -r requirements.txt


## 🔑 Environment Variables
Create a .env file in root and add:
OPENROUTER_API_KEY=your_openrouter_key_here
OPENAI_API_KEY=your_openai_key_here   # optional but recommended

If you only have OpenRouter API key — image and story still work.
OpenAI key can be used later for better TTS.


## ▶ Running the Application

streamlit run app.py

## 📥 Outputs

| File            | Saved In                         |
| --------------- | -------------------------------- |
| Uploaded Image  | `/img/`                          |
| Generated Audio | `/img-audio/generated_audio.mp3` |

You can reuse or download generated content anytime.

## 🧾 Use Cases
AI Storytelling application

Children story creator

Image to audiobook converter

Content for narration videos

Voiceover automation

Album/Memories narration tool

## 📝 License

This project is licensed under MIT License.
You can use, modify and distribute it freely.
(Check LICENSE file for terms)

## 👨‍💻 Author

Vishal Umath
AI Developer | Python | Machine Learning
📌 LinkedIn: https://www.linkedin.com/in/vishal-umath/

If this project helped you, please ⭐ star the repo!
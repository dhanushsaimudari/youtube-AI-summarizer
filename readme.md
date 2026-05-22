
# 🎬 YouTube AI Summarizer

A powerful, dual-interface tool that automatically extracts transcripts from YouTube videos and generates structured, concise notes using Artificial Intelligence. 

This repository includes two versions of the summarizer:
1. **Web App (`app.py`)**: A lightweight, interactive web UI powered by Google's Gemini API and Streamlit.
2. **Local CLI (`cli.py`)**: A fully offline, free-to-run command-line tool powered by Hugging Face Transformers (`google/flan-t5-base`).

---

## ✨ Features

### 🌐 The Streamlit Web App (`app.py`)
* **Interactive UI:** Paste a link, watch the video, and generate notes all in one place.
* **Timestamped Notes:** Automatically generates clickable YouTube timestamps for each key insight.
* **Smart Summarization:** Utilizes `gemini-2.5-flash` for high-quality, structured takeaways.
* **Graceful Error Handling:** Built-in safeguards against API rate limits and server overloads (503 errors).
* **Exportable:** Download your final notes directly as a `.txt` file.

### 💻 The Local CLI (`cli.py`)
* **100% Free & Offline:** Uses a local LLM (`flan-t5-base`), meaning zero API costs and no rate limits.
* **Hardware Accelerated:** Automatically detects and utilizes your GPU (CUDA) for lightning-fast processing.
* **Batch Processing:** Groups transcript chunks together to maximize memory efficiency and speed.
* **Research Ready:** Perfect for running heavy, back-to-back summarizations in the background.

---

## 🛠️ Installation

**1. Clone the repository:**
```bash
git clone [https://github.com/your-username/youtube-ai-summarizer.git](https://github.com/your-username/youtube-ai-summarizer.git)
cd youtube-ai-summarizer

```

**2. Install dependencies:**
Make sure you have Python installed. You can install all required libraries using:

```bash
pip install streamlit youtube-transcript-api google-genai transformers accelerate sentencepiece torch

```

---

## 🚀 Usage

### Option A: Running the Web App

Before running the app, you need a Google Gemini API Key.

1. Open `app.py`.
2. Locate the API key variable and insert your key:
`client = genai.Client(api_key="YOUR_GEMINI_API_KEY")`
3. Run the app via your terminal:

```bash
streamlit run app.py

```

### Option B: Running the Local CLI

No API key is required. The first time you run this script, it will download the FLAN-T5 model weights (approx 1GB) to your local machine.

1. Run the script via your terminal:

```bash
python cli.py

```

2. Paste your YouTube URL when prompted and hit **Enter**.

---

## ⚠️ Notes & Troubleshooting

* **No Transcript Found:** The tool relies on YouTube's auto-generated or manual closed captions. If a video has transcripts disabled, the tool will notify you and skip processing.
* **API Overloads (App):** If you see a warning about high request volumes, it means Google's Gemini servers are temporarily busy. Wait a few seconds and try again.
* **Improving CLI Quality:** The CLI currently uses `google/flan-t5-base` for speed. If you have a powerful GPU and want deeper insights, change `model_name` in `cli.py` to `google/flan-t5-large`.

---

## 📄 License

This project is open-source and available under the [MIT License](https://www.google.com/search?q=LICENSE).

```

### Next Steps for GitHub:
1. Create a file named `README.md` in your project folder and paste the above text into it.
2. (Optional but recommended) Create a `requirements.txt` file in the same folder with these contents:
   ```text
   streamlit
   youtube-transcript-api
   google-genai
   transformers
   accelerate
   sentencepiece
   torch

```

3. Commit and push everything to your repository! Let me know if you need help with the Git commands to actually push the code up.
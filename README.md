# Thinkorithm - AI Chatbot

A web-based AI chatbot built as a college project.

## Features
- Answers questions on any topic: studies, coding, science, career and general knowledge
- Reads uploaded photos, PDFs and text files
- Camera input to ask questions about a photo
- Streaming answers and conversation memory
- Current date and time awareness
- Live web search when available, with an automatic fallback
- Message limit per visitor to protect the free quota

## Technologies Used
- Python
- Streamlit (web interface)
- Google Gemini API (google-genai)

## How to Run Locally
1. Install the libraries: `pip install google-genai "streamlit>=1.43"`
2. Create `.streamlit/secrets.toml` containing: `GEMINI_API_KEY = "your_key"`
3. Run: `python -m streamlit run app.py`

## Note
The API key is stored in Streamlit Secrets and is not included in this repository.
AI answers can be wrong, so please verify important information.

## Author
Your Name, Your Department, Your College

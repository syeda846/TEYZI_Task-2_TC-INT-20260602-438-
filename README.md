# TalentShift — AI-Powered Resume Screening Engine 🚀

An intelligent, full-stack recruitment screening automation system built during my AI Internship at Teyzix Core. The system parses PDF resumes, extracts core entity data, and maps them semantically against specific target Job Descriptions (JDs) using high-performance vector operations and LLM evaluation analytics.

---

## 🛠️ Tech Stack & Architecture

* **Frontend UI:** Streamlit (Custom Engineered Premium Dark Dashboard)
* **Vector Database:** ChromaDB (For persistent structured metadata storage and automated historical session lookups)
* **Inference Engine:** Groq API (High-speed LLM processing for semantic profiling and evaluation scoring)
* **Parsing Pipeline:** PyPDF / Native python stream parsers to process multi-format document layouts

---

## 🔥 Key Features

* **Atomic Multi-File Processing:** Seamlessly handles multiple candidate resumes concurrently without pipeline blockages or tracking collisions.
* **Semantic Ranking Matrix:** Evaluates specific alignment metrics to output highly accurate matching scores ($0\%$ to $100\%$) rather than rigid keyword matching.
* **Instant Dashboard Syncing:** Real-time visualization metrics tracking Total Resumes, Matched Candidates, and Leaderboards.
* **AI-Generated Custom Interview Scripts:** Automatically produces customized dynamic technical interview questions matching the profile's extracted gaps against the JD requirements.
* **Historical Database Mode:** Toggle between the active live session data and persistent ChromaDB historical logs smoothly.

---

## 📂 Project Structure

```text
├── backend/
│   ├── parser.py        # PDF text streaming extraction pipeline
│   ├── extractor.py     # Entity and structural feature extraction
│   ├── matcher.py       # Job description semantic alignment & ranking logic
│   └── llm.py           # Groq API orchestration for scripts & evaluations
├── vector_store/
│   └── chrome_db.py     # ChromaDB instance connector, read/write, and flusher
├── frontend/
│   └── app.py           # Streamlit responsive web interface dashboard
└── README.md            # Project documentation




##How to run?

Install Dependencies
Open your terminal inside the project directory and install the required modules:

Bash
pip install streamlit chromadb groq pypdf
2. Set Up Your API Key
Set up your Groq Cloud API environment token so the LLM engine can parse your credentials.

On Windows (Command Prompt):

set GROQ_API_KEY=your_actual_groq_api_key_here

On macOS/Linux:

   set GROQ_API_KEY=your_actual_groq_api_key_here

3. Launch the Application
Execute the Streamlit web dashboard deployment script directly from your project workspace 

root directory:
     streamlit run frontend/app.py
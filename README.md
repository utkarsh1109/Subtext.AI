# 🎬 Subtext.AI: The Performance Consultant's Brain
**An End-to-End RAG Platform for Deep Script Analysis**

Subtext.AI is a sophisticated AI-driven platform that bridges the gap between static scripts and dynamic performance insights. Built for actors and directors, it enables users to upload any screenplay and engage with a custom-tuned analyst to uncover hidden subtext, character motivations, and narrative structures.



---

## 🛠️ The Technical Powerhouse
This project is built on a distributed microservices architecture, emphasizing efficiency and real-time data processing.

* **Frontend**: React.js with dynamic conditional rendering for a seamless multi-step user journey.
* **Orchestration Layer**: Node.js & Express managing asynchronous file streaming and cross-service communication.
* **AI Engine**: FastAPI (Python) serving a custom Retrieval-Augmented Generation (RAG) pipeline.
* **Intelligence Layer**: LangChain integrated with `PyMuPDF` for robust document parsing and `FLAN-T5-Large` for contextual inference.


---

## 🧠 Technical Challenges & Solutions

### 1. The Windows File-Lock Conflict
**The Problem**: During the development of the RAG pipeline, I encountered a critical "Stream has ended unexpectedly" error. In a Windows environment, the Node.js `multer` process would hold a write-lock on the uploaded script, preventing the Python `PyPDFLoader` from accessing the file EOF markers.

**The Solution**: I re-engineered the communication protocol to use **In-Memory Byte Streaming**. Instead of relying on a shared disk, the Node.js orchestrator pipes the raw file data directly to FastAPI. This bypassed the OS-level file lock entirely and reduced document ingestion latency.

### 2. High-Fidelity Script Parsing
**The Problem**: Standard PDF parsers often struggled with the unique formatting of screenplays (indented dialogue, scene headings), leading to fragmented "hallucinated" context during AI retrieval.

**The Solution**: I migrated the engine to `PyMuPDF` and optimized the `RecursiveCharacterTextSplitter` with custom separators. By increasing the context window (k=8) and overlapping chunks (300 tokens), the system now maintains the logical flow of a scene, ensuring the AI understands exactly who is speaking and the subtext of their environment.

## 🚀 Getting Started

### Prerequisites
* Node.js (v18+)
* Python 3.10+
* 8GB+ RAM (for local LLM inference)

### Installation
1. **Clone the Repo**:
   ```bash
   git clone [https://github.com/utkarsh1109/Subtext.AI.git](https://github.com/utkarsh1109/Subtext.AI.git)

2. **Setup AI Engine (Python):**:
   ```bash
   cd backend-python
   python -m venv venv
   source venv/bin/activate  # venv\Scripts\activate on Windows
   pip install -r requirements.txt
   python app.py

3. **Setup Orchestrator(Node)**:
   ```bash
    cd backend-node
    npm install
    node server.js

4. **Launch Frontend(React)**:
   ```bash
    cd frontend
    npm install
    npm start



   cd backend-python
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py

cd backend-node
npm install
node server.js

cd frontend
npm install
npm start
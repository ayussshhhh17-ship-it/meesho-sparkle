# Meesho Seller Support System (MSSS)

![MSSS Dashboard Banner](https://img.shields.io/badge/Status-Active-success) ![License](https://img.shields.io/badge/License-MIT-blue)

A full-stack, AI-driven web application for e-commerce sellers to automatically optimize product photos. MSSS uses a **LangGraph-based agentic pipeline** to analyze, enhance, and generate marketplace-ready images with **Gemini AI**, wrapped in a beautiful React frontend with a Python FastAPI backend.

## 🚀 Features

- **Agentic Workflow Pipeline**: Evaluates images for relevance, photorealism, and marketplace integrity.
- **Smart Image Routing (Routes A/B/C)**:
  - *Route A (Original)*: Selects the best high-quality original image.
  - *Route B (AI Enhance)*: Spawns an Editor agent to fix lighting, contrast, and background.
  - *Route C (AI Generate)*: Spawns a Generator agent to completely compose a new, relevant packshot.
- **Full-Stack Architecture**: React 18 + Vite frontend proxying to a high-performance Python FastAPI backend.
- **Real-time Metrics Dashboard**: Local SQLite integration providing dynamic route distributions, success rates, and analysis history.

## 💻 Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui, React Query.
- **Backend**: Python 3, FastAPI, Uvicorn, SQLite.
- **AI / Pipeline**: LangGraph, Google Gemini AI (Vision & Text), PIL (Pillow).

## 🛠️ Quick Start

### Prerequisites
1. **Python 3.10+**
2. **Node.js 18+**

### Setup Environment
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 1. Install Dependencies
**Backend:**
```bash
pip install fastapi uvicorn pydantic python-multipart langgraph google-generativeai pillow requests
```

**Frontend:**
```bash
npm install
```

### 2. Run the Application
You can run both the FastAPI backend and the Vite frontend simultaneously.

**Start the Backend (Port 8000):**
```bash
python server.py
```

**Start the Frontend (Port 8080):**
```bash
npm run dev
```

The application will be available at `http://localhost:8080/`. All API requests (`/api/*`) are automatically proxied to the backend.

---

## 📄 Resume & Portfolio Highlights

If you are a developer looking to showcase this project, here are some bullet points you can use:

- **AI Pipeline Engineering**: Designed a multi-agent LangGraph workflow using Gemini Vision/Text to autonomously ingest, evaluate, and conditionally enhance e-commerce product imagery based on relevance and quality thresholds.
- **Full-Stack Integration**: Built a high-performance Python FastAPI backend to orchestrate the AI pipeline and manage local SQLite state, seamlessly integrated with a modern React/Vite frontend via proxied API routes.
- **Dynamic Dashboarding**: Developed responsive UI components using Tailwind CSS and shadcn/ui to visualize real-time processing metrics, route distribution (Original vs. AI Enhanced vs. AI Generated), and historical analysis logs.
- **Smart Image Processing**: Implemented intelligent fallback layers (e.g., local PIL image enhancement) ensuring robust processing even when remote generative APIs experience latency or strict safety blockages.

## 📝 Architecture Diagram

```mermaid
graph TD
    A[React/Vite Frontend] -->|POST /api/run| B(FastAPI Server)
    B --> C{LangGraph Agent}
    C -->|Eval| D[Gemini Vision]
    C -->|Route A| E[Select Best Original]
    C -->|Route B| F[Editor Agent]
    C -->|Route C| G[Generator Agent]
    E --> H[(SQLite Database)]
    F --> H
    G --> H
    H -->|GET /api/stats| A
```

## License
This project is licensed under the MIT License.
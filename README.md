# 🧠 Synapse AI – Autonomous Enterprise Decision Engine

Synapse AI is an elite, multi-agent AI system built for modern enterprise clients. Designed to emulate High-End SaaS products, it autonomously detects inefficiencies, simulates decisions with generative AI reasoning, executes self-healing corrective real-world actions, and visualizes measurable financial impact natively.

## 🚀 Core Features & Architectural Upgrades

- **Real-Time AI Decision Processing**: See agents thinking, deciding, and acting on a live dashboard via Server-Sent Events (SSE).
- **LangGraph Multi-Agent Orchestration**: Moves far beyond basic LangChain chains with StateGraph processing, encompassing Intelligence, Anomaly, Decision, Action, Self-Healing, and Audit agents.
- **Self-Healing Mechanics**: Inject critical simulated failures and watch Synapse AI autonomously triage and repair the infrastructure without human intervention.
- **Next.js Enterprise Frontend**: A stunning, dark-mode focused data visualization dashboard built with **React**, **TailwindCSS v4**, **Framer Motion**, and **Recharts**.
- **PostgreSQL / SQLAlchemy Backend Layer**: Robust relational data storage using the power of Python ORMs (SQLite fallback ready for rapid hackathon testing).

## 📊 Analytics and Insight

Demonstrating real business value:
- **Financial Savings**: Visualized reductions in operating costs.
- **AI Explainability**: Deeply transparent reasoning trace maps mapping complex ML detection to human-readable explanations.
- **Full Operational Auditability**: Traceability of all systemic modifications.

## ⚙️ Quick Start Guide

### 1. Backend Setup

```bash
# Add your API key
echo "OPENAI_API_KEY=sk-xxxx" > .env

# Install backend dependencies
pip install -r requirements.txt
```

*(Optional)* Launch Docker Services if you wish to run on a true PostgreSQL and Redis stack rather than fallback memory modes:
```bash
docker-compose up -d
```

### 2. Frontend Setup

```bash
cd frontend
npm install
```

### 3. Launch the Synapse AI Core

From the root project folder, simply run:
```bash
python main.py
```
This single boot script orchestrates the startup sequence of both the Python enterprise FastAPI layer and the high-performance Next.js React frontend framework. Let the system spin up, then navigate to `http://localhost:3000` to interact with the executive engine.

## 🏆 Concept

Built to win hackathons and satisfy stringent criteria from enterprise consultants like McKinsey, EY, and Deloitte. This transcends a mere dashboard—it is a live autonomous operator.

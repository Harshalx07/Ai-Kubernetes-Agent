<div align="center">
  <img src="https://img.shields.io/badge/Antigravity-K8s%20Agent-cyan?style=for-the-badge&logo=kubernetes" alt="Antigravity K8s Agent" />
  
  <h1>🚀 Antigravity K8s Agent</h1>
  <p><b>Autonomous AI-powered Kubernetes Diagnostics & Resolution</b></p>

  <p>
    <a href="#features">Features</a> •
    <a href="#architecture">Architecture</a> •
    <a href="#quick-start">Quick Start</a> •
    <a href="#usage">Usage</a>
  </p>
</div>

---

## 🌟 Overview

**Antigravity K8s Agent** is an autonomous intelligence layer for your Kubernetes cluster. It connects directly to your local or remote clusters, investigates failing resources (CrashLoopBackOffs, OOMKills, ImagePullErrors, etc.), extracts real-time telemetry (events, logs, pod states), and feeds them into advanced LLMs (via OpenRouter/GPT-4o-mini) to give you an exact root cause analysis and an executable `kubectl` command to instantly fix the issue.

Built with a lightning-fast **FastAPI** backend and an ultra-modern, glassmorphic **Next.js** dashboard.

---

## ✨ Features

- **🧠 Autonomous Diagnostics:** Instantly understands complex Kubernetes failures (OOM, CrashLoop, scheduling issues).
- **📊 Real-time Log & Event Extraction:** Automatically fetches relevant logs and cluster events without manual `kubectl` hunting.
- **⚡ One-Click Remediation:** Provides the exact `kubectl` command needed to fix the issue.
- **🎨 Ultra-Premium Dashboard:** A beautiful, responsive, and animated UI built with Next.js and Tailwind CSS.
- **🔐 Secure Auth & History:** Powered by InsForge to securely manage your investigation history and user sessions.

---

## 🏗 Architecture

```mermaid
graph TD;
    A[Next.js Dashboard] -->|REST API & WebSockets| B[FastAPI Orchestrator]
    B -->|kubectl exec| C[Kubernetes Cluster]
    B -->|LLM Prompting| D[OpenRouter API]
    B -->|Database & Auth| E[InsForge BaaS]
    C -->|Evidence| B
    D -->|Root Cause & Fix| B
    B -->|Diagnosis| A
```

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-kubernetes-agent.git
cd ai-kubernetes-agent
```

### 2. Setup the Backend (FastAPI)
The backend requires Python 3.9+.

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory:
```env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL="openai/gpt-4o-mini"
INSFORGE_URL="your_insforge_url"
INSFORGE_ANON_KEY="your_insforge_anon_key"
```

Start the backend:
```bash
uvicorn main:app --reload
```

### 3. Setup the Frontend (Next.js)
The frontend requires Node.js 18+.

```bash
cd frontend
npm install
```

Create a `.env.local` file in the `frontend` directory:
```env
NEXT_PUBLIC_INSFORGE_URL=your_insforge_url
NEXT_PUBLIC_INSFORGE_ANON_KEY=your_insforge_anon_key
```

Start the frontend:
```bash
npm run dev
```

---

## 🎮 Usage

1. Open your browser and navigate to `http://localhost:3000`.
2. **Log in** or create an account using the InsForge authentication portal.
3. Select your active Kubernetes cluster (e.g., `docker-desktop` or `minikube`) from the dropdown.
4. Click **Engage Investigation**.
5. Watch the real-time agent execution stream as it gathers evidence.
6. Review the **Diagnosis**, **Explanation**, and execute the suggested **Kubectl Command**!

---

## 🛡 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

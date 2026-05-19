# 🛡️ Compliance Intelligence Causal Engine

An advanced AI-powered financial surveillance terminal designed to solve "Alert Fatigue" in Anti-Money Laundering (AML) workflows. This prototype goes beyond static dashboards by implementing algorithmic graph traversal and LLM-driven causal reasoning.
https://jqfystw4wqflzne3uzemnp.streamlit.app/

## 🚀 The Core Problem
Traditional AML systems generate thousands of alerts with a **90-95% false-positive rate**, costing institutions billions in human investigation time. This project shifts the paradigm from simple **detection** to automated **causal explanation**.

## 🧠 Key Engineering Features
* **Algorithmic Graph Traversal:** Utilizes `NetworkX` to execute real-time graph discovery. When an alert is selected, the system mathematically isolates the **Upstream (Funding)** and **Downstream (Exit)** causal chains.
* **Dynamic Subgraph Visualization:** An interactive `Plotly` workspace that visually highlights the flow of illicit funds, using neon color-coding to distinguish between primary threats and auxiliary layers.
* **Live AI Investigator:** Integrated with the **Gemini 1.5 Flash API**. The system passes raw mathematical graph vectors (not just text) to the LLM to generate unique, data-driven compliance narratives.
* **Terminal-Style UX:** A high-density "Operations Command Center" layout built with `Streamlit`, optimized for investigative efficiency without excessive scrolling.

## 🛠️ Tech Stack
- **Language:** Python
- **Interface:** Streamlit
- **Graph Math:** NetworkX
- **Visualization:** Plotly
- **AI Engine:** Google Generative AI (Gemini Pro/Flash)
- **Data Logic:** Pandas & NumPy

## 📂 Project Structure
- `app.py`: The centralized application logic, containing the graph engine and the AI investigator pipeline.
- `requirements.txt`: List of dependencies (streamlit, networkx, plotly, google-generativeai).

## 🚦 How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/yourusername/finance-causal-engine.git](https://github.com/yourusername/finance-causal-engine.git)

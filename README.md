# ◈ OutageEcho — Memory-Powered Incident Intelligence

**Every incident leaves an echo. Make the next response smarter.**

OutageEcho is a Streamlit-based incident intelligence application powered by [Hindsight](https://github.com/vectorize-io/hindsight). It stores historical incident knowledge and uses that knowledge to help investigate new operational issues.

Instead of treating every incident as an isolated event, OutageEcho retrieves relevant past experiences, identifies similarities, and generates context-aware investigation reports.

## ✨ Features

- **Incident Recording:** Store incident details, affected services, severity, root causes, resolutions, and prevention measures.
- **Memory Retrieval:** Retrieve relevant historical incidents from the Hindsight memory bank.
- **AI Investigation:** Generate structured investigation reports using historical organizational knowledge.
- **Incident History:** Search previously recorded incidents using relevant keywords.
- **Context-aware Analysis:** Identify likely causes and reuse previously successful recovery recommendations.
- **Evidence-aware Reporting:** Distinguish historical observations, hypotheses, and information requiring verification.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive dashboard |
| Hindsight | Organizational memory |
| Hindsight Client | Memory API integration |
| Asyncio | Asynchronous operations |

## ⚙️ Setup Instructions (Windows)

### 1. Clone the repository

```powershell
git clone https://github.com/Tejasreemudhiraj/OutageEcho.git
cd OutageEcho
```

### 2. Create and activate virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Hindsight credentials

Create a `.env` file in the project directory:

```env
HINDSIGHT_API_KEY=your_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=outageecho-incidents
```

Replace `your_api_key` with your actual Hindsight API key.

**Important:** Never commit `.env` or expose your API key publicly.

### 5. Run the application

```powershell
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🔄 How OutageEcho Works

1. **Record:** An incident is submitted through the dashboard.
2. **Retain:** Incident information is stored in the Hindsight memory bank.
3. **Recall:** When a new incident occurs, relevant historical experiences are retrieved.
4. **Reflect:** Hindsight uses available organizational memory to generate an investigation report.
5. **Learn:** Previous resolutions and prevention measures can inform future investigations.

## 🧪 Demonstration Scenario

**Historical incident:**

Payment API experienced HTTP 503 errors after a deployment reduced the database connection pool size from 20 to 5.

**Previously recorded resolution:**

Restore the database connection pool size to 20 and restart the affected service.

**New incident:**

Order API experiences HTTP 503 errors, with database connections becoming exhausted after a deployment.

**OutageEcho's investigation:**

The application retrieves similar historical incidents and identifies database connection pool exhaustion as a likely cause. It recommends checking the current configuration and reviewing database connection usage.

The report distinguishes historical similarities from facts that still need verification.

## 📌 Current Limitations

- OutageEcho does not currently perform live infrastructure monitoring.
- It does not automatically execute recovery actions.
- Investigation recommendations require human verification.
- The quality of historical insights depends on the information stored in memory.

## 📚 References

- [Hindsight GitHub Repository](https://github.com/vectorize-io/hindsight)
- [Hindsight Documentation](https://hindsight.vectorize.io/)
- [What is Agent Memory? — Vectorize](https://vectorize.io/what-is-agent-memory)

## 👩‍💻 Project

**OutageEcho — Memory-Powered Incident Intelligence**

Built with Python, Streamlit, and Hindsight.
# 🤖 Multi-Agent Research System

An AI-powered research assistant that automates web research and generates structured research reports using a multi-agent workflow.

The system takes a research topic as input, searches the web for relevant information, extracts content from selected sources, generates a research report, and evaluates the report using a Critic Agent.

## ✨ Features

- **Automated Web Research:** Search the web for relevant information using Tavily.
- **Search Agent:** Discover relevant sources and retrieve search results for a given research topic.
- **Reader Agent:** Extract and process useful information from selected web pages.
- **Research Report Generation:** Generate structured reports with an introduction, key findings, and conclusion.
- **Source References:** Include source URLs in the generated report for reference.
- **Critic Agent:** Evaluate the generated report and provide feedback on its quality.
- **Multi-Agent Workflow:** Coordinate multiple agents to automate the research process.
- **Interactive Interface:** Use the application through a Streamlit web interface.

## 🧠 Architecture

```text id="a9k2x1"
       Research Topic
             |
             v
       Search Agent
             |
             v
      Tavily Search
             |
             v
   Relevant Search Results
             |
             v
       Reader Agent
             |
             v
   BeautifulSoup Scraper
             |
             v
     Extracted Content
             |
             v
     Report Generation
             |
             v
       Critic Agent
             |
             v
      Final Research
           Report
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Streamlit | Interactive web interface |
| LangChain | LLM and agent orchestration |
| Groq | LLM inference |
| Tavily | Web search and source discovery |
| BeautifulSoup | Web page content extraction |
| Requests | HTTP requests |
| Multi-Agent Architecture | Automated research workflow |

## 🚀 Getting Started

### 1. Clone the Repository

```bash id="e5p7zq"
git clone https://github.com/mansiyadav20/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System
```

### 2. Create a Virtual Environment

```bash id="c8j4xv"
python -m venv venv
```

Activate the environment:

**Windows**

```bash id="m2k7pd"
venv\Scripts\activate
```

**Linux / macOS**

```bash id="q6r9wt"
source venv/bin/activate
```

### 3. Install Dependencies

```bash id="n4y8kc"
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your API keys.

```env id="h3v6bs"
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Make sure `.env` is included in `.gitignore` and never commit API keys.

### 5. Run the Application

```bash id="p7x2jd"
streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

## 📌 How to Use

1. Launch the application.
2. Enter a research topic.
3. Start the research process.
4. The Search Agent retrieves relevant web sources.
5. The Reader Agent extracts useful information from selected sources.
6. The system generates a structured research report.
7. The Critic Agent evaluates the generated report.
8. Review the final report and source references.

## 📄 Generated Research Report

The generated report contains:

- Introduction
- Key findings
- Conclusion
- Source references and URLs

The system is designed to reduce the manual effort involved in researching a topic and compiling information from multiple web sources.

## 🎯 Use Cases

- Academic research assistance
- Technology and industry research
- Topic exploration
- Information gathering from web sources
- Automated research report generation
- Preliminary literature and source discovery

## 🌱 Future Improvements

- Iterative report refinement based on Critic feedback
- Research quality evaluation using automated metrics
- More specialized research agents
- Improved source credibility assessment
- Export reports to PDF and Markdown
- Advanced multi-agent coordination

## 👩‍💻 Author

**Mansi Yadav**

AI & Data Science Student | Aspiring AI Engineer

GitHub: [@mansiyadav20](https://github.com/mansiyadav20)

---

⭐ If you find this project useful, consider giving it a star!

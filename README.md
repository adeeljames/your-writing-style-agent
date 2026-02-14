# Personal Writing Style AI Agent

An agentic AI system that analyzes your writing style and generates new content in your exact voice.

## 🚀 Features
- **Style Analysis**: Analyzes tone, structure, vocabulary, and patterns from 3-5 sample articles.
- **Agentic Orchestration**: Built using [Agno](https://agno.ai) (formerly Phidata) for robust agent workflows.
- **Multi-Source Upload**: Support for URLs, text files, and direct pasting.
- **Vector Storage**: Stores style profiles in Pinecone using Voyage AI embeddings.
- **Content Generation**: Generates blog posts, articles, emails, or social posts in your analyzed style using Groq (Llama 3.1 70B).

## 🛠 Tech Stack
- **Framework**: Agno (Agentic Framework)
- **UI**: Streamlit
- **LLM**: Groq (Llama 3.1 70B)
- **Embeddings**: Voyage AI (`voyage-2`)
- **Vector Database**: Pinecone
- **Scraping**: BeautifulSoup4

## 🚦 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/adeeljames/your-writing-style-agent.git
cd your-writing-style-agent
```

## 🎥 Demo Video
A demo video of the agent in action can be found in the repository: `ai content agent.mov`.

### 2. Set up environment variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_key
VOYAGE_API_KEY=your_voyage_key
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=writing-style-db
```

### 3. Install dependencies
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

## 📖 Usage
1. **Upload Samples**: Provide 3-5 writing samples via URL or text files.
2. **Analyze Style**: Run the analysis to generate your unique style profile.
3. **Generate Content**: Input a topic and generate new content matching your voice!

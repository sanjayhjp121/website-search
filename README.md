# Website Search SPA

A single-page application that allows users to search HTML content from websites using semantic search powered by vector embeddings.

## Features

- Input a website URL and search query
- Automatically fetches and parses HTML content
- Splits content into chunks (max 500 tokens each)
- Performs semantic search using Pinecone vector database
- Returns top 10 most relevant matches

## Prerequisites

- Python 3.8 or higher
- Node.js 18 or higher
- Pinecone account (free tier available at https://www.pinecone.io/)

## Setup

### 1. Pinecone Configuration

1. Create a free account at https://www.pinecone.io/
2. Create a new project and get your API key
3. Copy `.env.example` to `.env` in the backend directory:
   ```bash
   cd backend
   cp .env.example .env
   ```
4. Edit `.env` and add your Pinecone API key:
   ```
   PINECONE_API_KEY=your_api_key_here
   PINECONE_ENVIRONMENT=us-east1-gcp
   ```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Start Backend Server

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

The backend API will be available at `http://localhost:8000`

### Start Frontend Server

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. Open the frontend application in your browser
2. Enter a website URL (e.g., `https://example.com`)
3. Enter your search query
4. Click "Search"
5. View the top 10 matching HTML content chunks ranked by relevance

## API Endpoints

### POST `/api/search`
Search for content in a website.

**Request Body:**
```json
{
  "url": "https://example.com",
  "query": "your search query"
}
```

**Response:**
```json
{
  "results": [
    {
      "text": "chunk content...",
      "score": 0.85,
      "url": "https://example.com",
      "token_count": 450
    }
  ]
}
```

### POST `/api/index`
Manually index a website (optional, indexing happens automatically on first search).

**Request Body:**
```json
{
  "url": "https://example.com"
}
```

## Project Structure

```
/
├── frontend/          # Next.js application
│   └── src/app/       # React components and pages
├── backend/           # FastAPI application
│   ├── main.py        # API routes
│   ├── scraper.py     # HTML fetching and parsing
│   ├── chunker.py     # Tokenization and chunking
│   └── vector_db.py   # Pinecone integration
└── README.md
```

## Technologies Used

- **Frontend**: Next.js, React, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python
- **Vector Database**: Pinecone
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **HTML Parsing**: BeautifulSoup
- **Tokenization**: Transformers (BERT tokenizer)


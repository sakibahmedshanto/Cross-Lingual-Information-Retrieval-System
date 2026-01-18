# CLIR System - Cross-Lingual Information Retrieval

A multilingual information retrieval system for Bangla and English news articles.

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Application

```bash
# Start the FastAPI server
python app/main.py
```

The API will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## 🧪 Test Scraping (Phase 1: 1 site, 5 articles)

```bash
# Test scraping 5 articles from The Daily Star
curl "http://localhost:8000/test/scrape?count=5"
```

Or visit in your browser:
```
http://localhost:8000/test/scrape?count=5
```

## 📁 Project Structure

```
.
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── models/              # Pydantic models
│   │   ├── document.py
│   │   └── scraping.py
│   ├── services/            # Business logic
│   │   └── scraper/
│   │       ├── base_scraper.py
│   │       └── english_scrapers.py
│   └── utils/               # Utilities
│       └── logger.py
├── data/                    # Data storage
│   ├── raw/
│   ├── processed/
│   └── index/
├── logs/                    # Application logs
├── requirements.txt
└── README.md
```

## 🔧 Configuration

Edit `.env` file to configure:

```env
# Scraping settings
SCRAPING_DELAY_MIN=2         # Minimum delay between requests (seconds)
SCRAPING_DELAY_MAX=5         # Maximum delay between requests (seconds)
SCRAPING_TIMEOUT=30          # Request timeout (seconds)
SCRAPING_MAX_RETRIES=3       # Number of retries for failed requests
```

## 🛡️ Anti-Blocking Features

- **Random User Agents**: Rotates user agents for each request
- **Request Delays**: Random delays (2-5 seconds) between requests
- **Retry Logic**: Exponential backoff for failed requests
- **Rate Limit Handling**: Automatic handling of 429 errors
- **Session Management**: Persistent sessions with proper headers

## 📊 Current Status

### ✅ Completed
- Project structure setup
- FastAPI application framework
- Data models (Document, Scraping)
- Base scraper with anti-blocking measures
- The Daily Star scraper implementation
- Logging system
- Test endpoint for scraping

### 🔄 In Progress (Phase 1)
- Testing with 1 site, 5 articles

### 📝 Next Steps
- Phase 2: Add 4 more scrapers (5 sites × 5 articles)
- Phase 3: Scale to 50 articles per site
- Implement storage service
- Implement indexing service
- Build full API endpoints

## 🎯 Module A Goals

1. **Phase 1**: 1 site, 5 articles ✅
2. **Phase 2**: 5 sites, 5 articles each (25 total)
3. **Phase 3**: 5 sites, 50 articles each (250 total)
4. **Final**: 10 sites, 250+ articles each (2,500+ per language)

## 📖 API Endpoints

### Current Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /test/scrape?count=5` - Test scraping (Phase 1)

### Planned Endpoints

- `POST /api/v1/scraping/start` - Start scraping job
- `GET /api/v1/scraping/status/{job_id}` - Check job status
- `GET /api/v1/documents` - List documents
- `POST /api/v1/index/build` - Build index

## 🐛 Debugging

View logs in real-time:
```bash
tail -f logs/clir.log
```

## ⚠️ Important Notes

- Always respect robots.txt
- Use delays between requests to avoid IP blocks
- Monitor logs for errors
- Start small and scale gradually

## 📚 Technologies Used

- **FastAPI**: Modern web framework
- **BeautifulSoup**: HTML parsing
- **Requests**: HTTP client with session management
- **Fake-UserAgent**: User agent rotation
- **Loguru**: Advanced logging
- **Pydantic**: Data validation

## 👥 Team

Data Mining - CSE 4739  
Module A: Dataset Construction & Indexing

---

**Status**: Phase 1 Implementation Complete 🎉
**Next**: Test with 5 articles from The Daily Star

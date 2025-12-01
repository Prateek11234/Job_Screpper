# Job Portal Scraper

A beautiful web application that scrapes jobs from multiple job portals (Naukri and Indeed) and stores them in a local vector database for easy searching and browsing.

## Features

- 🔍 **Multi-Portal Scraping**: Scrapes jobs from Naukri and Indeed
- 💾 **Vector Database**: Stores jobs in ChromaDB for semantic search
- 🎨 **Beautiful UI**: Modern, responsive design with gradient backgrounds
- 🔎 **Smart Search**: Search stored jobs using semantic search
- 📊 **Statistics**: View total number of jobs stored
- 📱 **Responsive**: Works on desktop, tablet, and mobile devices

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the Flask server:**
   ```bash
   python app.py
   ```

2. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

3. **Scrape Jobs:**
   - Enter a job title/keyword (e.g., "Python Developer")
   - Optionally enter a location
   - Set the maximum number of results
   - Click "Scrape Jobs"

4. **Search Stored Jobs:**
   - Enter a search query in the "Search Stored Jobs" section
   - Click "Search Database" to find relevant jobs using semantic search

5. **View Jobs:**
   - All scraped jobs are displayed in beautiful cards
   - Switch between grid and list view
   - Click "View Job" to open the original job posting

## Project Structure

```
job/
├── app.py              # Flask backend application
├── scraper.py          # Web scrapers for job portals
├── vector_db.py        # Vector database management
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Frontend HTML
├── static/
│   ├── style.css       # Styling
│   └── script.js       # Frontend JavaScript
└── chroma_db/          # Vector database storage (created automatically)
```

## Technologies Used

- **Backend**: Flask (Python)
- **Scraping**: BeautifulSoup4, Requests
- **Vector Database**: ChromaDB
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with gradients and animations

## Notes

- The scrapers include fallback sample data for demonstration purposes
- Real scraping may require handling anti-bot measures from job portals
- The vector database is stored locally in the `chroma_db` directory
- Jobs are stored with metadata for easy searching and filtering

## Troubleshooting

- If scraping fails, the app will use sample data for demonstration
- Make sure all dependencies are installed correctly
- Check that port 5000 is not already in use
- For production use, consider adding rate limiting and proper error handling

## License

This project is for educational purposes.


from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from scraper import scrape_jobs
from vector_db import JobVectorDB
import os

app = Flask(__name__)
CORS(app)

# Initialize vector database
db = JobVectorDB()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/scrape', methods=['POST'])
def scrape():
    """Scrape jobs from portals"""
    try:
        data = request.json
        query = data.get('query', 'Software Developer')
        location = data.get('location', '')
        max_results = int(data.get('max_results', 20))
        
        # Scrape jobs
        jobs = scrape_jobs(query, location, max_results)
        
        # Store in vector database
        db.add_jobs(jobs)
        
        return jsonify({
            'success': True,
            'jobs': jobs,
            'count': len(jobs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs from database"""
    try:
        limit = int(request.args.get('limit', 100))
        jobs = db.get_all_jobs(limit)
        
        return jsonify({
            'success': True,
            'jobs': jobs,
            'count': len(jobs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/search', methods=['POST'])
def search_jobs():
    """Search jobs using semantic search"""
    try:
        data = request.json
        query = data.get('query', '')
        n_results = int(data.get('n_results', 10))
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Query is required'
            }), 400
        
        jobs = db.search_jobs(query, n_results)
        
        return jsonify({
            'success': True,
            'jobs': jobs,
            'count': len(jobs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    try:
        stats = db.get_stats()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/clear', methods=['POST'])
def clear_database():
    """Clear the database"""
    try:
        db.clear_database()
        return jsonify({
            'success': True,
            'message': 'Database cleared successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)


"""
Rank Tracker - Unified Deployment Application
Full-stack Flask application with integrated frontend dashboard
"""

import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory, render_template
from flask_cors import CORS
import requests
import json
import base64

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
CORS(app)

# Configuration
DATABASE = 'rank_tracker.db'
DATAFORSEO_USERNAME = 'info@exactfunnel.com'
DATAFORSEO_PASSWORD = '664909de6efb8172'
DATAFORSEO_BASE_URL = 'https://api.dataforseo.com/v3'

# Database helper functions
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    conn = get_db_connection()
    
    # Create tables
    conn.execute('''
        CREATE TABLE IF NOT EXISTS domains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain_name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS keywords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain_id INTEGER NOT NULL,
            keyword TEXT NOT NULL,
            language_code TEXT DEFAULT 'en',
            location_code INTEGER DEFAULT 2840,
            device TEXT DEFAULT 'desktop',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (domain_id) REFERENCES domains (id) ON DELETE CASCADE,
            UNIQUE(domain_id, keyword, language_code, location_code, device)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS rankings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword_id INTEGER NOT NULL,
            check_date DATE NOT NULL,
            position INTEGER,
            url TEXT,
            etv REAL DEFAULT 0,
            impressions_etv REAL DEFAULT 0,
            estimated_paid_traffic_cost REAL DEFAULT 0,
            clickstream_etv REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (keyword_id) REFERENCES keywords (id) ON DELETE CASCADE,
            UNIQUE(keyword_id, check_date)
        )
    ''')
    
    conn.commit()
    conn.close()

# DataForSEO API helper
def call_dataforseo_api(endpoint, method='GET', data=None):
    """Call DataForSEO API with authentication"""
    auth_string = f"{DATAFORSEO_USERNAME}:{DATAFORSEO_PASSWORD}"
    auth_bytes = auth_string.encode('ascii')
    auth_base64 = base64.b64encode(auth_bytes).decode('ascii')
    
    headers = {
        'Authorization': f'Basic {auth_base64}',
        'Content-Type': 'application/json'
    }
    
    url = f"{DATAFORSEO_BASE_URL}{endpoint}"
    
    try:
        if method == 'POST':
            response = requests.post(url, headers=headers, json=data, timeout=30)
        else:
            response = requests.get(url, headers=headers, timeout=30)
        
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {'error': str(e)}

# Routes - Frontend
@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('static', filename)

# Routes - API
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': os.path.exists(DATABASE),
        'version': '1.0.0'
    })

@app.route('/api/domains', methods=['GET', 'POST'])
def manage_domains():
    """Get all domains or create a new domain"""
    if request.method == 'GET':
        conn = get_db_connection()
        domains = conn.execute('SELECT * FROM domains ORDER BY created_at DESC').fetchall()
        conn.close()
        
        return jsonify({
            'success': True,
            'domains': [dict(d) for d in domains]
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        domain_name = data.get('domain_name')
        
        if not domain_name:
            return jsonify({'success': False, 'error': 'domain_name is required'}), 400
        
        try:
            conn = get_db_connection()
            cursor = conn.execute(
                'INSERT INTO domains (domain_name) VALUES (?)',
                (domain_name,)
            )
            domain_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return jsonify({
                'success': True,
                'domain_id': domain_id,
                'message': f'Domain {domain_name} added successfully'
            })
        except sqlite3.IntegrityError:
            return jsonify({'success': False, 'error': 'Domain already exists'}), 400

@app.route('/api/domains/<int:domain_id>', methods=['GET', 'DELETE'])
def manage_domain(domain_id):
    """Get or delete a specific domain"""
    conn = get_db_connection()
    
    if request.method == 'GET':
        domain = conn.execute('SELECT * FROM domains WHERE id = ?', (domain_id,)).fetchone()
        conn.close()
        
        if not domain:
            return jsonify({'success': False, 'error': 'Domain not found'}), 404
        
        return jsonify({
            'success': True,
            'domain': dict(domain)
        })
    
    elif request.method == 'DELETE':
        conn.execute('DELETE FROM domains WHERE id = ?', (domain_id,))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Domain deleted successfully'
        })

@app.route('/api/keywords', methods=['POST'])
def add_keyword():
    """Add a single keyword to a domain"""
    data = request.get_json()
    domain_id = data.get('domain_id')
    keyword = data.get('keyword')
    language_code = data.get('language_code', 'en')
    location_code = data.get('location_code', 2840)
    device = data.get('device', 'desktop')
    
    if not domain_id or not keyword:
        return jsonify({'success': False, 'error': 'domain_id and keyword are required'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.execute(
            'INSERT INTO keywords (domain_id, keyword, language_code, location_code, device) VALUES (?, ?, ?, ?, ?)',
            (domain_id, keyword, language_code, location_code, device)
        )
        keyword_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'keyword_id': keyword_id,
            'message': f'Keyword "{keyword}" added successfully'
        })
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'error': 'Keyword already exists for this domain'}), 400

@app.route('/api/keywords/bulk', methods=['POST'])
def add_keywords_bulk():
    """Add multiple keywords to a domain"""
    data = request.get_json()
    domain_id = data.get('domain_id')
    keywords = data.get('keywords', [])
    language_code = data.get('language_code', 'en')
    location_code = data.get('location_code', 2840)
    device = data.get('device', 'desktop')
    
    if not domain_id or not keywords:
        return jsonify({'success': False, 'error': 'domain_id and keywords are required'}), 400
    
    conn = get_db_connection()
    added = 0
    skipped = 0
    
    for keyword in keywords:
        try:
            conn.execute(
                'INSERT INTO keywords (domain_id, keyword, language_code, location_code, device) VALUES (?, ?, ?, ?, ?)',
                (domain_id, keyword, language_code, location_code, device)
            )
            added += 1
        except sqlite3.IntegrityError:
            skipped += 1
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'added': added,
        'skipped': skipped,
        'message': f'Added {added} keywords, skipped {skipped} duplicates'
    })

@app.route('/api/domains/<int:domain_id>/keywords', methods=['GET'])
def get_domain_keywords(domain_id):
    """Get all keywords for a domain"""
    conn = get_db_connection()
    keywords = conn.execute(
        'SELECT * FROM keywords WHERE domain_id = ? ORDER BY created_at DESC',
        (domain_id,)
    ).fetchall()
    conn.close()
    
    return jsonify({
        'success': True,
        'keywords': [dict(k) for k in keywords]
    })

@app.route('/api/domains/<int:domain_id>/rankings', methods=['GET'])
def get_domain_rankings(domain_id):
    """Get latest rankings for all keywords in a domain"""
    conn = get_db_connection()
    
    # Get keywords with their latest rankings
    query = '''
        SELECT 
            k.id as keyword_id,
            k.keyword,
            k.language_code,
            k.location_code,
            k.device,
            r.check_date,
            r.position,
            r.url,
            r.etv,
            r.impressions_etv
        FROM keywords k
        LEFT JOIN rankings r ON k.id = r.keyword_id
        WHERE k.domain_id = ?
        AND (r.id IS NULL OR r.id IN (
            SELECT MAX(id) FROM rankings WHERE keyword_id = k.id GROUP BY keyword_id
        ))
        ORDER BY k.keyword
    '''
    
    rankings = conn.execute(query, (domain_id,)).fetchall()
    conn.close()
    
    return jsonify({
        'success': True,
        'rankings': [dict(r) for r in rankings]
    })

@app.route('/api/domains/<int:domain_id>/rankings/fetch', methods=['POST'])
def fetch_live_rankings(domain_id):
    """Fetch live rankings from DataForSEO"""
    conn = get_db_connection()
    
    # Get domain
    domain = conn.execute('SELECT * FROM domains WHERE id = ?', (domain_id,)).fetchone()
    if not domain:
        conn.close()
        return jsonify({'success': False, 'error': 'Domain not found'}), 404
    
    domain_name = domain['domain_name']
    
    # Get keywords
    keywords = conn.execute('SELECT * FROM keywords WHERE domain_id = ?', (domain_id,)).fetchall()
    if not keywords:
        conn.close()
        return jsonify({'success': False, 'error': 'No keywords found for this domain'}), 400
    
    # Prepare DataForSEO request
    tasks = []
    for kw in keywords:
        tasks.append({
            "keyword": kw['keyword'],
            "language_code": kw['language_code'],
            "location_code": kw['location_code'],
            "device": kw['device'],
            "depth": 100
        })
    
    # Call DataForSEO API
    response = call_dataforseo_api('/serp/google/organic/live/advanced', 'POST', tasks)
    
    if 'error' in response:
        conn.close()
        return jsonify({'success': False, 'error': response['error']}), 500
    
    # Process results
    check_date = datetime.now().date().isoformat()
    rankings_saved = 0
    
    if response.get('tasks'):
        for i, task in enumerate(response['tasks']):
            if task.get('result') and len(task['result']) > 0:
                result = task['result'][0]
                items = result.get('items', [])
                
                keyword_id = keywords[i]['id']
                position = None
                url = None
                etv = 0
                
                # Find domain position
                for idx, item in enumerate(items, 1):
                    if domain_name in item.get('domain', ''):
                        position = idx
                        url = item.get('url', '')
                        etv = item.get('etv', 0)
                        break
                
                # Save ranking
                try:
                    conn.execute(
                        'INSERT OR REPLACE INTO rankings (keyword_id, check_date, position, url, etv) VALUES (?, ?, ?, ?, ?)',
                        (keyword_id, check_date, position, url, etv)
                    )
                    rankings_saved += 1
                except Exception as e:
                    print(f"Error saving ranking: {e}")
    
    conn.commit()
    
    # Update domain last_updated
    conn.execute('UPDATE domains SET last_updated = ? WHERE id = ?', (datetime.now(), domain_id))
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'rankings_saved': rankings_saved,
        'message': f'Fetched and saved {rankings_saved} rankings'
    })

@app.route('/api/domains/<int:domain_id>/dashboard', methods=['GET'])
def get_domain_dashboard(domain_id):
    """Get comprehensive dashboard data for a domain"""
    conn = get_db_connection()
    
    # Get domain info
    domain = conn.execute('SELECT * FROM domains WHERE id = ?', (domain_id,)).fetchone()
    if not domain:
        conn.close()
        return jsonify({'success': False, 'error': 'Domain not found'}), 404
    
    # Get keyword count
    keyword_count = conn.execute('SELECT COUNT(*) as count FROM keywords WHERE domain_id = ?', (domain_id,)).fetchone()['count']
    
    # Get latest rankings with positions
    latest_rankings = conn.execute('''
        SELECT 
            k.keyword,
            r.position,
            r.etv,
            r.check_date
        FROM keywords k
        LEFT JOIN rankings r ON k.id = r.keyword_id
        WHERE k.domain_id = ?
        AND (r.id IS NULL OR r.id IN (
            SELECT MAX(id) FROM rankings WHERE keyword_id = k.id GROUP BY keyword_id
        ))
        ORDER BY r.position ASC NULLS LAST
    ''', (domain_id,)).fetchall()
    
    # Calculate metrics
    total_etv = sum(r['etv'] or 0 for r in latest_rankings)
    ranked_keywords = sum(1 for r in latest_rankings if r['position'] is not None)
    
    # Position distribution
    pos_distribution = {
        'pos_1': 0,
        'pos_2_3': 0,
        'pos_4_10': 0,
        'pos_11_20': 0,
        'pos_21_50': 0,
        'pos_51_100': 0
    }
    
    for r in latest_rankings:
        pos = r['position']
        if pos == 1:
            pos_distribution['pos_1'] += 1
        elif pos in [2, 3]:
            pos_distribution['pos_2_3'] += 1
        elif 4 <= pos <= 10:
            pos_distribution['pos_4_10'] += 1
        elif 11 <= pos <= 20:
            pos_distribution['pos_11_20'] += 1
        elif 21 <= pos <= 50:
            pos_distribution['pos_21_50'] += 1
        elif 51 <= pos <= 100:
            pos_distribution['pos_51_100'] += 1
    
    conn.close()
    
    return jsonify({
        'success': True,
        'domain': dict(domain),
        'metrics': {
            'total_keywords': keyword_count,
            'ranked_keywords': ranked_keywords,
            'total_etv': round(total_etv, 2),
            'position_distribution': pos_distribution
        },
        'top_keywords': [dict(r) for r in latest_rankings[:10]]
    })

@app.route('/api/domains/<int:domain_id>/visibility', methods=['GET'])
def get_domain_visibility(domain_id):
    """Get visibility trend data for charts"""
    days = request.args.get('days', 30, type=int)
    
    conn = get_db_connection()
    
    visibility_data = conn.execute('''
        SELECT 
            r.check_date,
            SUM(r.etv) as total_etv,
            COUNT(DISTINCT r.keyword_id) as ranked_keywords,
            AVG(CASE WHEN r.position IS NOT NULL THEN r.position END) as avg_position
        FROM rankings r
        JOIN keywords k ON r.keyword_id = k.id
        WHERE k.domain_id = ?
        GROUP BY r.check_date
        ORDER BY r.check_date DESC
        LIMIT ?
    ''', (domain_id, days)).fetchall()
    
    conn.close()
    
    return jsonify({
        'success': True,
        'visibility_trend': [dict(v) for v in visibility_data]
    })

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Get port from environment or use 10000 (Render default)
    port = int(os.environ.get('PORT', 10000))
    
    # Run the app
    app.run(host='0.0.0.0', port=port, debug=False)

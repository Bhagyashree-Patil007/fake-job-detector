# app.py
# Main Flask application

from flask import Flask, render_template, request, jsonify
from utils.checker import analyze_job
from utils.database import save_result, get_recent_jobs, get_stats
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route('/')
def home():
    """Home page — show the input form"""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Takes job text from form
    Analyzes it
    Shows result
    """
    job_text = request.form.get('job_text', '')
    
    if not job_text or len(job_text) < 20:
        return render_template(
            'index.html',
            error="Please paste a longer job description (at least 20 characters)"
        )
    
    # Run analysis
    result = analyze_job(job_text)
    
    # Save to MongoDB
    try:
        save_result(result.copy())
    except Exception as e:
        print(f"Could not save to DB: {e}")
    
    return render_template('result.html', result=result)


@app.route('/history')
def history():
    """Show recent job analyses"""
    jobs = get_recent_jobs(20)
    return render_template('history.html', jobs=jobs)


@app.route('/stats')
def stats():
    """Show statistics"""
    data = get_stats()
    return jsonify(data)


if __name__ == '__main__':
    print("🚀 Starting Fake Job Detector...")
    print("📱 Open: http://127.0.0.1:5000")
    app.run(debug=True)
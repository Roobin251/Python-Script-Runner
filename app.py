from flask import Flask, render_template, request, jsonify, send_file
import os
from runner import execute_script
from logger import get_log_file_path, clear_logs
from data_manager import list_files, get_file_path
from db import init_db, add_task, get_all_tasks, get_history
from scheduler import start_scheduler

app = Flask(__name__)

# Initialize DB and Scheduler
init_db()
start_scheduler()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run_script():
    data = request.json
    script_content = data.get('script')
    
    if not script_content:
        return jsonify({"error": "No script provided"}), 400
        
    result = execute_script(script_content)
    return jsonify(message="Execution complete", result=result)

# --- Task API Routes ---
@app.route('/api/tasks', methods=['GET'])
def list_tasks():
    tasks = get_all_tasks()
    return jsonify(tasks=tasks)

@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.json
    title = data.get('title')
    script = data.get('script')
    schedule_time = data.get('time') # Expected format: YYYY-MM-DD HH:MM
    
    if not title or not script or not schedule_time:
         return jsonify({"error": "Missing fields"}), 400
         
    # Basic validation/formatting could go here
    add_task(title, script, schedule_time)
    return jsonify({"message": "Task scheduled"})

@app.route('/api/history', methods=['GET'])
def task_history():
    history = get_history()
    return jsonify(history=history)

# -----------------------

@app.route('/logs')
def get_logs():
    log_path = get_log_file_path()
    if os.path.exists(log_path):
        with open(log_path, 'r') as f:
            content = f.read()
        return jsonify(logs=content)
    return jsonify(logs="")

@app.route('/clear_logs', methods=['POST'])
def clear_application_logs():
    clear_logs()
    return jsonify(message="Logs cleared")

@app.route('/data')
def get_data_files():
    files = list_files()
    return jsonify(files=files)

@app.route('/download/<path:filename>')
def download_file(filename):
    # Note: filename here is just the basename from the UI usually, 
    # but we should use our data manager to get the safe path
    try:
        file_path = get_file_path(filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({"error": "File not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Initialize logs on start
    clear_logs()
    # Note: We disable Flask's reloader because it spawns two processes, 
    # which would duplicate our scheduler.
    app.run(debug=True, use_reloader=False, port=5000)

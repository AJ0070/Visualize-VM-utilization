from flask import Flask, render_template, jsonify
import random
from datetime import datetime, timedelta
import psutil
import json
import os

app = Flask(__name__)

# Configuration
TIME_WINDOW = 24  # hours
DATA_POINTS = 24   # data points to generate

# Generate time series data
def generate_time_series():
    now = datetime.now()
    time_series = [(now - timedelta(hours=i)).strftime('%H:%M') for i in range(TIME_WINDOW-1, -1, -1)]
    return time_series

# Generate simulated VM metrics
def generate_vm_metrics():
    time_series = generate_time_series()
    
    # Generate realistic CPU and Memory data with some randomness
    cpu_usage = [random.uniform(10, 90) for _ in range(DATA_POINTS)]
    memory_usage = [random.uniform(20, 85) for _ in range(DATA_POINTS)]
    
    # Generate cost data based on usage (higher usage = higher cost)
    base_cost = 0.05  # base cost per hour
    cost_per_hour = [base_cost * (1 + cpu/100 + mem/200) for cpu, mem in zip(cpu_usage, memory_usage)]
    
    return {
        'time': time_series,
        'cpu': [round(x, 2) for x in cpu_usage],
        'memory': [round(x, 2) for x in memory_usage],
        'cost': [round(x, 2) for x in cost_per_hour]
    }

# Get system metrics (if psutil is available)
def get_system_metrics():
    try:
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent
        }
    except:
        return None

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/metrics')
def get_metrics():
    metrics = generate_vm_metrics()
    system_metrics = get_system_metrics()
    
    # Calculate insights
    max_cpu_idx = metrics['cpu'].index(max(metrics['cpu']))
    max_mem_idx = metrics['memory'].index(max(metrics['memory']))
    
    insights = {
        'peak_cpu': {
            'value': metrics['cpu'][max_cpu_idx],
            'time': metrics['time'][max_cpu_idx]
        },
        'peak_memory': {
            'value': metrics['memory'][max_mem_idx],
            'time': metrics['time'][max_mem_idx]
        },
        'avg_cpu': round(sum(metrics['cpu']) / len(metrics['cpu']), 2),
        'avg_memory': round(sum(metrics['memory']) / len(metrics['memory']), 2),
        'total_cost': round(sum(metrics['cost']), 2),
        'system': system_metrics
    }
    
    return jsonify({
        'metrics': metrics,
        'insights': insights
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)

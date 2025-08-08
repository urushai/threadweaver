import threading
import time
from flask import Flask, jsonify, request, send_from_directory
import networkx as nx
import json
import os

app = Flask(__name__)

GRAPH_FILE = 'graph_data.json'
LOCK = threading.Lock()
graph = nx.Graph()

def load_graph():
    global graph
    if os.path.exists(GRAPH_FILE):
        with open(GRAPH_FILE, 'r') as f:
            data = json.load(f)
            graph = nx.node_link_graph(data)
    else:
        graph.clear()

def save_graph():
    with LOCK:
        data = nx.node_link_data(graph)
        with open(GRAPH_FILE, 'w') as f:
            json.dump(data, f)

def auto_update_graph():
    while True:
        time.sleep(60)  # Update every 60 seconds
        with LOCK:
            # TODO: Update graph logic here
            pass
        save_graph()

@app.route('/')
def serve_frontend():
    return send_from_directory('.', 'index.html')

@app.route('/graph')
def get_graph():
    with LOCK:
        data = nx.node_link_data(graph)
    return jsonify(data)

@app.route('/search')
def search_nodes():
    query = request.args.get('q', '').lower()
    with LOCK:
        results = [n for n in graph.nodes if query in str(n).lower()]
    return jsonify(results)

@app.route('/analyze')
def analyze_graph():
    with LOCK:
        num_nodes = graph.number_of_nodes()
        num_edges = graph.number_of_edges()
        degrees = dict(graph.degree())
    analysis = {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'degrees': degrees
    }
    return jsonify(analysis)

@app.route('/refresh', methods=['POST'])
def refresh_graph():
    with LOCK:
        # TODO: logic to refresh graph from source
        pass
    save_graph()
    return jsonify({'status': 'Graph refreshed'})

if __name__ == '__main__':
    load_graph()
    updater = threading.Thread(target=auto_update_graph, daemon=True)
    updater.start()
    app.run(host='0.0.0.0', port=5000)

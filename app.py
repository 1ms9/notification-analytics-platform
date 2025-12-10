from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import json

app = Flask(__name__)
CORS(app)

# Load data
df = pd.read_csv('notification_data.csv')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""
    stats = {
        'total_events': len(df),
        'delivery_rate': (df['Delivered_YN'] == 'Y').sum() / len(df) * 100,
        'retry_rate': (df['Retry_YN'] == 'Y').sum() / len(df) * 100,
        'event_types': df['Event_Type'].nunique(),
        'channels': df['Intended_Channel'].nunique()
    }
    return jsonify(stats)

@app.route('/api/events', methods=['GET'])
def get_events():
    """Get all events with optional filtering"""
    channel = request.args.get('channel')
    event_type = request.args.get('event_type')

    filtered_df = df.copy()
    if channel:
        filtered_df = filtered_df[filtered_df['Intended_Channel'] == channel]
    if event_type:
        filtered_df = filtered_df[filtered_df['Event_Type'] == event_type]

    return jsonify(filtered_df.to_dict('records'))

@app.route('/api/channel-performance', methods=['GET'])
def channel_performance():
    """Get performance metrics by channel"""
    perf = df.groupby('Intended_Channel').agg({
        'Delivered_YN': lambda x: (x == 'Y').sum() / len(x) * 100,
        'Customer_ID': 'count'
    }).reset_index()
    perf.columns = ['channel', 'delivery_rate', 'total_events']
    return jsonify(perf.to_dict('records'))

@app.route('/api/event-distribution', methods=['GET'])
def event_distribution():
    """Get event type distribution"""
    dist = df['Event_Type'].value_counts().reset_index()
    dist.columns = ['event_type', 'count']
    return jsonify(dist.to_dict('records'))

@app.route('/api/customer-actions', methods=['GET'])
def customer_actions():
    """Get customer action breakdown"""
    actions = df['Customer_Action'].value_counts().reset_index()
    actions.columns = ['action', 'count']
    return jsonify(actions.to_dict('records'))

@app.route('/api/retry-analysis', methods=['GET'])
def retry_analysis():
    """Analyze retry effectiveness"""
    retry_data = df.groupby('Delivery_Retry_Score').agg({
        'Delivered_YN': lambda x: (x == 'Y').sum() / len(x) * 100,
        'Customer_ID': 'count'
    }).reset_index()
    retry_data.columns = ['retry_score', 'delivery_rate', 'count']
    return jsonify(retry_data.to_dict('records'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)

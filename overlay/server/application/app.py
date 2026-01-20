#!/usr/bin/env python3
import os
import json
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

GPIO_COUNT = 20
STATE_FILE = "/tmp/gpio_state.json"
COMMAND_FILE = "/tmp/gpio_command"

def get_gpio_state():
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {"gpios": [0] * GPIO_COUNT, "running": False}

def send_command(cmd):
    try:
        with open(COMMAND_FILE, 'w') as f:
            json.dump(cmd, f)
        return True
    except:
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    return jsonify(get_gpio_state())

@app.route('/api/start', methods=['POST'])
def api_start():
    send_command({"command": "start"})
    return jsonify({"status": "ok"})

@app.route('/api/stop', methods=['POST'])
def api_stop():
    send_command({"command": "stop"})
    return jsonify({"status": "ok"})

@app.route('/api/pattern/<pattern>', methods=['POST'])
def api_pattern(pattern):
    send_command({"command": "pattern", "pattern": pattern})
    return jsonify({"status": "ok"})

@app.route('/api/toggle/<int:gpio_id>', methods=['POST'])
def api_toggle(gpio_id):
    send_command({"command": "toggle", "gpio": gpio_id})
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=False)
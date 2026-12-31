import os
from app import create_app
from app.extensions import socketio

app = create_app()

if __name__ == '__main__':
    host = os.getenv('BACKEND_HOST', '0.0.0.0')
    port = int(os.getenv('BACKEND_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', '1') == '1'
    
    print(f"==================================================")
    print(f"  Starting EcoTrace Backend Server on {host}:{port}")
    print(f"  API endpoint: http://localhost:{port}/api/v1/health")
    print(f"==================================================")
    
    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


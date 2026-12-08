import sys
from app import create_app

port = int(sys.argv[1]) if len(sys.argv) > 1 else 5001
app = create_app(port)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=port, debug=False)

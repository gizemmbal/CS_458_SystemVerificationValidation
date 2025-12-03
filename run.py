import argparse
from src.app import create_app

app = create_app()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Flask app with optional SSL")
    parser.add_argument(
        "--local",
        action="store_true",
        help="Run the server locally",
    )
    args = parser.parse_args()

    if args.local:
        app.run(
            host="127.0.0.1",
            port=5001,
            debug=True,
        )
    else:
        app.run(
            host="0.0.0.0",
            port=5001,
            debug=False,
        )

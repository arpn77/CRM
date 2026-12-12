"""Development entry point.

Start the CRM with:
    python run.py

For production, use a WSGI server such as Waitress or Gunicorn and run
`app:create_app()` imported from the `app` package.
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config["DEBUG"])

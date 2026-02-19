#!/usr/bin/env python3
"""
Entry point for the ERP Purchase Order application
Run with: python -m backend.app
"""

from backend.app import create_app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="127.0.0.1", port=5000)

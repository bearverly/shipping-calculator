"""
Vercel serverless entry point.

Vercel's @vercel/python runtime looks for a module-level `app` variable
(any WSGI callable works). We import the existing Flask app unchanged
from the project root.
"""
import os
import sys

# Add project root to the Python path so we can import the Flask app
# that lives one directory up from this file.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from app import app  # noqa: E402  Flask WSGI app -- Vercel picks this up

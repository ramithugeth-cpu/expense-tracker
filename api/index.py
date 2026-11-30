"""Vercel Python serverless entry point.
සියලු requests app.py එකේ Flask app එකට යවනවා.
"""
import os
import sys

# app.py තියෙන්නේ project root එකේ — api/ folder එකෙන් import කරන්න path එක දානවා
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402

# Vercel එකට ඕන variable එක
app_entry = app

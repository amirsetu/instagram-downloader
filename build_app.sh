#!/bin/bash
set -e

echo "Installing dependencies..."
pip install instaloader py2app

echo "Building Mac app..."
python setup.py py2app

echo ""
echo "Done! Your app is at: dist/Instagram Downloader.app"
echo "Drag it to your Applications folder to install."
open dist/

#!/usr/bin/env python3
"""
🚀 FIXED Social Media Video Downloader API - No Chrome Errors
✅ Full HD | No Watermark | Docker/Railway Ready
"""

import os
import uuid
import glob
import logging
from pathlib import Path

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import yt_dlp

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = '/tmp/videos'
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

CORS(app)
limiter = Limiter(key_func=get_remote_address, app=app)

class VideoDownloader:
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    def detect_platform(self, url: str) -> str:
        url = url.lower()
        if any(x in url for x in ['youtube.com', 'youtu.be']): return 'youtube'
        if 'tiktok.com' in url: return 'tiktok'
        if 'instagram.com' in url: return 'instagram'
        if 'facebook.com' in url: return 'facebook'
        return 'generic'
    
    def get_options(self, url: str) -> dict:
        opts = {
            'format': 'bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4]',

            'outtmpl': f"{app.config['UPLOAD_FOLDER']}/{uuid.uuid4().hex}_%(id)s.%(ext)s",
            'merge_output_format': 'mp4',
            'http_headers': self.HEADERS,
            'noplaylist': True,
            'quiet': True,
            
            'cookiefile': None,
            'extractor_retries': 2,
            'no_check_certificate': False,
            
            'extractor_args': {
                'youtube': {'skip': ['hls', 'dash']},
                'instagram': {'bypass_login': True},
                'tiktok': {'include': 'video,no_watermark'}
            }
        }
        return opts
    
    def download(self, url: str) -> dict:
        try:
            opts = self.get_options(url)
            
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
            files = glob.glob(f"{app.config['UPLOAD_FOLDER']}/*.mp4")
            if files:
                latest = max(files, key=os.path.getctime)
                return {
                    'success': True,
                    'path': latest,
                    'title': info.get('title', 'video')
                }
            return {'success': False, 'error': 'No file'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)[:100]}

downloader = VideoDownloader()

# ✅ NEW ROUTE – Browser ke liye
@app.route('/')
def home():
    return jsonify({
        "status": "API is running",
        "endpoint": "/api/download (POST)",
        "usage": {"url": "video link"}
    })

@app.route('/api/download', methods=['POST'])
@limiter.limit("10/minute")
def download():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL required'}), 400
    
    result = downloader.download(url)
    if result['success']:
        return send_file(result['path'], as_attachment=True, download_name=f"{result['title']}.mp4")
    return jsonify(result), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

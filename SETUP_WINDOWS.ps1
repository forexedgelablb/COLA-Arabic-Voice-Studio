$ErrorActionPreference = 'Stop'
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Write-Host 'Install FFmpeg separately and ensure ffmpeg is on PATH.'
Write-Host 'Run: python render_episode.py --backend edge --output output/pilot'

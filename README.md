name: Build Windows EXE

on:
  workflow_dispatch:
  push:
    branches: [ "main" ]

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.8.10"
          architecture: "x64"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install "yt-dlp>=2024.11.04" "pyinstaller<6.0"

      - name: Download FFmpeg for MP3 conversion
        shell: pwsh
        run: |
          $url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
          Invoke-WebRequest -Uri $url -OutFile "ffmpeg.zip"
          Expand-Archive -Path "ffmpeg.zip" -DestinationPath "ffmpeg_extract" -Force
          $exe = Get-ChildItem -Path "ffmpeg_extract" -Filter "ffmpeg.exe" -Recurse | Select-Object -First 1
          Copy-Item $exe.FullName -Destination "dist/ffmpeg.exe" -Force

      - name: Build EXE
        run: |
          pyinstaller --noconfirm --onefile --windowed --distpath dist downloader.py

      - name: Upload EXE and FFmpeg artifact
        uses: actions/upload-artifact@v4
        with:
          name: Windows-Downloader-Win81
          path: |
            dist/downloader.exe
            dist/ffmpeg.exe

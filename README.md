name: Build Windows 32-bit EXE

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
          architecture: "x86"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install "yt-dlp>=2024.11.04" "pyinstaller<6.0"

      - name: Build 32-bit EXE
        run: |
          pyinstaller --noconfirm --onefile --windowed --distpath dist downloader.py

      - name: Upload 32-bit EXE artifact
        uses: actions/upload-artifact@v4
        with:
          name: Windows-Downloader-Win81-32bit
          path: dist/downloader.exe

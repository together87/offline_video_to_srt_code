# Offline Video to SRT

## Goal
This project can be developed, run, and built fully offline.

## Requirements
- Python 3.11
- Platform-specific wheelhouse
- Local FFmpeg
- Local faster-whisper model

## Windows offline setup
1. Install Python 3.11
2. Run `dev_setup_windows.bat`
3. Run `run_windows.bat`
4. Run `build_windows.bat`

## Linux offline setup
1. Install Python 3.11
2. Run `./dev_setup_linux.sh`
3. Run `./run_linux.sh`
4. Run `./build_linux.sh`

## Notes
- Windows wheelhouse and Linux wheelhouse are separate.
- Final app bundle is under `dist/OfflineVideoToSRT/`.
- The entire `dist/OfflineVideoToSRT/` folder must be copied together.
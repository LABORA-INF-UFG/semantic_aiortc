FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && \
    apt-get install -y libavdevice-dev libavfilter-dev libopus-dev libvpx-dev pkg-config libsrtp2-dev ffmpeg

# Install Python dependencies
RUN python3 -m pip install opencv-python==4.11.0.86 pillow==11.1.0 yt-dlp==2025.3.31 setuptools==75.8.0

# Set up workspace
WORKDIR /workspace

# Install aiortc from source
COPY . .
RUN python3 setup.py install

# Default command (can be overridden)
CMD ["/bin/bash"]
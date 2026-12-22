FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-dev \
    gcc \
    g++ \
    make \
    iputils-ping \
    openssh-client \
    libgpiod2 \
    alsa-utils \
    mpg123 \
    psmisc \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /home/orangepi/flask

COPY host_wiringpi.egg /usr/local/lib/python3.10/dist-packages/host_wiringpi.egg
RUN echo "/usr/local/lib/python3.10/dist-packages/host_wiringpi.egg" > /usr/local/lib/python3.10/dist-packages/wiringpi.pth

COPY requirements.txt .
RUN sed -i '/wiringpi/d' requirements.txt && pip3 install --no-cache-dir -r requirements.txt

EXPOSE 5000

RUN pip3 install --no-cache-dir paho-mqtt
# Bundled ffmpeg for camera sound volume (cctv_audio_levels.py). Own layer: keeps the big ones cached.
RUN pip3 install --no-cache-dir imageio-ffmpeg==0.6.0
CMD ["python3", "app.py"]

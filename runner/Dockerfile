FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 gcc g++ default-jdk-headless nodejs && rm -rf /var/lib/apt/lists/*
COPY entry.py /opt/codeverse/entry.py
USER 65534:65534
WORKDIR /work
ENTRYPOINT ["python3","-I","/opt/codeverse/entry.py"]


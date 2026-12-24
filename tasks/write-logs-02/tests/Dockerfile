FROM python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2
RUN pip install --no-cache-dir numpy==2.5.5 scipy==1.18.1 pandas==3.1.2 pyarrow==27.0.0 pillow==13.0.0 matplotlib==3.11.2 opencv-python-headless==5.1.0.95 av==19.1.0 scikit-learn==1.10.0
WORKDIR /app
COPY . /tests/
RUN chmod 700 /tests

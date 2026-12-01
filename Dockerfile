FROM python:3.14-slim

WORKDIR /app

# Install the libraries first so Docker can cache this step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app and the trained models
COPY app.py .
COPY models/ models/

EXPOSE 5000
# -u makes Python print logs right away, so `docker logs` shows them
CMD ["python", "-u", "app.py"]

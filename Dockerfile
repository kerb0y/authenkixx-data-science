FROM python:3.12-slim

# Streamlit dashboard (prototype, dummy data only) as an OPTIONAL service.
# The main MVP path is the JSON outputs in outputs/ (forecast_model.json),
# read by the Full-Stack backend; this image only serves the interactive
# Streamlit view. No secrets, no seller credentials, no auto-sync.
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]

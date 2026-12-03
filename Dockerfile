FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY api/main.py api/main_securisee.py ./api/
COPY models/model.pkl ./models/model.pkl

RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api.main_securisee:app", "--host", "0.0.0.0", "--port", "8000"]

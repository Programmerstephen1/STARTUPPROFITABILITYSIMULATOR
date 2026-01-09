# 1. Use Python 3.12 (Matches your local environment requirements)
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy requirements first
COPY requirements.txt .

# 4. Install dependencies (Upgrade pip first to avoid warnings)
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of the application code
COPY . .

# 6. Expose the port
EXPOSE 5000

# 7. Command to run the app
CMD ["gunicorn", "--chdir", "src", "--bind", "0.0.0.0:5000", "webapp:app"]
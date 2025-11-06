#!/bin/bash

# Wait for database to be ready
echo "Waiting for database to be ready..."
while ! pg_isready -h postgres -p 5432 -U postgres; do
  echo "Database is not ready yet. Waiting..."
  sleep 2
done

echo "Database is ready. Starting application..."

# Run database migrations/initialization
python -c "
from database import engine
from models import Base
import time

# Wait a bit more to ensure database is fully ready
time.sleep(5)

# Create all tables
Base.metadata.create_all(bind=engine)
print('Database tables created successfully')
"

# Start the FastAPI application
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

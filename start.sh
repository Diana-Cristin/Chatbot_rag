#!/bin/bash

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file and add your GROQ_API_KEY, then run this script again."
    exit 1
fi

# Check if GROQ_API_KEY is set
if ! grep -q "GROQ_API_KEY=.*[^[:space:]]" .env; then
    echo "Please set your GROQ_API_KEY in the .env file"
    exit 1
fi

echo "Starting PDF Chat Application..."
echo "Backend will be available at: http://localhost:8080"
echo "Frontend will be available at: http://localhost:7860"
echo ""

docker-compose up --build
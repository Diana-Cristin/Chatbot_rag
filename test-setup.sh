#!/bin/bash

echo "Testing PDF Chat Application Setup..."

# Test backend health
echo "Testing backend health endpoint..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/health)
if [ "$response" = "200" ]; then
    echo "✅ Backend is healthy"
else
    echo "❌ Backend health check failed (HTTP $response)"
fi

# Test frontend accessibility
echo "Testing frontend accessibility..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:7860)
if [ "$response" = "200" ]; then
    echo "✅ Frontend is accessible"
else
    echo "❌ Frontend accessibility check failed (HTTP $response)"
fi

echo ""
echo "If both tests pass, your application is ready!"
echo "Frontend: http://localhost:7860"
echo "Backend API: http://localhost:8080/docs"
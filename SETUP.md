# Local Development Setup Guide

## Quick Start

1. **Prerequisites**:
   - Docker Desktop installed and running
   - GROQ API key (get one from https://console.groq.com/)

2. **Setup**:
   ```bash
   # Clone/navigate to project directory
   cd your-project-directory
   
   # Copy environment template
   cp .env.example .env
   
   # Edit .env and add your GROQ API key
   # GROQ_API_KEY=your_actual_key_here
   ```

3. **Run**:
   ```bash
   # On Windows
   start.bat
   
   # On Linux/Mac
   chmod +x start.sh
   ./start.sh
   ```

4. **Access**:
   - Frontend: http://localhost:7860
   - Backend API: http://localhost:8080/docs

## Manual Docker Compose

If you prefer to run Docker Compose manually:

```bash
# Build and start services
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop services
docker-compose down

# View logs
docker-compose logs -f
```

## Testing the Setup

After starting the services, run the test script:

```bash
# Windows
test-setup.bat

# Linux/Mac
chmod +x test-setup.sh
./test-setup.sh
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: If ports 7860 or 8080 are in use, modify `docker-compose.yml`
2. **GROQ API key**: Ensure it's correctly set in `.env` file
3. **Docker not running**: Make sure Docker Desktop is started

### Logs and Debugging

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f
```

### Rebuilding

If you make changes to the code:

```bash
# Rebuild and restart
docker-compose up --build

# Force rebuild without cache
docker-compose build --no-cache
docker-compose up
```

## Development Workflow

1. Make code changes in `BACKEND/` or `FRONTEND/` directories
2. Rebuild the affected service:
   ```bash
   docker-compose up --build backend  # for backend changes
   docker-compose up --build frontend # for frontend changes
   ```
3. Test your changes at the respective URLs

## File Structure

```
├── BACKEND/                 # FastAPI backend
│   ├── Dockerfile
│   ├── index.py            # Main backend application
│   ├── requirements.txt
│   └── content/            # PDF upload directory (created automatically)
├── FRONTEND/               # Gradio frontend
│   ├── Dockerfile
│   ├── index.py           # Main frontend application
│   └── requirements.txt
├── docker-compose.yml     # Docker Compose configuration
├── .env                   # Environment variables (create from .env.example)
├── .env.example          # Environment template
├── start.sh / start.bat  # Startup scripts
└── README.md             # Project documentation
```
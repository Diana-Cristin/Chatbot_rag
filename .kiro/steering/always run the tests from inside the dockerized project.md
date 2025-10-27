---
inclusion: always
---

# Testing Guidelines

## Docker-First Testing Approach

Always run tests from inside the dockerized environment to ensure consistency and proper dependency management.

### Required Testing Commands

```bash
# Start services first
docker-compose up -d

# Run backend tests
docker-compose exec backend pytest

# Run tests with coverage
docker-compose exec backend pytest --cov=. --cov-report=term-missing

# Run specific test file
docker-compose exec backend pytest tests/test_ocr_service.py

# Run tests with verbose output
docker-compose exec backend pytest -v
```

### Testing Rules

- **Never run pytest directly** on the host machine - always use `docker-compose exec backend pytest`
- **Ensure services are running** before executing tests with `docker-compose up -d`
- **Use container environment** to match production dependencies and Python versions
- **Test isolation** is maintained through Docker's containerized environment
- **Mock external services** (GROQ API, file system) in unit tests to avoid dependencies

### Test Structure Requirements

- Place all tests in `BACKEND/tests/` directory
- Use `test_` prefix for test files
- Import modules using relative paths from the backend root
- Use pytest fixtures for common test setup
- Mock file operations and external API calls

### Debugging Tests

```bash
# View test logs
docker-compose logs backend

# Interactive debugging session
docker-compose exec backend python -m pytest --pdb

# Run single test with output
docker-compose exec backend pytest tests/test_ocr_service.py::test_extract_text -s
```


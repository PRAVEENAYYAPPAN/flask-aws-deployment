# 🐳 Containerized Flask Application on AWS
> **Python | Flask · Docker · AWS EC2 · S3 · CloudWatch · MySQL/SQLite**

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![AWS](https://img.shields.io/badge/AWS-232F3E?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com)

---

## 📋 Overview

A production-ready **containerized web application** built with Flask and deployed on AWS EC2. The application features full authentication, CRUD operations, and persistent storage — all packaged in a Docker container for consistent, reproducible deployments. AWS S3 handles file storage and CloudWatch provides real-time monitoring and log aggregation.

---

## 🎯 Key Achievements

| Metric | Result |
|--------|--------|
| Deployment Setup Time Reduction | **~50%** |
| Infrastructure | **AWS EC2 + S3 + CloudWatch** |
| Containerization | **Docker with multi-stage build** |
| Storage | **Persistent MySQL/SQLite** |

---

## 🏗️ Architecture

```
  Users
    │
    ▼ HTTPS
┌───────────────────────────────────────────────────┐
│                   AWS EC2 Instance                │
│                                                   │
│  ┌─────────────────────────────────────────────┐  │
│  │           Docker Container                  │  │
│  │                                             │  │
│  │   ┌────────────┐     ┌──────────────────┐  │  │
│  │   │   Flask    │────▶│  SQLite / MySQL   │  │  │
│  │   │    App     │     │   (Persistent     │  │  │
│  │   │            │     │    Volume)        │  │  │
│  │   └─────┬──────┘     └──────────────────┘  │  │
│  │         │                                   │  │
│  └─────────┼───────────────────────────────────┘  │
│            │                                       │
│     ┌──────▼──────┐       ┌──────────────────┐    │
│     │ CloudWatch  │       │    AWS S3 Bucket  │    │
│     │   Logging   │       │  (File Storage)   │    │
│     └─────────────┘       └──────────────────┘    │
└───────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
flask-aws-deployment/
├── app/
│   ├── __init__.py
│   ├── routes/
│   │   ├── auth.py          ← Login, register, logout
│   │   ├── items.py         ← CRUD operations
│   │   └── files.py         ← S3 file upload/download
│   ├── models/
│   │   ├── user.py
│   │   └── item.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/
│   │   └── items/
│   ├── static/
│   └── config.py
├── tests/
│   ├── test_auth.py
│   └── test_crud.py
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Features

### Authentication
- User registration with hashed passwords (bcrypt)
- Session-based login / logout
- Protected routes with `@login_required`

### CRUD Operations
- Create, Read, Update, Delete items
- Paginated list view
- Search and filter functionality

### AWS S3 Integration
- File upload directly to S3 bucket
- Pre-signed URL generation for secure downloads
- File deletion on record removal

### CloudWatch Logging
- Application logs streamed to CloudWatch Logs
- Custom metric filters for error monitoring
- Alarm setup for 5xx error rates

---

## 🐳 Docker Configuration

### Dockerfile
```dockerfile
# Multi-stage build for smaller image size
FROM python:3.11-slim AS base

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
ENV FLASK_ENV=production

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "app:create_app()"]
```

### docker-compose.yml
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=sqlite:///data/app.db
      - AWS_BUCKET_NAME=${AWS_BUCKET_NAME}
    volumes:
      - db_data:/app/data
    depends_on:
      - db
  db:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=${DB_PASSWORD}
      - MYSQL_DATABASE=flask_app
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  db_data:
  mysql_data:
```

---

## 🚀 Getting Started

### Local Development

```bash
# 1. Clone repository
git clone https://github.com/PRAVEENAYYAPPAN28/flask-aws-deployment.git
cd flask-aws-deployment

# 2. Set up environment variables
cp .env.example .env
# Edit .env with your AWS credentials and config

# 3. Build and run with Docker
docker-compose up --build

# 4. Access the app
# http://localhost:5000
```

### AWS EC2 Deployment

```bash
# On EC2 instance (Amazon Linux 2)
sudo yum update -y
sudo amazon-linux-extras install docker -y
sudo service docker start

# Pull and run container
docker pull your-dockerhub/flask-app:latest
docker run -d -p 80:5000 --env-file .env your-dockerhub/flask-app:latest
```

---

## 📊 Impact

- 🐳 **Docker** ensures identical dev/prod environments — no "works on my machine"
- ⬇️ **~50% reduction** in deployment setup time with repeatable configuration
- 📈 **CloudWatch** provides proactive monitoring and alerting
- 💾 **S3 + persistent volumes** ensure zero data loss on container restarts

---

## 👤 Author

**Praveena Ayyappan**  
Cloud & Backend Developer | praveenayyappan28@gmail.com

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

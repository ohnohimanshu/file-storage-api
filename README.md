# 📁 File Storage API

A production-ready file storage REST API — like a mini Google Drive backend.  
Files stored on **AWS S3**. Deployed on **AWS EC2** via **Docker** + **GitHub Actions CI/CD**.

## 🏗️ Architecture

```
Client (Postman / Frontend)
        |
        | HTTP Request
        ↓
   AWS EC2 Server
  ┌──────────────────────┐
  │  NGINX (port 80)     │  ← reverse proxy
  │        ↓             │
  │  Django + Gunicorn   │  ← API logic
  │        ↓             │
  │  SQLite (metadata)   │  ← stores file info
  └──────────────────────┘
        |
        | boto3 (AWS SDK)
        ↓
    AWS S3 Bucket         ← actual files stored here
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload/` | Upload a file to S3 |
| GET | `/api/files/` | List all uploaded files |
| GET | `/api/download/<file_id>/` | Get 1-hour download link |
| GET | `/api/share/<file_id>/` | Get 24-hour shareable link |
| DELETE | `/api/delete/<file_id>/` | Delete file from S3 + DB |

## 🧪 Example Usage

**Upload a file:**
```bash
curl -X POST http://your-domain.com/api/upload/ \
  -F "file=@/path/to/your/document.pdf"
```

**Response:**
```json
{
  "message": "File uploaded successfully",
  "file_id": "550e8400-e29b-41d4-a716-446655440000",
  "file_name": "document.pdf",
  "file_size": "2.4 MB",
  "uploaded_at": "2025-11-15T10:30:00Z"
}
```

**Get download link:**
```bash
curl http://your-domain.com/api/download/550e8400-e29b-41d4-a716-446655440000/
```

**Response:**
```json
{
  "file_name": "document.pdf",
  "download_url": "https://your-bucket.s3.amazonaws.com/uploads/document.pdf?...",
  "expires_in": "1 hour"
}
```

## 🚀 Local Development

```bash
git clone https://github.com/yourname/file-storage-api.git
cd file-storage-api

# Setup environment
cp .env.example .env
# Fill in your AWS credentials in .env

# Run with Docker
docker-compose up --build

# API available at http://localhost/api/
```

## ☁️ AWS Setup

### 1. Create S3 Bucket
- Go to AWS Console → S3 → Create Bucket
- Choose region (ap-south-1 for India)
- **Block all public access** (files accessed via presigned URLs only)

### 2. Create IAM User (for credentials)
- AWS Console → IAM → Users → Create User
- Attach policy: `AmazonS3FullAccess` (or create a custom least-privilege policy)
- Create Access Key → copy to your `.env`

### 3. Launch EC2
- Ubuntu 22.04, t2.micro (free tier)
- Security Group: ports 22 and 80

### 4. Install Docker on EC2
```bash
sudo apt update && sudo apt install -y docker.io docker-compose
sudo usermod -aG docker ubuntu
# Re-login after this
```

### 5. Set GitHub Secrets
Settings → Secrets → Actions:

| Secret | Value |
|--------|-------|
| `DOCKER_USERNAME` | Docker Hub username |
| `DOCKER_PASSWORD` | Docker Hub password |
| `EC2_HOST` | EC2 public IP |
| `EC2_SSH_KEY` | Contents of .pem file |

### 6. Push to deploy!
```bash
git push origin main
# GitHub Actions automatically builds → pushes → deploys
```

## 🧱 Tech Stack

| Technology | Role |
|------------|------|
| Django + DRF | REST API |
| boto3 | AWS SDK — talks to S3 |
| AWS S3 | File storage |
| AWS EC2 | Server hosting |
| AWS IAM | Access control for S3 |
| Docker | Containerization |
| docker-compose | Multi-container setup |
| NGINX | Reverse proxy |
| GitHub Actions | CI/CD pipeline |
| Gunicorn | Production WSGI server |

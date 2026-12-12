# 🦷 AI-Based Oral Cancer Detection

An AI-powered Oral Cancer Awareness and Preliminary Screening Website designed to promote awareness and explore image-based screening using Artificial Intelligence.

## 📌 Project Overview

Oral cancer is a serious health condition that can affect different parts of the mouth. Early awareness and timely medical consultation are important.

This project combines a healthcare awareness website with an AI-based image screening interface. Users can explore information about oral cancer, understand its symptoms and risk factors, and submit an oral image for preliminary AI-based analysis.

The repository contains the frontend and a Flask prediction API (`api/`) that calls a Roboflow-trained ViT classification model (`ai-cancer-oral/1`, 83.6% validation accuracy). Results are a screening aid, not a medical diagnosis.

## 🎯 Project Objectives

- Promote awareness about oral cancer.
- Provide information about symptoms and risk factors.
- Encourage preventive healthcare practices.
- Integrate an AI-based image screening interface.
- Explore the application of Artificial Intelligence in healthcare.

## ✨ Features

- Oral cancer awareness and educational content.
- Symptoms and warning signs information.
- Risk factors and prevention guidelines.
- Image upload and preview functionality.
- Integration with an external AI prediction API.
- Preliminary prediction result display.
- Responsive website design.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Website structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend functionality |
| Python / Flask | External prediction API |
| Artificial Intelligence | Image-based screening |

## 📂 Project Structure

```text
ai-based-oral-cancer-detection/
│
├── index.html
├── style.css
├── script.js
├── api/                  Flask prediction API (+ pytest tests, Dockerfile)
├── .github/workflows/    CI and CD pipelines
├── Dockerfile            Frontend image (nginx)
├── docker-compose.yml    Runs frontend + API together
└── README.md
```

## ⚙️ How It Works

1. Open the website.
2. Navigate to the AI screening section.
3. Upload an oral image.
4. Preview the selected image.
5. Submit the image for analysis.
6. The frontend sends the image to the external Flask API.
7. The website displays the returned prediction and confidence value.

## 🚀 How to Run

1. Clone this repository:

   ```bash
   git clone https://github.com/swamiom10/ai-based-oral-cancer-detection.git
   ```

2. Open the project

## 🔧 DevOps

| Practice | Implementation |
|---|---|
| Version control | Git + GitHub, branch → Pull Request → `main` (see [CONTRIBUTING.md](CONTRIBUTING.md)) |
| Containerization | [Dockerfile](Dockerfile) (unprivileged nginx, healthcheck) + [docker-compose.yml](docker-compose.yml) |
| CI | [.github/workflows/ci.yml](.github/workflows/ci.yml): HTML/JS lint, API tests, Docker builds, container smoke tests |
| CD | [.github/workflows/cd.yml](.github/workflows/cd.yml): publishes the frontend and API images to GitHub Container Registry on `main` and `v*` tags |
| Dependency updates | [Dependabot](.github/dependabot.yml) for Actions, npm, pip and Docker base images |

### Run with Docker

```bash
cp .env.example .env        # then put your Roboflow key in .env (never commit it)
docker compose up --build
# frontend: http://localhost:8080   API: http://localhost:5000/health
```

When opened on `localhost` the page talks to the local API; anywhere else it uses the hosted API.

### Run the image published by CD

```bash
docker run -p 8080:8080 ghcr.io/swamiom10/ai-based-oral-cancer-detection:latest
```

### Lint locally

```bash
npm install
npm run lint
```

## 🔌 Prediction API

`POST /predict` with a multipart form field `file` (JPEG, PNG or WebP, max 5 MB) returns:

```json
{"label": "CANCER", "confidence": 93.12}
```

`confidence` is a percentage. `label` is `Unknown` with confidence `0` when the model cannot classify the image. Errors return `{"error": "..."}` with status 400 (no file), 413 (too large), 415 (not an image), 500 (not configured), 502/504 (model unavailable or slow). `GET /health` returns `{"status": "ok"}`.

| Environment variable | Purpose | Default |
|---|---|---|
| `ROBOFLOW_API_KEY` | Roboflow private key (**required**, keep it secret) | none |
| `ROBOFLOW_WORKSPACE` | Roboflow workspace | `vaibhavi-s-workspace` |
| `ROBOFLOW_WORKFLOW_ID` | Workflow to call | `ai-cancer-oral-1-v1-logic` |
| `ALLOWED_ORIGINS` | CORS origins, comma separated | `*` |
| `MAX_UPLOAD_MB` | Upload size limit | `5` |

On Render, set these as environment variables on the service. Never commit the key.

### Test the API

```bash
cd api
pip install -r requirements-dev.txt
python -m pytest        # Roboflow is mocked: no key or credits needed
```

# 🦷 AI-Based Oral Cancer Detection

An AI-powered Oral Cancer Awareness and Preliminary Screening Website designed to promote awareness and explore image-based screening using Artificial Intelligence.

## 📌 Project Overview

Oral cancer is a serious health condition that can affect different parts of the mouth. Early awareness and timely medical consultation are important.

This project combines a healthcare awareness website with an AI-based image screening interface. Users can explore information about oral cancer, understand its symptoms and risk factors, and submit an oral image for preliminary AI-based analysis.

**Note:** This repository currently contains the frontend source code. The Flask prediction API is hosted separately.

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
| CI | [.github/workflows/ci.yml](.github/workflows/ci.yml): HTML/JS lint, Docker build, container smoke test |
| CD | [.github/workflows/cd.yml](.github/workflows/cd.yml): publishes image to GitHub Container Registry on `main` and `v*` tags |
| Dependency updates | [Dependabot](.github/dependabot.yml) for Actions, npm and Docker base image |

### Run with Docker

```bash
docker compose up --build
# open http://localhost:8080
```

### Run the image published by CD

```bash
docker run -p 8080:8080 ghcr.io/swamiom10/ai-based-oral-cancer-detection:latest
```

### Lint locally

```bash
npm install
npm run lint
```

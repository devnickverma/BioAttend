# BioAttend — AI-Powered Biometric Attendance System

[![Live Demo](https://img.shields.io/badge/Live%20Demo-bioattend--live.streamlit.app-0D9488?style=for-the-badge&logo=streamlit&logoColor=white)](https://bioattend-live.streamlit.app/)

> **Live App:** [https://bioattend-live.streamlit.app/](https://bioattend-live.streamlit.app/)

**BioAttend** is a multi-modal biometric attendance management system that automates classroom roll-call using **computer-vision face recognition** and **speaker voice authentication**, backed by **Supabase (PostgreSQL)**.

---

## Screenshots

| Home Screen | Teacher Login |
| :---: | :---: |
| ![Home Screen](project_screenshots/01-home-screen.png) | ![Teacher Login](project_screenshots/02-teacher-login.png) |

| Student Dashboard | Student Subject Enrollment |
| :---: | :---: |
| ![Student Dashboard](project_screenshots/03-student-dashboard.png) | ![Student Subject Enrollment](project_screenshots/04-student-enroll-dialog.png) |

| Teacher — Manage Subjects | Teacher — Create New Subject |
| :---: | :---: |
| ![Manage Subjects](project_screenshots/05-teacher-manage-subjects.png) | ![Create New Subject](project_screenshots/06-teacher-create-subject.png) |

| AI Face Attendance Report (Confidence %) | Teacher — Attendance Records |
| :---: | :---: |
| ![AI Attendance Report](project_screenshots/07-ai-attendance-report.png) | ![Attendance Records](project_screenshots/08-teacher-attendance-records.png) |

---

## Project Structure

```text
BioAttend/
├── BioAttend_App/                  # Main Streamlit Application (Teacher & Student Portals)
│   ├── app.py                      # Application entry point
│   ├── Dockerfile                  # Containerized deployment config (port 7860)
│   ├── .dockerignore
│   ├── requirements.txt
│   ├── .streamlit/
│   │   └── config.toml             # Teal & Slate light theme
│   └── src/
│       ├── components/             # Header, footer, subject cards, dialogs
│       ├── database/               # Supabase client (env var + secrets.toml) & queries
│       ├── pipelines/              # Face recognition & voice recognition pipelines
│       ├── screens/                # Home, Teacher, and Student screens
│       └── ui/                     # Base CSS layout & theming
│
├── BioAttend_Landing/              # Flask Marketing & Overview Landing Page
│   ├── app.py
│   ├── requirements.txt
│   ├── vercel.json
│   ├── static/
│   └── templates/
│
├── .github/workflows/
│   ├── ci.yml                      # Python 3.11 compileall syntax check on push/PR
│   └── supabase-keepalive.yml      # Scheduled 3-day Supabase REST keep-alive ping
│
├── project_screenshots/            # 8 UI & attendance screenshots
├── packages.txt                    # Streamlit Community Cloud Linux dependencies
├── supabase_schema.sql             # PostgreSQL schema for Supabase setup
└── README.md
```

---

## Biometric Pipelines

### Face Recognition (`BioAttend_App/src/pipelines/face_pipeline.py`)
- **Detection & Alignment:** `dlib` HOG frontal face detector with adaptive upsampling (`2x` for images ≤ 1200px, `1x` for larger images), Lanczos downscaling for oversized images (> 2000px → max 1800px), `32x32` px minimum face size filter, and 68-point facial landmark alignment.
- **Jittering:** `num_jitters=5` during student profile registration and `num_jitters=2` during attendance/login inference.
- **Hard-Gated Matching:** Strict Euclidean distance threshold (`FACE_DISTANCE_THRESHOLD = 0.46`) enforced on both single-student and multi-student SVM predictions, plus an ambiguity rejection margin (`0.04`) between the top-2 closest students and one-to-one per-photo deduplication.
- **Confidence Scoring:** Calibrated confidence percentage (`0.0` → `100.0%`, `0.46` → `70.0%`) displayed in attendance review tables.

### Voice Authentication (`BioAttend_App/src/pipelines/voice_pipeline.py`)
- **Audio Processing:** `librosa` resampling to `16kHz` with silence splitting and short-clip guards.
- **Speaker Embeddings:** `resemblyzer` `VoiceEncoder` utterance embeddings matched via cosine similarity (`threshold=0.65`).

---

## Key Engineering Improvements & Challenges Solved

- **Crowd False-Positive Elimination (`src/pipelines/face_pipeline.py`, `src/screens/teacher_screen.py`, `src/screens/student_screen.py`):** Default `dlib` (`0.60` threshold) falsely matched enrolled students in 15–20 person group photos. Re-engineered with 68-point landmark alignment, adaptive upsampling, `32x32` px minimum face filtering, per-photo deduplication, a hard-gated `0.46` Euclidean distance threshold with a `0.04` ambiguity margin, and calibrated Confidence % — verified at **0 false positives across 86 non-enrolled crowd faces**.
- **Edge-Case & Runtime Hardening (`teacher_screen.py`, `student_screen.py`, `face_pipeline.py`, `voice_pipeline.py`, `dialog_enroll.py`, `dialog_add_photo.py`, `dialog_voice_attendance.py`, `dialog_attendance_results.py`):** Fixed `UnboundLocalError` on zero-enrollment courses, added single-class SVM fallback (Euclidean distance when `< 2` students are enrolled), resolved `StreamlitDuplicateElementId` on looped subject cards with unique keys, added an available-subjects dropdown in the enrollment dialog, enforced 8-bit RGB image normalization, and guarded against empty/silent audio clips.
- **Cloud & CI Readiness (`packages.txt`, `BioAttend_App/requirements.txt`, `src/database/config.py`, `.github/workflows/`):** Configured CPU-only PyTorch wheels + `dlib-bin` + system packages for Streamlit Community Cloud, added env-var-first Supabase config loading, and set up GitHub Actions CI + 3-day Supabase keep-alive.

---

## Local Setup

### 1. Database Setup (Supabase)
Run [`supabase_schema.sql`](supabase_schema.sql) in your Supabase SQL Editor to create:
- `teachers`, `students`, `subjects`, `subject_students`, and `attendance_logs`.

### 2. Python Environment (Python 3.11)
```bash
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r BioAttend_App/requirements.txt -r BioAttend_Landing/requirements.txt
```

### 3. Configure Secrets
Create `BioAttend_App/.streamlit/secrets.toml` (ignored by Git):
```toml
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_api_key"
```

### 4. Run Locally
```bash
# Main Streamlit App (http://localhost:8501)
cd BioAttend_App
streamlit run app.py

# Landing Page (http://localhost:5002)
cd BioAttend_Landing
python app.py
```

---

## Deployment (Streamlit Community Cloud & Docker)

The live application is deployed on **Streamlit Community Cloud** (`https://bioattend-live.streamlit.app/`) using Python 3.11, root `packages.txt` for Linux audio/vision system libraries, and `--extra-index-url https://download.pytorch.org/whl/cpu` in `BioAttend_App/requirements.txt` for lightweight CPU-only PyTorch wheels.

For containerized runs, `BioAttend_App/Dockerfile` builds on `python:3.11-slim` with `dlib-bin` and audio/vision system libraries, exposing Streamlit on port `7860`:

```bash
cd BioAttend_App
docker build -t bioattend-app .
docker run -p 7860:7860 -e SUPABASE_URL="..." -e SUPABASE_KEY="..." bioattend-app
```

`src/database/config.py` reads `SUPABASE_URL` and `SUPABASE_KEY` from environment variables first (for container/cloud secrets) and falls back to `.streamlit/secrets.toml` locally.

---

## GitHub Actions CI & Keep-Alive

- **CI (`ci.yml`):** Runs `python -m compileall -q BioAttend_App/ BioAttend_Landing/` on Python 3.11 for pushes and PRs to `main` and `dev`.
- **Supabase Keep-Alive (`supabase-keepalive.yml`):** Runs every 3 days (`0 6 */3 * *`) and on `workflow_dispatch`, sending a lightweight `GET` request to `${SUPABASE_URL}/rest/v1/teachers?select=teacher_id&limit=1` using repository secrets `SUPABASE_URL` and `SUPABASE_KEY`.

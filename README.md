# EduTracker · Track · Verify · Showcase

Centralized platform for student activity records in colleges. Students add achievements and upload certificates; faculty verify them from an approval panel.
Built by **Team WebWeavers** for **Smart India Hackathon 2025** (Problem Statement 25093).

![Home](screenshots/1.png)

## Features
- Student and faculty registration with role-based login
- Strong-password validation
- Student dashboard to add achievements and certificates
- Faculty dashboard to approve or reject submissions
- Flask REST API serving the single-page frontend

## Tech stack
HTML, CSS, JavaScript · Python, Flask, Flask-CORS

## Run locally
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Data is stored in memory for the prototype, so it resets when the server restarts.

## Screenshots
| Login | Student dashboard |
|---|---|
| ![](screenshots/2.png) | ![](screenshots/3.png) |

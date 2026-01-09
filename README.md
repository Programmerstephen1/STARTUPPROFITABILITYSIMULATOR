# Startup Profitability Simulator 🚀

A professional financial modeling tool built for entrepreneurs and business students. This application allows users to simulate business scenarios (SaaS, E-commerce, Hardware), analyze break-even points, and visualize financial trajectories.

![Project Status](https://img.shields.io/badge/Status-Completed-success)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## 🌟 Key Features

* **Multi-Persona Modeling:** Pre-loaded templates for SaaS, Freemium, Marketplace, and Hardware models.
* **Visual Financial Engine:** * Dynamic **Profit/Loss Gradients** (Red for loss, Green for profit).
    * Automatic **Break-Even Star** ⭐ indicators.
    * **Interactive Tooltips** for detailed monthly data.
* **Scenario Comparison:** Side-by-side A/B testing of different business strategies using dashed-line overlays.
* **Cohort Analysis:** Project user retention and Lifetime Value (LTV).
* **Sensitivity Analysis:** "What-If" simulation to test risks (e.g., "What if costs rise by 20%?").
* **PWA Support:** Fully responsive mobile design with "Install to Home Screen" capability.
* **Export Reports:** One-click generation of PNG charts and CSV data files.

## 🛠️ Technical Stack

* **Backend:** Python 3.12, Flask (Web Framework)
* **Frontend:** HTML5, CSS3 (Modern Responsive UI), JavaScript (Vanilla)
* **Visualization:** Chart.js 4.x with Zoom/Pan plugins
* **Deployment:** Docker, Gunicorn

## 📂 Project Structure

```text
startup_simulator_v2/
├── src/
│   ├── static/          # Assets (Favicon, Manifest, Service Worker)
│   ├── templates/       # HTML Templates (Jinja2)
│   ├── webapp.py        # Main Flask Controller
│   ├── simulator.py     # Core Financial Math Engine
│   └── scenarios.py     # JSON Persistence Layer
├── requirements.txt     # Python Dependencies
├── Dockerfile           # Container Configuration
└── README.md            # Documentation
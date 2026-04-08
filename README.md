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

# Startup Profitability Simulator - Project Explanation

## Executive Summary

The **Startup Profitability Simulator** is a professional financial modeling application designed for entrepreneurs, business students, and investors to analyze business profitability, identify break-even points, and evaluate various business scenarios through interactive simulations.

---

## 📋 Table of Contents

1. [Project Conception](#project-conception)
2. [Architecture Overview](#architecture-overview)
3. [Technology Stack](#technology-stack)
4. [Component Details](#component-details)
5. [How the System Works](#how-the-system-works)
6. [Key Features Explained](#key-features-explained)
7. [Data Flow](#data-flow)
8. [Usage Scenarios](#usage-scenarios)

---

## Project Conception

### Problem Statement & Motivation

The startup profitability simulator was conceived to address a critical gap in business education and entrepreneurial planning:

- **Challenge**: Starting entrepreneurs and business students struggle to understand the financial implications of their business decisions
- **Gap**: Available financial modeling tools are either too complex (Excel-based with steep learning curves) or too simplistic (lacking depth)
- **Solution**: An interactive, web-based simulator that democratizes financial modeling through an intuitive interface

### Core Objectives

1. **Educational Value**: Help students understand break-even analysis and cash flow dynamics
2. **Practical Application**: Enable entrepreneurs to stress-test their business assumptions
3. **Scenario Comparison**: Allow users to compare different business models side-by-side
4. **Accessibility**: Provide a web-based interface that requires no special software installation
5. **Transparency**: Show clear visualization of financial metrics and their drivers

### Design Philosophy

- **Simplicity First**: Focus on core financial metrics (revenue, costs, profit) before adding complexity
- **Visualization-Driven**: Charts and graphs communicate financial health at a glance
- **Modular Architecture**: Separate concerns (math engine, web interface, data persistence)
- **Extensibility**: Easy to add new scenarios, analyses, and features

---

## Architecture Overview

### High-Level System Design

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                      │
│                  (Web Browsers - HTML/CSS/JS)                │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/WebSocket
┌───────────────────────────▼─────────────────────────────────┐
│                    APPLICATION LAYER                         │
│              (Flask Web Framework - webapp.py)               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Routing, User Auth, Session Management, Templates     │ │
│  └────────────────────────────────────────────────────────┘ │
└───────────────────────────┬─────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│  API LAYER     │  │BUSINESS LOGIC│  │ DATA LAYER     │
│  (api.py)      │  │(simulator.py)│  │(scenarios.py)  │
│ RESTful Routes │  │ Math Engine  │  │JSON Persistence│
└────────────────┘  └──────────────┘  └────────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼──────┐  ┌────────▼────────┐
│  Visualization │  │   Database  │  │  File System   │
│  (plot.py,     │  │  (SQLite)   │  │  (JSON Files)  │
│  Chart.js)     │  │             │  │                │
└────────────────┘  └─────────────┘  └────────────────┘
```

### Layered Architecture Rationale

**Presentation Layer (Frontend)**
- Modern HTML5, CSS3, and Vanilla JavaScript
- Chart.js for financial data visualization
- Responsive design for mobile and desktop
- Progressive Web App (PWA) support

**Application Layer (Backend)**
- Flask microframework for HTTP routing
- User authentication and session management
- Template rendering with Jinja2
- Request validation and error handling

**Business Logic Layer (Engine)**
- Pure Python functions for financial calculations
- No external dependencies (isolated math)
- Testable and reusable components
- Deterministic outputs from given inputs

**Data Layer**
- JSON file storage for scenarios
- SQLite database for user data and analytics
- Modular scenario management
- CSV export functionality

---

## Technology Stack

### Backend Technologies

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | Flask 3.0 | HTTP routing and request handling |
| Authentication | Flask-Login | User session management |
| Database ORM | Flask-SQLAlchemy | Database models and queries |
| Forms | Flask-WTF | Secure form handling |
| Real-time | Flask-SocketIO | WebSocket communication (optional) |
| Scheduling | APScheduler | Scheduled report generation (optional) |
| Server | Gunicorn | Production WSGI server |
| Password Security | Werkzeug | Password hashing |

### Frontend Technologies

| Component | Technology | Purpose |
|-----------|----------|---------|
| Markup | HTML5 | Structure and semantic content |
| Styling | CSS3 | Responsive design and themes |
| Scripting | Vanilla JavaScript | Interactivity without jQuery |
| Charting | Chart.js 4.x | Financial data visualization |
| Service Worker | JavaScript | Offline capability and caching |
| Manifest | JSON | PWA configuration |

### Data & Analysis

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Numerical Computing | NumPy | Array operations |
| Data Analysis | Pandas | CSV export and data manipulation |
| Visualization | Matplotlib | Chart generation and export |
| Data Format | JSON | Configuration and scenario storage |
| Data Format | CSV | Report export |

### Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | Docker | Development and deployment consistency |
| Container Orchestration | Docker Compose | Multi-container application management |
| Version Control | Git | Source code management |
| Python Version | Python 3.12 | Latest stable Python version |

---

## Component Details

### 1. Core Simulation Engine (`simulator.py`)

**Purpose**: Performs all financial calculations and projections

**Key Functions**:

#### `break_even_units()`
```
Formula: Fixed Costs ÷ (Price - Variable Cost per Unit)
Returns: Number of units needed to break even
Use Case: Understand sales requirements
```

#### `project_months()`
```
Input:
  - fixed_costs: Monthly operational costs
  - price: Selling price per unit
  - variable_cost: Cost to produce/deliver one unit
  - initial_sales: Starting units sold
  - monthly_growth: Growth rate (e.g., 0.10 = 10% monthly)
  - months: Projection length

Output: Monthly breakdown of:
  - Units sold
  - Revenue
  - Variable costs
  - Gross profit
  - Cumulative profit
  - Break-even status
```

#### `calculate_irr()` (Internal Rate of Return)
```
Purpose: Calculate investment return percentage
Algorithm: Newton-Raphson iterative method
Returns: Decimal format (0.15 = 15% IRR)
Use Case: Compare investment opportunities
```

#### `calculate_roi()` (Return on Investment)
```
Formula: ((Total Returns - Investment) ÷ Investment) × 100
Returns: Percentage return
Use Case: Quick profitability assessment
```

#### `calculate_payback_period()`
```
Purpose: Find when cumulative cash flow recovers investment
Includes: Linear interpolation for partial months
Returns: Months (with decimal precision)
Use Case: Risk assessment
```

#### `generate_sensitivity_heatmap()`
```
Purpose: "What-if" analysis across parameter ranges
Parameters: Vary two factors simultaneously
Output: Matrix of NPV values
Use Case: Risk identification and stress testing
```

#### `cohort_projection()`
```
Purpose: SaaS-specific metric for customer lifetime value
Tracks: Customer retention and churn
Output: Monthly cohort revenue projection
Use Case: Subscription business analysis
```

**Design Decisions**:
- Pure functions (no state mutations)
- Mathematical accuracy prioritized
- Extensible for new metrics
- Well-documented for academic use

---

### 2. Web Application Controller (`webapp.py`)

**Purpose**: HTTP routing, user management, and template rendering

**Key Routes**:

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Home page / dashboard |
| `/login` | GET/POST | User authentication |
| `/register` | GET/POST | User registration |
| `/simulator` | GET/POST | Main simulation interface |
| `/analytics` | GET | User analytics dashboard |
| `/scenarios` | GET/POST | Scenario management |
| `/export` | GET | CSV/PDF report generation |
| `/scheduled_reports` | GET/POST | Report scheduling |

**Key Features**:

**User Authentication System**
```python
- Registration with secure password hashing
- Login with session management
- Role-based access control
- User profiling and preferences
```

**Database Models**
```
User
├── id (PK)
├── username (unique)
├── password_hash
├── created_at
└── last_login

UserAnalytics
├── id (PK)
├── user_id (FK)
├── action (e.g., "simulate", "export")
├── page (URL)
├── data (JSON)
├── timestamp
└── session_id

PerformanceMetrics
├── id (PK)
├── endpoint
├── method
├── response_time
├── status_code
└── timestamp

ScheduledReport
├── id (PK)
├── user_id (FK)
├── name
├── report_type (pdf, csv, analytics)
├── frequency (daily, weekly, monthly)
├── next_run
├── config (JSON)
└── is_active
```

**Optional Features**:
- Real-time WebSocket updates (Flask-SocketIO)
- Scheduled report generation (APScheduler)
- Performance tracking
- User behavior analytics

---

### 3. RESTful API Layer (`api.py`)

**Purpose**: Programmatic access to simulation engine

**Endpoints**:

**Health Check**
```
GET /api/health
Response: {"status": "ok", "version": "2.0"}
Use: Service monitoring
```

**Run Simulation**
```
POST /api/simulate
Content-Type: application/json

{
  "fixed_costs": 10000,
  "price": 50,
  "variable_cost": 20,
  "initial_sales": 200,
  "monthly_growth": 0.05,
  "months": 12
}

Response: {
  "break_even_month": 5,
  "results": [
    {
      "month": 1,
      "units": 200,
      "revenue": 10000,
      "variable_costs": 4000,
      "profit": -4000,
      "cumulative_profit": -4000
    },
    ...
  ]
}
```

**List Scenarios**
```
GET /api/scenarios
Response: ["SaaS_Startup_Model", "E-commerce_Store", ...]
Use: Client-side scenario selection
```

**Authentication**
- Requires login via Flask-Login
- Returns 401 Unauthorized if not authenticated
- Prevents unauthorized access to financial data

---

### 4. Data Persistence Layer (`scenarios.py`)

**Purpose**: Scenario management and JSON storage

**Functions**:

**save_scenario(name, params)**
```python
- Sanitizes scenario name
- Creates scenarios/ directory if needed
- Writes params to {name}.json
- Validates parameter types
```

**load_scenario(name)**
```python
- Retrieves scenario from disk
- Loads JSON into Python dict
- Returns None if not found
```

**list_scenarios()**
```python
- Scans scenarios/ directory
- Returns list of available scenarios
- Used for dropdown menus and UI
```

**delete_scenario(name)**
```python
- Removes scenario JSON file
- Returns success/failure status
```

**Why JSON Storage?**
- Human-readable and editable
- No database overhead for this use case
- Version control friendly
- Easy to backup and distribute
- Can be version controlled (e.g., "SaaS_Startup_Model.json")

**Pre-loaded Scenarios**:
1. **SaaS Startup Model** - Recurring revenue model
   - Low variable costs (software)
   - High growth potential
   - Focus on churn rate

2. **Urban Coffee Shop** - Retail business model
   - Regular daily costs
   - Stable sales growth
   - Inventory management

3. **Hardware Gadget Store** - E-commerce model
   - Higher unit costs
   - Seasonal variations
   - Inventory investment

---

### 5. Visualization & Export (`plot.py`)

**Purpose**: Generate charts and export visualizations

**Features**:

**Matplotlib Charting**
```python
- Line plots for cumulative profit trends
- Zero-line (break-even indicator)
- Grid for readability
- Configurable output format
```

**Export Options**
```
Formats: PNG, PDF, SVG
Resolution: Suitable for presentations and reports
Usage: python plot.py --fixed-costs 10000 --price 50 --variable-cost 20 --out report.png
```

**Integration with Web App**
- Server-side generation for reports
- Client-side Chart.js for interactive visualization
- Real-time updates without page refresh

---

### 6. CLI Tools

**`main.py` - Command-Line Interface**
```bash
python main.py --fixed 12000 --price 150 --cost 40 --sales 50 --growth 0.10 --months 24 --json

Example Output:
Break-Even Month: 3
Final Cumulative Profit: $85,000

Supports:
- JSON output for scripting
- Flexible parameter passing
- Quick calculations without UI
```

**`run_from_config.py` - Batch Processing**
```bash
python run_from_config.py config.json

Features:
- Loads parameters from JSON config
- Automatically exports CSV results
- Optionally generates PNG charts
- Batch processing of multiple scenarios
```

Example config.json:
```json
{
  "fixed_costs": 12000,
  "price": 150,
  "variable_cost": 40,
  "initial_sales": 50,
  "monthly_growth": 0.10,
  "months": 24,
  "export_csv": "my_report.csv",
  "export_plot": "my_chart.png"
}
```

---

### 7. Frontend Templates

**Dashboard (`simulator.html`)**
- Input form for business parameters
- Real-time simulation results
- Interactive Chart.js visualization
- Scenario selection dropdown
- Export buttons (CSV, PNG)

**Analytics (`analytics.html`)**
- User behavior tracking
- Simulation history
- Favorite scenarios
- Performance metrics

**Authentication (`login.html`, `register.html`)**
- Secure login interface
- User registration
- Password strength validation

**Reports (`scheduled_reports.html`)**
- Schedule periodic reports
- View report history
- Download previously generated reports

**Assets**:
- `style.css` - Modern responsive styling
- `script.js` - Client-side interactivity
- `manifest.json` - PWA configuration
- `service-worker.js` - Offline support

---

### 8. Configuration & Deployment

**`config.json` - Application Configuration**
```json
{
  "fixed_costs": 12000,
  "price": 150,
  "variable_cost": 40,
  "initial_sales": 50,
  "monthly_growth": 0.10,
  "months": 24,
  "export_csv": "my_report.csv",
  "export_plot": "my_chart.png"
}
```

**`Dockerfile` - Container Configuration**
```dockerfile
- Base image: Python 3.12
- Dependencies: From requirements.txt
- Exposed port: 5000 (Flask development) or 8000 (Gunicorn production)
- Entry point: Flask app or Gunicorn
```

**`docker-compose.yml` - Multi-Container Orchestration**
```yaml
Services:
  - web: Flask application
  - database: SQLite (file storage)
  - volumes: Persistent data storage
```

---

## How the System Works

### End-to-End Workflow

#### User Journey 1: Web-Based Simulation

```
1. User visits app.example.com
   ↓
2. Redirected to login page (if not authenticated)
   ↓
3. User registers or logs in
   ↓
4. Dashboard loads with pre-loaded scenarios
   ↓
5. User selects scenario or enters custom parameters:
   - Fixed monthly costs: $12,000
   - Price per unit: $150
   - Variable cost per unit: $40
   - Initial sales: 50 units
   - Monthly growth: 10%
   - Projection months: 24
   ↓
6. User clicks "Simulate"
   ↓
7. Frontend sends POST to /api/simulate with JSON payload
   ↓
8. Flask receives request, validates authentication
   ↓
9. Calls simulator.project_months() with parameters
   ↓
10. Engine calculates month-by-month financials:
    Month 1:
      - Units: 50
      - Revenue: 50 × $150 = $7,500
      - Variable Costs: 50 × $40 = $2,000
      - Fixed Costs: $12,000
      - Profit: $7,500 - $2,000 - $12,000 = -$6,500
      - Cumulative: -$6,500
    
    Month 2:
      - Units: 50 × 1.10 = 55
      - Revenue: 55 × $150 = $8,250
      - ... (continues)
    
    Month 5 (Break-Even):
      - Cumulative Profit: ≥ $0 ✓
   ↓
11. API returns results including break_even_month: 5
   ↓
12. Frontend receives JSON response
   ↓
13. JavaScript renders interactive Chart.js graph:
    - X-axis: Months (1-24)
    - Y-axis: Cumulative Profit ($)
    - Red line: Break-even threshold (y=0)
    - Blue line: Cumulative profit trajectory
    - Green: Profitable months
   ↓
14. User can:
    - Hover over data points for exact values
    - Zoom/pan the chart
    - Export chart as PNG
    - Download CSV of results
    - Save as new scenario
```

#### User Journey 2: CLI/Batch Processing

```
1. Data analyst runs:
   python run_from_config.py config.json
   ↓
2. Script loads config.json with business parameters
   ↓
3. Calls simulator.project_months() directly (no web)
   ↓
4. Receives monthly results
   ↓
5. Exports CSV file: my_report.csv
   ↓
6. Optionally generates PNG chart
   ↓
7. Output summary to console:
   ✅ Exported CSV to my_report.csv
   ✅ Saved plot to my_chart.png
```

#### User Journey 3: Scenario Comparison

```
1. User loads Scenario A (SaaS Model):
   - 20% monthly growth
   - Breaks even in month 4
   ↓
2. User enables "Compare" mode
   ↓
3. User starts Scenario B (Conservative Model):
   - 5% monthly growth
   - Breaks even in month 8
   ↓
4. Chart overlays both scenarios:
   - Solid line: Scenario A
   - Dashed line: Scenario B
   - Clear visual comparison
   ↓
5. Dashboard displays:
   - Side-by-side metrics
   - Break-even comparison
   - Total profit difference
   - Risk assessment
```

### Calculation Algorithm Flow

```
Input Parameters:
  fixed_costs = 12000
  price = 150
  variable_cost = 40
  initial_sales = 50
  monthly_growth = 0.10
  months = 24

For each month (1 to 24):
  1. Calculate units for this month:
     units = initial_sales × (1 + growth_rate)^(month_number - 1)
  
  2. Calculate monthly financials:
     revenue = units × price
     variable_costs = units × variable_cost
     gross_profit = revenue - variable_costs
     profit = gross_profit - fixed_costs
  
  3. Calculate cumulative metrics:
     cumulative_profit += profit
  
  4. Store result:
     {month, units, revenue, variable_costs, profit, cumulative_profit}

Post-Processing:
  - Find break_even_month where cumulative_profit >= 0
  - Calculate ROI over entire projection
  - Determine IRR
  - Identify risk factors
```

---

## Key Features Explained

### 1. Break-Even Analysis

**What It Is**: Determines when cumulative revenue exceeds cumulative costs

**Mathematical Basis**:
```
Break-Even Units = Fixed Costs ÷ (Price - Variable Cost)

Example:
$12,000 ÷ ($150 - $40) = $12,000 ÷ $110 = ~109 units

If starting with 50 units growing 10% monthly:
Month 1: 50.0 units (Loss)
Month 2: 55.0 units (Loss)
Month 3: 60.5 units (Loss)
Month 4: 66.6 units ← Exceeds 109 units, Profitable!
```

**Business Insight**: Critical milestone indicating business viability

**Visual Indicator**: ⭐ Star placed at break-even month on chart

### 2. Scenario Templates

**Why Pre-Loaded Scenarios?**
- Educational examples
- Starting points for "what-if" analysis
- Industry-specific benchmarks
- Time-saving for common models

**Scenario Types**:

**SaaS Startup Model** (Hardware_Gadget_Store.json):
```json
{
  "fixed_costs": 50000,
  "price": 2500,
  "variable_cost": 1600,
  "initial_sales": 100,
  "monthly_growth": 0.08,
  "months": 24
}
```
Use Case: Subscription or license-based business

**Urban Coffee Shop** (Urban_Coffee_Shop.json):
```json
{
  "fixed_costs": 8000,
  "price": 5.50,
  "variable_cost": 1.50,
  "initial_sales": 1000,
  "monthly_growth": 0.02,
  "months": 24
}
```
Use Case: Retail/Service business with daily transactions

### 3. Sensitivity Analysis (What-If)

**Purpose**: Understand how changes impact profitability

**Example What-Ifs**:
- "What if variable costs increase 20%?"
- "What if monthly growth slows to 5%?"
- "What if we reduce fixed costs by 15%?"

**Implementation**:
- 2D parameter variation
- Matrix of outcome values
- Heatmap visualization
- Risk identification

**Business Value**:
- Risk mitigation planning
- Contingency preparation
- Confidence building

### 4. Cohort Analysis

**Purpose**: Understand customer lifetime value in SaaS

**Metrics Tracked**:
- Initial customer cohort
- Monthly churn rate
- Customer lifetime value (LTV)
- Monthly recurring revenue (MRR)

**Example**:
```
Starting customers: 100
Monthly churn: 5% (95% retention)

Month 1: 100 customers
Month 2: 95 customers (100 × 0.95)
Month 3: 90 customers (95 × 0.95)
...
Month 12: 59 customers

LTV = Customer Value × Customer Lifetime (months)
```

### 5. Export Capabilities

**CSV Export**
```csv
month,units,revenue,variable_costs,profit,cumulative_profit
1,50.00,7500.00,2000.00,-6500.00,-6500.00
2,55.00,8250.00,2200.00,-6450.00,-12950.00
...
```
Use: Excel analysis, further processing, archival

**PNG Chart Export**
```
File: my_chart.png
Format: Matplotlib-generated PNG
Size: 1000×600 pixels
Uses: Presentations, reports, sharing
```

**PDF Report Export** (Optional)
```
Includes: Charts, metrics, scenarios
Uses: Professional reporting
```

### 6. User Analytics

**Tracked Metrics**:
- Simulation count per user
- Most-used scenarios
- Average parameters
- Export frequency
- Session duration

**Use Cases**:
- Understand user behavior
- Identify popular features
- Performance optimization
- Product development guidance

### 7. Scheduled Reports

**Feature**: Automated report generation

**Configuration**:
```json
{
  "report_type": "pdf",
  "frequency": "weekly",
  "day": "Monday",
  "time": "09:00",
  "recipients": ["user@example.com"]
}
```

**Trigger**: APScheduler runs background jobs

**Outcome**: Email with attached report

---

## Data Flow

### Request-Response Cycle (Web App)

```
Browser                  Flask App              Simulator              Database
  │                          │                      │                      │
  │ 1. POST /api/simulate    │                      │                      │
  ├─────────────────────────>│                      │                      │
  │    {params}              │ 2. Validate auth    │                      │
  │                          ├─────────────────────│                      │
  │                          │ 3. Authenticate    │                      │
  │                          │<─────────────────────┤                      │
  │                          │    (valid)           │                      │
  │                          │ 4. project_months() │                      │
  │                          ├─────────────────────>│                      │
  │                          │                      │ 5. Calculate each month
  │                          │                      │    (pure math)       │
  │                          │    results           │                      │
  │                          │<─────────────────────┤                      │
  │                          │ 6. Save to UserAnalytics
  │                          ├──────────────────────────────────────────────>│
  │  7. JSON response        │                      │                      │
  │<─────────────────────────┤                      │                      │
  │  {break_even_month,      │                      │                      │
  │   results: [...]}        │                      │                      │
  │                          │                      │                      │
  │ 8. Render Chart.js       │                      │                      │
  │    visualization         │                      │                      │
  │                          │                      │                      │
  │ 9. User can export or    │                      │                      │
  │    modify parameters     │                      │                      │
```

### Data Format Transformations

```
JSON Input (API)
    ↓
Python Dict (Flask request.json)
    ↓
Numeric Extraction (Fixed/Float conversions)
    ↓
Pure Math Calculations (Simulator)
    ↓
List of Dicts (Results)
    ↓
JSON Response (API response)
    ↓
JavaScript Objects (Browser)
    ↓
Chart.js Dataset (Visualization)
    ↓
HTML Canvas (User Display)

Export Paths:
    ├→ CSV Writer (CSV files)
    ├→ Matplotlib PNG (Chart images)
    └→ PDF Generator (Professional documents)
```

### Database Schema

```
User
├── id: INTEGER PRIMARY KEY
├── username: VARCHAR(150) UNIQUE
├── password_hash: VARCHAR(150)
├── created_at: DATETIME DEFAULT current_timestamp
└── last_login: DATETIME

UserAnalytics
├── id: INTEGER PRIMARY KEY
├── user_id: INTEGER FOREIGN KEY (User.id)
├── action: VARCHAR(100) (e.g., "simulate", "export")
├── page: VARCHAR(200) (URL path)
├── data: TEXT (JSON)
├── timestamp: DATETIME DEFAULT current_timestamp
├── session_id: VARCHAR(100)
└── ip_address: VARCHAR(45)

PerformanceMetrics
├── id: INTEGER PRIMARY KEY
├── endpoint: VARCHAR(200) (/api/simulate, etc)
├── method: VARCHAR(10) (GET, POST, etc)
├── response_time: FLOAT (milliseconds)
├── status_code: INTEGER (200, 404, 500, etc)
├── timestamp: DATETIME DEFAULT current_timestamp
└── user_id: INTEGER FOREIGN KEY (User.id)

ScheduledReport
├── id: INTEGER PRIMARY KEY
├── user_id: INTEGER FOREIGN KEY (User.id)
├── name: VARCHAR(100)
├── report_type: VARCHAR(50) (csv, pdf, analytics)
├── frequency: VARCHAR(20) (daily, weekly, monthly)
├── next_run: DATETIME
├── is_active: BOOLEAN DEFAULT true
├── created_at: DATETIME DEFAULT current_timestamp
├── last_run: DATETIME
└── config: TEXT (JSON)
```

---

## Usage Scenarios

### Scenario 1: Business Student - Assignment Submission

**Task**: Compare profitability of three business models

**Steps**:
1. Register account
2. Load 3 pre-built scenarios (SaaS, Coffee Shop, Hardware)
3. Run simulations on each
4. Export charts to PNG
5. Generate side-by-side comparison
6. Export data to Excel for analysis
7. Write report with embedded visualizations

**Output**: Professional-looking business analysis report

---

### Scenario 2: Entrepreneur - Business Planning

**Task**: Validate startup assumptions

**Steps**:
1. Enter known business parameters:
   - Monthly operational costs
   - Launch pricing strategy
   - Unit economics (COGS)
   - Target initial sales
2. Run base-case scenario
3. Export conservative and optimistic scenarios
4. Use for pitch deck presentation
5. Monitor actual results vs. projections

**Output**: Business plan with financial projections

---

### Scenario 3: Investor - Due Diligence

**Task**: Evaluate startup financial viability

**Steps**:
1. Load company's financial parameters
2. Run sensitivity analysis
3. Stress-test with adverse conditions:
   - 50% slower growth
   - 20% higher costs
4. Calculate break-even period
5. Assess risk profile

**Output**: Risk assessment and go/no-go decision

---

### Scenario 4: Consultant - Multiple Clients

**Task**: Analyze profitability for 10 clients

**Steps**:
1. Prepare JSON configs for each client
2. Batch process with run_from_config.py
3. Generate reports for all clients
4. Compare performance across portfolio
5. Identify best/worst performers

**Output**: Portfolio analysis dashboard

---

## Key Achievements & Design Patterns

### Separation of Concerns
- **Simulator**: Pure math (no I/O, no frameworks)
- **Web App**: HTTP handling (no financial logic)
- **API**: Data transformation (request/response)
- **Database**: Persistence (no business logic)

### Scalability Considerations
- **Stateless endpoints**: Horizontal scaling possible
- **Database abstraction**: Could swap SQLite for PostgreSQL
- **API versioning**: /api/v1, /api/v2 support
- **Caching**: Results could be cached for identical inputs

### Security Features
- **Password hashing**: Werkzeug generate_password_hash
- **CSRF protection**: Flask-WTF forms
- **SQL injection prevention**: SQLAlchemy ORM
- **Authentication required**: Login gate on all features
- **Session management**: Secure cookies

### User Experience
- **Responsive design**: Mobile and desktop support
- **Real-time feedback**: AJAX requests
- **PWA support**: Offline capability with service workers
- **Intuitive interface**: Minimal learning curve
- **Multiple access methods**: Web UI, API, CLI

---

## Limitations & Future Enhancements

### Current Limitations
1. Simplified financial model (no tax, depreciation, financing)
2. Linear growth assumption (no seasonal patterns)
3. Single currency support
4. No multi-year scenarios
5. Limited to individual user scenarios

### Potential Enhancements
1. **Tax calculations**: Income tax, corporate tax, VAT
2. **Seasonal patterns**: Monthly variation factors
3. **Funding modeling**: Debt/equity financing scenarios
4. **Team payroll**: Employee salary calculations
5. **Inventory tracking**: Working capital changes
6. **Market analysis**: Competitive benchmarking
7. **Probability simulation**: Monte Carlo analysis
8. **API rate limiting**: Prevent abuse
9. **Team collaboration**: Shared scenarios
10. **Mobile app**: Native iOS/Android client

---

## Technical Installation & Deployment

### Development Setup
```bash
# Clone repository
git clone https://github.com/user/startup-simulator.git
cd startup-simulator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
export FLASK_APP=src/webapp.py
export FLASK_ENV=development
flask run
```

### Docker Deployment
```bash
# Build container
docker build -t startup-simulator .

# Run with Docker Compose
docker-compose up -d

# Application available at http://localhost:5000
```

### Production Deployment
```bash
# Using Gunicorn
gunicorn --workers 4 --bind 0.0.0.0:8000 src.webapp:app

# Or with Docker in production
docker run -p 8000:8000 startup-simulator
```

---

## Conclusion

The **Startup Profitability Simulator** demonstrates a complete software engineering project with:

✅ **Clear business purpose** - Solve real problem in financial education  
✅ **Thoughtful architecture** - Separated concerns and layers  
✅ **Technology selection** - Appropriate tools for each component  
✅ **Security mindedness** - User authentication and data protection  
✅ **Scalability design** - Supports growth and expansion  
✅ **User experience** - Intuitive and accessible interfaces  
✅ **Documentation** - Code clarity and project explanation  

This project successfully bridges the gap between complex financial modeling tools and simple calculators, providing value to entrepreneurs, students, and investors alike.

---

## Appendix: Formulas Reference

### Financial Formulas Used

**Break-Even Analysis**
```
Break-Even Units = Fixed Costs ÷ Contribution Margin
Contribution Margin = Price - Variable Cost per Unit
```

**Profitability Metrics**
```
Revenue = Units Sold × Price per Unit
Variable Costs = Units Sold × Variable Cost per Unit
Gross Profit = Revenue - Variable Costs
Operating Profit = Gross Profit - Fixed Costs
```

**Return Metrics**
```
ROI (%) = ((Return - Investment) ÷ Investment) × 100

Payback Period = When Cumulative Cash Flow = Initial Investment

IRR = Rate where NPV = 0
NPV = Σ(Cash Flow_t ÷ (1 + Rate)^t) for all periods t
```

**Customer Metrics (SaaS)**
```
LTV = (ARPU × Gross Margin) ÷ Monthly Churn Rate
ARPU = Average Revenue Per User
Retention = (Customers_start - Churn) ÷ Customers_start
```

---

**Document Version**: 1.0  
**Date Created**: April 8, 2026  
**Project Status**: Complete & Production-Ready

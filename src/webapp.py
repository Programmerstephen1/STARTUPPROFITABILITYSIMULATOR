"""
Web Application Controller for Startup Profitability Simulator.
Handles routing, persona management, and simulation logic.
"""
import io
import os
from flask import (
    Flask, render_template, request, redirect, url_for, flash,
    send_file, jsonify
)
from flask_login import (
    LoginManager, UserMixin, login_user, login_required,
    logout_user, current_user
)
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from simulator import (
    project_months, break_even_month, sensitivity_analysis,
    cohort_projection, calculate_roi, calculate_irr,
    calculate_payback_period, detailed_cash_flow_projection,
    generate_sensitivity_heatmap
)
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo
import scenarios

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY', 'dev-secret-key-change-in-production'
)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'sqlite:///' + os.path.join(
        os.path.dirname(__file__), '..', 'instance', 'users.db'
    )
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Initialize Flask-SocketIO for real-time features
try:
    from flask_socketio import SocketIO, emit, join_room, leave_room
    socketio = SocketIO(app, cors_allowed_origins="*")
    SOCKETIO_AVAILABLE = True
except ImportError:
    socketio = None
    emit = None
    join_room = None
    leave_room = None
    SOCKETIO_AVAILABLE = False
    print(
        "Warning: Flask-SocketIO not available. Real-time features disabled."
    )

# Try to import APScheduler for scheduled reports (optional)
try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.cron import CronTrigger
    import atexit
    import json
    from datetime import datetime, timedelta

    # Initialize scheduler
    scheduler = BackgroundScheduler()
    scheduler.start()

    # Shut down scheduler when app exits
    def shutdown_scheduler():
        try:
            if scheduler.running:
                scheduler.shutdown()
        except Exception:
            pass  # Scheduler might already be shut down

    atexit.register(shutdown_scheduler)
    SCHEDULER_AVAILABLE = True
except ImportError:
    # APScheduler not available, disable scheduled reports
    scheduler = None
    BackgroundScheduler = None
    CronTrigger = None
    SCHEDULER_AVAILABLE = False
    print(
        "Warning: APScheduler not available. "
        "Scheduled reports feature disabled."
    )


# User model
atexit.register(lambda: scheduler.shutdown())

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change this in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Set to True in production with HTTPS
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour session timeout

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    last_login = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# Analytics Models


class UserAnalytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    page = db.Column(db.String(200))
    data = db.Column(db.Text)  # JSON data
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    session_id = db.Column(db.String(100))
    ip_address = db.Column(db.String(45))


class PerformanceMetrics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    endpoint = db.Column(db.String(200), nullable=False)
    method = db.Column(db.String(10), nullable=False)
    response_time = db.Column(db.Float, nullable=False)
    status_code = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# Scheduled Reports Model


class ScheduledReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    # 'pdf', 'csv', 'analytics'
    report_type = db.Column(db.String(50), nullable=False)
    # 'daily', 'weekly', 'monthly'
    frequency = db.Column(db.String(20), nullable=False)
    next_run = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    last_run = db.Column(db.DateTime)
    config = db.Column(db.Text)  # JSON config for report parameters


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[
                           DataRequired(), Length(min=4, max=150)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[
                           DataRequired(), Length(min=4, max=150)])
    password = PasswordField('Password', validators=[DataRequired(), Length(
        min=8, message="Password must be at least 8 characters long")])
    confirm_password = PasswordField('Confirm Password', validators=[
                                     DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

# Analytics Functions


def track_user_action(action, page=None, data=None):
    """Track user actions for analytics."""
    if current_user.is_authenticated:
        analytics = UserAnalytics(
            user_id=current_user.id,
            action=action,
            page=page or request.path,
            data=str(data) if data else None,
            session_id=request.cookies.get('session'),
            ip_address=request.remote_addr
        )
        db.session.add(analytics)
        db.session.commit()


def track_performance(endpoint, method, response_time, status_code):
    """Track performance metrics."""
    user_id = current_user.id if current_user.is_authenticated else None
    metric = PerformanceMetrics(
        endpoint=endpoint,
        method=method,
        response_time=response_time,
        status_code=status_code,
        user_id=user_id
    )
    db.session.add(metric)
    db.session.commit()

# Scheduled Report Functions


def generate_scheduled_report(report_id):
    """Generate and send a scheduled report."""
    with app.app_context():
        report = db.session.get(ScheduledReport, report_id)
        if not report or not report.is_active:
            return

        user = db.session.get(User, report.user_id)
        if not user:
            return

        # Generate report based on type
        if report.report_type == 'analytics':
            # Generate analytics summary
            generate_analytics_summary(user.id)
            # Send email with analytics (placeholder - would need email
            # service)
            print("Sending analytics report to {}".format(user.username))

        elif report.report_type == 'pdf':
            # Generate PDF report with last simulation
            # This would need to be implemented based on user's last simulation
            print(f"Generating PDF report for {user.username}")

        # Update last run time and schedule next run
        report.last_run = datetime.utcnow()
        report.next_run = calculate_next_run(report.frequency, report.next_run)
        db.session.commit()


def calculate_next_run(frequency, current_next_run):
    """Calculate the next run time based on frequency."""
    if frequency == 'daily':
        return current_next_run + timedelta(days=1)
    elif frequency == 'weekly':
        return current_next_run + timedelta(weeks=1)
    elif frequency == 'monthly':
        # Add one month
        next_month = current_next_run.month + 1
        next_year = current_next_run.year
        if next_month > 12:
            next_month = 1
            next_year += 1
        return current_next_run.replace(year=next_year, month=next_month)
    return current_next_run


def generate_analytics_summary(user_id):
    """Generate analytics summary for a user."""
    user_actions = UserAnalytics.query.filter_by(user_id=user_id).order_by(
        UserAnalytics.timestamp.desc()).limit(100).all()

    summary = {
        'total_actions': len(user_actions),
        'page_views': {},
        'action_types': {},
        'recent_activity': []
    }

    for action in user_actions:
        page = action.page or 'unknown'
        summary['page_views'][page] = summary['page_views'].get(page, 0) + 1
        summary['action_types'][action.action] = summary['action_types'].get(
            action.action, 0) + 1

        if len(summary['recent_activity']) < 10:
            summary['recent_activity'].append({
                'action': action.action,
                'page': page,
                'timestamp': action.timestamp.strftime('%Y-%m-%d %H:%M')
            })

    return summary


def schedule_report_job(report):
    """Schedule a report job with APScheduler."""
    if not SCHEDULER_AVAILABLE or not scheduler:
        print(
            f"Warning: Cannot schedule report {report.id} - "
            "APScheduler not available"
        )
        return

    if report.frequency == 'daily':
        trigger = CronTrigger(hour=9, minute=0)  # 9 AM daily
    elif report.frequency == 'weekly':
        trigger = CronTrigger(day_of_week='mon', hour=9,
                              minute=0)  # Monday 9 AM
    elif report.frequency == 'monthly':
        trigger = CronTrigger(day=1, hour=9, minute=0)  # 1st of month 9 AM
    else:
        return

    scheduler.add_job(
        func=generate_scheduled_report,
        trigger=trigger,
        args=[report.id],
        id=f"report_{report.id}",
        replace_existing=True
    )

# Performance monitoring middleware


@app.before_request
def start_timer():
    import time
    request.start_time = time.time()


@app.after_request
def log_performance(response):
    import time
    if hasattr(request, 'start_time'):
        response_time = time.time() - request.start_time
        track_performance(request.path, request.method,
                          response_time, response.status_code)
    return response


# Try to register API, but handle failure gracefully if file is missing
try:
    from api import api
    app.register_blueprint(api)
except ImportError:
    pass

# --- 1. PERSONA DEFINITIONS ---
PERSONAS = {
    'SaaS': {
        'desc': 'Subscription business',
        'params': {
            'fixed_costs': 150000, 'price': 5000, 'variable_cost': 200,
            'initial_sales': 10, 'monthly_growth': 0.15, 'months': 24
        }
    },
    'Freemium': {
        'desc': 'Converting users',
        'params': {
            'fixed_costs': 200000, 'price': 1500, 'variable_cost': 50,
            'initial_sales': 500, 'monthly_growth': 0.10, 'months': 24
        }
    },
    'E-commerce': {
        'desc': 'Product margins',
        'params': {
            'fixed_costs': 50000, 'price': 3500, 'variable_cost': 2100,
            'initial_sales': 100, 'monthly_growth': 0.08, 'months': 12
        }
    },
    'Marketplace': {
        'desc': 'Take rate model',
        'params': {
            'fixed_costs': 120000, 'price': 500, 'variable_cost': 50,
            'initial_sales': 1000, 'monthly_growth': 0.12, 'months': 24
        }
    },
    'Consulting': {
        'desc': 'High margin services',
        'params': {
            'fixed_costs': 30000, 'price': 50000, 'variable_cost': 5000,
            'initial_sales': 2, 'monthly_growth': 0.05, 'months': 12
        }
    },
    'Hardware': {
        'desc': 'Upfront costs',
        'params': {
            'fixed_costs': 80000, 'price': 15000, 'variable_cost': 9000,
            'initial_sales': 20, 'monthly_growth': 0.07, 'months': 18
        }
    }
}


def preload_scenarios():
    """Ensure default scenarios exist in the scenarios folder."""
    existing = scenarios.list_scenarios()
    if not existing:
        for name, data in PERSONAS.items():
            scenarios.save_scenario(f"{name}_Default", data['params'])


# Run preload once on startup
preload_scenarios()


def get_defaults():
    """Return a safe default parameter set."""
    return PERSONAS['SaaS']['params'].copy()

# --- ROUTES ---


@app.route('/')
def home():
    """Render the landing page."""
    track_user_action('page_view', 'home')
    return render_template('simulator.html', mode='home', personas=PERSONAS)


@app.route('/simulator', methods=['GET', 'POST'])
@login_required
def simulator():
    """Main simulation route."""
    track_user_action('page_view', 'simulator')
    results = []
    break_even = 0
    params = get_defaults()

    # Handle 'Persona' selection from URL
    persona_key = request.args.get('persona')
    if persona_key and persona_key in PERSONAS:
        params = PERSONAS[persona_key]['params'].copy()
        # Convert decimal growth to percentage for display
        if params['monthly_growth'] < 1:
            params['monthly_growth'] *= 100

    # Handle 'Load Scenario'
    load_name = request.args.get('load')
    if load_name:
        loaded = scenarios.load_scenario(load_name)
        if loaded:
            params.update(loaded)
            if params['monthly_growth'] < 1:
                params['monthly_growth'] *= 100

    if request.method == 'POST':
        # Handle Save
        if request.form.get('save_name'):
            save_data = {
                'fixed_costs': float(request.form.get('fixed_costs')),
                'price': float(request.form.get('price')),
                'variable_cost': float(request.form.get('variable_cost')),
                'initial_sales': int(request.form.get('initial_sales')),
                'monthly_growth': (
                    float(request.form.get('monthly_growth')) / 100.0
                ),
                'months': int(request.form.get('months'))
            }
            scenarios.save_scenario(request.form.get('save_name'), save_data)

        # Handle Run
        try:
            # Update params from form
            params['fixed_costs'] = float(request.form.get('fixed_costs'))
            params['price'] = float(request.form.get('price'))
            params['variable_cost'] = float(request.form.get('variable_cost'))
            params['initial_sales'] = int(request.form.get('initial_sales'))
            params['monthly_growth'] = float(
                request.form.get('monthly_growth'))
            params['months'] = int(request.form.get('months'))

            results = project_months(
                params['fixed_costs'],
                params['price'],
                params['variable_cost'],
                params['initial_sales'],
                params['monthly_growth'] / 100.0,
                params['months']
            )
            break_even = break_even_month(results)
        except (ValueError, TypeError):
            pass

    return render_template(
        'simulator.html', mode='simulator', params=params,
        results=results, break_even=break_even
    )


@app.route('/sensitivity', methods=['GET', 'POST'])
@login_required
def sensitivity():
    """Sensitivity Analysis Route."""
    params = get_defaults()
    results = []
    if request.method == 'POST':
        try:
            params['fixed_costs'] = float(request.form.get('fixed_costs'))
            params['price'] = float(request.form.get('price'))
            params['variable_cost'] = float(request.form.get('variable_cost'))
            params['initial_sales'] = int(request.form.get('initial_sales'))
            params['monthly_growth'] = float(
                request.form.get('monthly_growth'))
            params['months'] = int(request.form.get('months'))

            vary = request.form.get('vary_param')
            rng = float(request.form.get('range_pct', 20))

            results = sensitivity_analysis(
                params['fixed_costs'], params['price'],
                params['variable_cost'], params['initial_sales'],
                params['monthly_growth'] / 100.0, params['months'],
                parameter=vary, variation_range=rng / 100.0
            )
        except (ValueError, TypeError):
            pass
    return render_template('simulator.html', mode='sensitivity',
                           params=params, results=results)


@app.route('/cohort', methods=['GET', 'POST'])
@login_required
def cohort():
    """Cohort Analysis Route."""
    results = []
    params = {'initial_users': 1000, 'arpu': 50, 'retention': 90, 'months': 12}
    if request.method == 'POST':
        try:
            params['initial_users'] = int(request.form.get('initial_users'))
            params['arpu'] = float(request.form.get('arpu'))
            params['retention'] = float(request.form.get('retention'))
            params['months'] = int(request.form.get('months'))
            churn = 1.0 - (params['retention'] / 100.0)
            results = cohort_projection(
                params['initial_users'], params['arpu'], churn,
                params['months'])
        except (ValueError, TypeError):
            pass
    return render_template('simulator.html', mode='cohort',
                           params=params, results=results)


@app.route('/compare', methods=['GET', 'POST'])
@login_required
def compare():
    """Scenario Comparison Route."""
    saved = scenarios.list_scenarios()
    results_a, results_b = [], []
    name_a, name_b = None, None
    if request.method == 'POST':
        name_a, name_b = request.form.get(
            'scenario_a'), request.form.get('scenario_b')
        if name_a and name_b:
            da = scenarios.load_scenario(name_a)
            db = scenarios.load_scenario(name_b)
            if da and db:
                results_a = project_months(
                    da['fixed_costs'], da['price'], da['variable_cost'],
                    da['initial_sales'], da['monthly_growth'], da['months']
                )
                results_b = project_months(
                    db['fixed_costs'], db['price'], db['variable_cost'],
                    db['initial_sales'], db['monthly_growth'], db['months']
                )
    return render_template(
        'simulator.html', mode='compare', saved=saved,
        results_a=results_a, results_b=results_b,
        name_a=name_a, name_b=name_b
    )


@app.route('/manage', methods=['GET', 'POST'])
@login_required
def manage():
    """Scenario Management Route."""
    if request.method == 'POST':
        if request.form.get('delete_name'):
            scenarios.delete_scenario(request.form.get('delete_name'))
    saved = scenarios.list_scenarios()
    return render_template('simulator.html', mode='manage', saved=saved)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('home'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            flash('Username already exists')
        else:
            new_user = User(username=form.username.data)
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/help')
def help():
    """Help and Documentation Route."""
    return render_template('simulator.html', mode='help')


@app.route('/dashboard')
@login_required
def dashboard():
    """User Dashboard Route."""
    track_user_action('page_view', 'dashboard')
    saved_scenarios = scenarios.list_scenarios()
    scenario_count = len(saved_scenarios)

    # Get some basic stats (you could expand this with a proper
    # analytics system)
    stats = {
        'total_scenarios': scenario_count,
        # Show last 5
        'recent_scenarios': saved_scenarios[:5] if saved_scenarios else [],
        'username': current_user.username
    }

    return render_template('dashboard.html', stats=stats,
                           saved_scenarios=saved_scenarios)


@app.route('/analytics')
@login_required
def analytics():
    """Analytics Dashboard Route."""
    track_user_action('page_view', 'analytics')

    # Get user analytics data
    user_actions = UserAnalytics.query.filter_by(
        user_id=current_user.id).order_by(
        UserAnalytics.timestamp.desc()).limit(100).all()

    # Get performance metrics
    performance_data = PerformanceMetrics.query.filter_by(
        user_id=current_user.id).order_by(
        PerformanceMetrics.timestamp.desc()).limit(50).all()

    # Aggregate analytics data
    analytics_data = {
        'total_actions': len(user_actions),
        'page_views': {},
        'action_types': {},
        'performance_avg': 0,
        'recent_activity': []
    }

    for action in user_actions:
        # Count page views
        page = action.page or 'unknown'
        analytics_data['page_views'][page] = analytics_data['page_views'].get(
            page, 0) + 1

        # Count action types
        analytics_data['action_types'][action.action] = (
            analytics_data['action_types'].get(action.action, 0) + 1)

        # Recent activity
        if len(analytics_data['recent_activity']) < 10:
            analytics_data['recent_activity'].append({
                'action': action.action,
                'page': page,
                'timestamp': action.timestamp.strftime('%Y-%m-%d %H:%M')
            })

    # Calculate average response time
    if performance_data:
        total_time = sum(p.response_time for p in performance_data)
        analytics_data['performance_avg'] = total_time / len(performance_data)

    return render_template('analytics.html', analytics=analytics_data)


@app.route('/scheduled-reports', methods=['GET', 'POST'])
@login_required
def scheduled_reports():
    """Manage scheduled reports."""
    track_user_action('page_view', 'scheduled-reports')

    if not SCHEDULER_AVAILABLE:
        flash('Scheduled reports feature is not available. Please install '
              'APScheduler to enable this feature.')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        if request.form.get('action') == 'create':
            # Create new scheduled report
            name = request.form.get('name')
            report_type = request.form.get('report_type')
            frequency = request.form.get('frequency')

            if name and report_type and frequency:
                next_run = calculate_next_run(frequency, datetime.utcnow())
                report = ScheduledReport(
                    user_id=current_user.id,
                    name=name,
                    report_type=report_type,
                    frequency=frequency,
                    next_run=next_run,
                    config=json.dumps({'created': True})
                )
                db.session.add(report)
                db.session.commit()

                # Schedule the job
                schedule_report_job(report)

                flash('Scheduled report created successfully!')
                return redirect(url_for('scheduled_reports'))

        elif request.form.get('action') == 'delete':
            report_id = request.form.get('report_id')
            report = ScheduledReport.query.filter_by(
                id=report_id, user_id=current_user.id).first()
            if report:
                # Remove from scheduler
                if scheduler:
                    try:
                        scheduler.remove_job(f"report_{report.id}")
                    except Exception:
                        pass  # Job might not exist

                db.session.delete(report)
                db.session.commit()
                flash('Scheduled report deleted!')

    # Get user's scheduled reports
    reports = ScheduledReport.query.filter_by(
        user_id=current_user.id).order_by(
        ScheduledReport.created_at.desc()).all()

    return render_template('scheduled_reports.html', reports=reports,
                           scheduler_available=SCHEDULER_AVAILABLE)


@app.route('/export/pdf', methods=['POST'])
@login_required
def export_pdf():
    """Export simulation results as PDF report."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Extract simulation data
    params = data.get('params', {})
    results = data.get('results', [])
    break_even = data.get('break_even', 0)

    # Create PDF buffer
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title = Paragraph(
        "Startup Profitability Simulation Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))

    # User and date
    user_info = Paragraph(
        f"Generated by: {current_user.username}", styles['Normal'])
    story.append(user_info)
    story.append(Spacer(1, 12))

    # Parameters section
    param_title = Paragraph("Simulation Parameters", styles['Heading2'])
    story.append(param_title)
    story.append(Spacer(1, 6))

    param_data = [
        ["Parameter", "Value"],
        ["Fixed Costs", f"${params.get('fixed_costs', 0):,.0f}"],
        ["Price per Unit", f"${params.get('price', 0):,.0f}"],
        ["Variable Cost per Unit", f"${params.get('variable_cost', 0):,.0f}"],
        ["Initial Sales", f"{params.get('initial_sales', 0):,.0f}"],
        ["Monthly Growth", f"{params.get('monthly_growth', 0):.1f}%"],
        ["Projection Months", str(params.get('months', 12))],
        ["Break-even Month",
            f"Month {break_even}" if break_even > 0 else "Not reached"]
    ]

    param_table = Table(param_data)
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(param_table)
    story.append(Spacer(1, 20))

    # Results section
    results_title = Paragraph("Monthly Results", styles['Heading2'])
    story.append(results_title)
    story.append(Spacer(1, 6))

    if results:
        # Prepare table data
        table_data = [["Month", "Units Sold", "Revenue",
                       "Variable Costs", "Fixed Costs", "Profit",
                       "Cumulative Profit"]]

        for month_data in results:
            table_data.append([
                str(month_data.get('month', 0)),
                f"{month_data.get('units_sold', 0):,.0f}",
                f"${month_data.get('revenue', 0):,.0f}",
                f"${month_data.get('variable_costs', 0):,.0f}",
                f"${month_data.get('fixed_costs', 0):,.0f}",
                f"${month_data.get('profit', 0):,.0f}",
                f"${month_data.get('cumulative_profit', 0):,.0f}"
            ])

        results_table = Table(table_data)
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        story.append(results_table)

    # Build PDF
    doc.build(story)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True,
                     download_name='simulation_report.pdf',
                     mimetype='application/pdf')


@app.route('/advanced', methods=['GET', 'POST'])
@login_required
def advanced():
    """Advanced Financial Metrics Route."""
    results = {}
    params = get_defaults()
    params['initial_investment'] = 50000  # Default initial investment

    if request.method == 'POST':
        try:
            # Get parameters
            params['fixed_costs'] = float(request.form.get('fixed_costs'))
            params['price'] = float(request.form.get('price'))
            params['variable_cost'] = float(request.form.get('variable_cost'))
            params['initial_sales'] = int(request.form.get('initial_sales'))
            params['monthly_growth'] = float(
                request.form.get('monthly_growth')) / 100.0
            params['months'] = int(request.form.get('months'))
            params['initial_investment'] = float(
                request.form.get('initial_investment', 50000))

            # Generate projections
            basic_projection = project_months(
                **{k: v for k, v in params.items()
                   if k != 'initial_investment'})
            cash_flows = detailed_cash_flow_projection(**params)

            # Calculate metrics
            total_returns = (
                cash_flows[-1]['cumulative_profit'] if cash_flows else 0)
            roi = calculate_roi(params['initial_investment'], total_returns)

            # Prepare cash flows for IRR (negative initial investment +
            # positive cash flows)
            irr_cash_flows = [-params['initial_investment']] + \
                [cf['net_cash_flow'] for cf in cash_flows]
            irr = calculate_irr(irr_cash_flows) * 100  # Convert to percentage

            # Payback period
            monthly_cf = [cf['net_cash_flow'] for cf in cash_flows]
            payback = calculate_payback_period(
                params['initial_investment'], monthly_cf)

            # Sensitivity heatmap
            heatmap_data = None
            if request.form.get('generate_heatmap'):
                param1 = request.form.get('heatmap_param1', 'price')
                param2 = request.form.get('heatmap_param2', 'variable_cost')
                heatmap_data = generate_sensitivity_heatmap(
                    **{k: v for k, v in params.items()
                       if k != 'initial_investment'},
                    param1=param1, param2=param2)

            results = {
                'basic_projection': basic_projection,
                'cash_flows': cash_flows,
                'roi': round(roi, 2),
                'irr': round(irr, 2),
                'payback_period': round(payback, 1),
                'total_returns': round(total_returns, 2),
                'heatmap_data': heatmap_data
            }

        except (ValueError, TypeError) as e:
            flash(f'Error in calculation: {str(e)}')

    return render_template('simulator.html', mode='advanced',
                           params=params, results=results)


# SocketIO event handlers for real-time collaboration
if SOCKETIO_AVAILABLE:
    @socketio.on('join')
    def handle_join(data):
        """Handle user joining a room."""
        room = data.get('room', 'general')
        username = data.get('username', 'Anonymous')
        join_room(room)
        emit('user joined', {'username': username},
             room=room, skip_sid=request.sid)

    @socketio.on('chat message')
    def handle_chat_message(data):
        """Handle chat messages."""
        room = data.get('room', 'general')
        emit('chat message', data, room=room, skip_sid=request.sid)

    @socketio.on('leave')
    def handle_leave(data):
        """Handle user leaving a room."""
        room = data.get('room', 'general')
        username = data.get('username', 'Anonymous')
        leave_room(room)
        emit('user left', {'username': username},
             room=room, skip_sid=request.sid)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print(f"SOCKETIO_AVAILABLE: {SOCKETIO_AVAILABLE}")
    print(f"socketio object: {socketio}")
    if SOCKETIO_AVAILABLE:
        print("Starting with SocketIO...")
        socketio.run(app, debug=True, port=5002)
    else:
        print("Starting without SocketIO...")
        app.run(debug=True, port=5002)

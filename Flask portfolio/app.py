# app.py - Main Flask Application
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///portfolio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Database Models
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    github_url = db.Column(db.String(300), nullable=False)
    demo_url = db.Column(db.String(300))
    technologies = db.Column(db.String(300))
    image_url = db.Column(db.String(300))
    category = db.Column(db.String(100))
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Project {self.title}>'


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    proficiency = db.Column(db.Integer, default=50)

    def __repr__(self):
        return f'<Skill {self.name}>'


class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    date_sent = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Contact {self.name}>'


# Routes
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/projects')
def projects():
    all_projects = Project.query.order_by(Project.date_created.desc()).all()
    return render_template('projects.html', projects=all_projects)


@app.route('/project/<int:id>')
def project_detail(id):
    project = Project.query.get_or_404(id)
    return render_template('project_detail.html', project=project)


@app.route('/skills')
def skills():
    all_skills = Skill.query.order_by(Skill.category, Skill.proficiency.desc()).all()
    skills_by_category = {}
    for skill in all_skills:
        if skill.category not in skills_by_category:
            skills_by_category[skill.category] = []
        skills_by_category[skill.category].append(skill)
    return render_template('skills.html', skills_by_category=skills_by_category)


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        new_contact = Contact(name=name, email=email, message=message)
        db.session.add(new_contact)
        db.session.commit()

        flash('Thank you for your message! I will get back to you soon.', 'success')
        return redirect(url_for('contact'))

    return render_template('contact.html')


@app.route('/add_project', methods=['GET', 'POST'])
def add_project():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        github_url = request.form.get('github_url')
        demo_url = request.form.get('demo_url')
        technologies = request.form.get('technologies')
        image_url = request.form.get('image_url')
        category = request.form.get('category')

        new_project = Project(
            title=title,
            description=description,
            github_url=github_url,
            demo_url=demo_url,
            technologies=technologies,
            image_url=image_url,
            category=category
        )

        db.session.add(new_project)
        db.session.commit()

        flash('Project added successfully!', 'success')
        return redirect(url_for('projects'))

    return render_template('add_project.html')


@app.route('/add_skill', methods=['GET', 'POST'])
def add_skill():
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        proficiency = request.form.get('proficiency')

        new_skill = Skill(name=name, category=category, proficiency=proficiency)
        db.session.add(new_skill)
        db.session.commit()

        flash('Skill added successfully!', 'success')
        return redirect(url_for('skills'))

    return render_template('add_skill.html')


# Initialize database and add sample data
def init_db():
    with app.app_context():
        db.create_all()

        # Check if we already have data
        if Project.query.count() == 0:
            # Add sample projects
            sample_projects = [
                Project(
                    title="Customer Churn Prediction",
                    description="Machine learning model to predict customer churn using Random Forest and XGBoost algorithms. Achieved 92% accuracy with comprehensive feature engineering.",
                    github_url="https://github.com/hassanahmed/churn-prediction",
                    technologies="Python, Scikit-learn, Pandas, XGBoost, Matplotlib",
                    category="Machine Learning",
                    image_url="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800"
                ),
                Project(
                    title="Sentiment Analysis API",
                    description="RESTful API for real-time sentiment analysis using BERT transformers. Processes social media data and provides sentiment scores.",
                    github_url="https://github.com/hassanahmed/sentiment-api",
                    demo_url="https://sentiment-api-demo.com",
                    technologies="Python, Flask, BERT, Transformers, Docker",
                    category="NLP",
                    image_url="https://images.unsplash.com/photo-1555949963-aa79dcee981c?w=800"
                ),
                Project(
                    title="Data Visualization Dashboard",
                    description="Interactive dashboard for business analytics with real-time data updates. Built with modern web technologies.",
                    github_url="https://github.com/hassanahmed/data-dashboard",
                    technologies="Python, Plotly, Dash, PostgreSQL",
                    category="Data Visualization",
                    image_url="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800"
                )
            ]

            for project in sample_projects:
                db.session.add(project)

            # Add sample skills
            sample_skills = [
                Skill(name="Python", category="Programming Languages", proficiency=95),
                Skill(name="SQL", category="Programming Languages", proficiency=85),
                Skill(name="JavaScript", category="Programming Languages", proficiency=80),
                Skill(name="Machine Learning", category="Data Science", proficiency=90),
                Skill(name="Deep Learning", category="Data Science", proficiency=85),
                Skill(name="Data Visualization", category="Data Science", proficiency=88),
                Skill(name="Flask", category="Frameworks", proficiency=90),
                Skill(name="TensorFlow", category="Frameworks", proficiency=80),
                Skill(name="PyTorch", category="Frameworks", proficiency=75),
            ]

            for skill in sample_skills:
                db.session.add(skill)

            db.session.commit()
            print("✓ Database initialized with sample data!")


if __name__ == '__main__':
    init_db()
    app.run(debug=True)

# ==============================================================================
# TEMPLATES - Create these files in a 'templates' folder
# ==============================================================================

# templates/base.html
"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Hassan Ahmed - Data Scientist{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <!-- Navigation -->
    <nav class="navbar">
        <div class="container">
            <a href="{{ url_for('home') }}" class="nav-brand">Hassan Ahmed</a>
            <ul class="nav-menu" id="nav-menu">
                <li><a href="{{ url_for('home') }}" class="nav-link">Home</a></li>
                <li><a href="{{ url_for('about') }}" class="nav-link">About</a></li>
                <li><a href="{{ url_for('projects') }}" class="nav-link">Projects</a></li>
                <li><a href="{{ url_for('skills') }}" class="nav-link">Skills</a></li>
                <li><a href="{{ url_for('contact') }}" class="nav-link">Contact</a></li>
            </ul>
            <div class="hamburger" id="hamburger">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    </nav>

    <!-- Flash Messages -->
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            <div class="flash-container">
                {% for category, message in messages %}
                    <div class="flash flash-{{ category }}">{{ message }}</div>
                {% endfor %}
            </div>
        {% endif %}
    {% endwith %}

    <!-- Main Content -->
    {% block content %}{% endblock %}

    <!-- Footer -->
    <footer class="footer">
        <div class="container">
            <div class="footer-content">
                <p>&copy; 2024 Hassan Ahmed. All rights reserved.</p>
                <div class="social-links">
                    <a href="https://github.com/hassanahmed" target="_blank"><i class="fab fa-github"></i></a>
                    <a href="https://linkedin.com/in/hassanahmed" target="_blank"><i class="fab fa-linkedin"></i></a>
                    <a href="mailto:hassan@example.com"><i class="fas fa-envelope"></i></a>
                </div>
            </div>
        </div>
    </footer>

    <script src="{{ url_for('static', filename='js/script.js') }}"></script>
</body>
</html>
"""

# templates/home.html
"""
{% extends "base.html" %}

{% block content %}
<section class="hero">
    <div class="hero-overlay"></div>
    <div class="hero-background"></div>
    <div class="container hero-container">
        <div class="hero-content">
            <h1 class="hero-title">Hi, I'm <span class="gradient-text">Hassan Ahmed</span></h1>
            <h2 class="hero-subtitle">Data Scientist & Machine Learning Engineer</h2>
            <p class="hero-description">
                Transforming data into actionable insights. Passionate about building intelligent systems
                that solve real-world problems using machine learning and artificial intelligence.
            </p>
            <div class="hero-buttons">
                <a href="{{ url_for('projects') }}" class="btn btn-primary">
                    <i class="fas fa-folder-open"></i> View Projects
                </a>
                <a href="{{ url_for('contact') }}" class="btn btn-secondary">
                    <i class="fas fa-envelope"></i> Get in Touch
                </a>
            </div>
        </div>
    </div>
    <div class="scroll-indicator">
        <div class="mouse"></div>
    </div>
</section>

<section class="features">
    <div class="container">
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-icon">
                    <i class="fas fa-brain"></i>
                </div>
                <h3>Machine Learning</h3>
                <p>Building predictive models and intelligent systems using state-of-the-art ML algorithms.</p>
            </div>
            <div class="feature-card">
                <div class="feature-icon">
                    <i class="fas fa-chart-line"></i>
                </div>
                <h3>Data Analysis</h3>
                <p>Extracting meaningful insights from complex datasets through advanced analytics.</p>
            </div>
            <div class="feature-card">
                <div class="feature-icon">
                    <i class="fas fa-code"></i>
                </div>
                <h3>Full Stack Development</h3>
                <p>Creating end-to-end solutions with modern web technologies and frameworks.</p>
            </div>
        </div>
    </div>
</section>
{% endblock %}
"""

# templates/projects.html
"""
{% extends "base.html" %}

{% block title %}Projects - Hassan Ahmed{% endblock %}

{% block content %}
<section class="page-header">
    <div class="container">
        <h1>My Projects</h1>
        <p>Explore my data science and machine learning projects</p>
    </div>
</section>

<section class="projects-section">
    <div class="container">
        <div class="section-header">
            <a href="{{ url_for('add_project') }}" class="btn btn-primary">
                <i class="fas fa-plus"></i> Add New Project
            </a>
        </div>

        {% if projects %}
        <div class="projects-grid">
            {% for project in projects %}
            <div class="project-card">
                <div class="project-image" style="background-image: url('{{ project.image_url or "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800" }}')">
                    <div class="project-overlay">
                        <span class="project-category">{{ project.category }}</span>
                    </div>
                </div>
                <div class="project-content">
                    <h3>{{ project.title }}</h3>
                    <p>{{ project.description[:150] }}...</p>
                    <div class="project-tech">
                        {% for tech in project.technologies.split(',')[:3] %}
                            <span class="tech-tag">{{ tech.strip() }}</span>
                        {% endfor %}
                    </div>
                    <div class="project-links">
                        <a href="{{ project.github_url }}" target="_blank" class="project-link">
                            <i class="fab fa-github"></i> GitHub
                        </a>
                        {% if project.demo_url %}
                        <a href="{{ project.demo_url }}" target="_blank" class="project-link">
                            <i class="fas fa-external-link-alt"></i> Demo
                        </a>
                        {% endif %}
                        <a href="{{ url_for('project_detail', id=project.id) }}" class="project-link">
                            <i class="fas fa-info-circle"></i> Details
                        </a>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        {% else %}
        <div class="empty-state">
            <i class="fas fa-folder-open"></i>
            <p>No projects yet. Add your first project!</p>
        </div>
        {% endif %}
    </div>
</section>
{% endblock %}
"""

# templates/add_project.html
"""
{% extends "base.html" %}

{% block title %}Add Project - Hassan Ahmed{% endblock %}

{% block content %}
<section class="page-header">
    <div class="container">
        <h1>Add New Project</h1>
    </div>
</section>

<section class="form-section">
    <div class="container">
        <div class="form-container">
            <form method="POST" class="project-form">
                <div class="form-group">
                    <label for="title">Project Title *</label>
                    <input type="text" id="title" name="title" required>
                </div>

                <div class="form-group">
                    <label for="description">Description *</label>
                    <textarea id="description" name="description" rows="5" required></textarea>
                </div>

                <div class="form-group">
                    <label for="github_url">GitHub URL *</label>
                    <input type="url" id="github_url" name="github_url" required>
                </div>

                <div class="form-group">
                    <label for="demo_url">Demo URL (optional)</label>
                    <input type="url" id="demo_url" name="demo_url">
                </div>

                <div class="form-group">
                    <label for="technologies">Technologies (comma-separated)</label>
                    <input type="text" id="technologies" name="technologies" placeholder="Python, Flask, SQL">
                </div>

                <div class="form-group">
                    <label for="image_url">Image URL</label>
                    <input type="url" id="image_url" name="image_url">
                </div>

                <div class="form-group">
                    <label for="category">Category</label>
                    <select id="category" name="category">
                        <option value="Machine Learning">Machine Learning</option>
                        <option value="Data Science">Data Science</option>
                        <option value="Web Development">Web Development</option>
                        <option value="NLP">NLP</option>
                        <option value="Computer Vision">Computer Vision</option>
                        <option value="Other">Other</option>
                    </select>
                </div>

                <button type="submit" class="btn btn-primary">
                    <i class="fas fa-save"></i> Add Project
                </button>
            </form>
        </div>
    </div>
</section>
{% endblock %}
"""

# static/css/style.css - Save as static/css/style.css
"""
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

:root {
    --primary: #667eea;
    --secondary: #764ba2;
    --accent: #f093fb;
    --dark: #1a1a2e;
    --light: #f8f9fa;
    --text: #2d3748;
    --gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --gradient-2: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    --gradient-3: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Poppins', sans-serif;
    color: var(--text);
    line-height: 1.6;
    overflow-x: hidden;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

/* Navbar */
.navbar {
    position: fixed;
    top: 0;
    width: 100%;
    background: rgba(26, 26, 46, 0.95);
    backdrop-filter: blur(10px);
    padding: 1rem 0;
    z-index: 1000;
    box-shadow: 0 2px 20px rgba(0, 0, 0, 0.1);
}

.navbar .container {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.nav-brand {
    font-size: 1.5rem;
    font-weight: 700;
    background: var(--gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-decoration: none;
}

.nav-menu {
    display: flex;
    list-style: none;
    gap: 2rem;
}

.nav-link {
    color: white;
    text-decoration: none;
    font-weight: 500;
    transition: all 0.3s ease;
    position: relative;
}

.nav-link::after {
    content: '';
    position: absolute;
    bottom: -5px;
    left: 0;
    width: 0;
    height: 2px;
    background: var(--gradient);
    transition: width 0.3s ease;
}

.nav-link:hover::after {
    width: 100%;
}

.hamburger {
    display: none;
    flex-direction: column;
    cursor: pointer;
}

.hamburger span {
    width: 25px;
    height: 3px;
    background: white;
    margin: 3px 0;
    transition: 0.3s;
}

/* Hero Section */
.hero {
    height: 100vh;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.hero-background {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: var(--gradient);
    opacity: 0.9;
}

.hero-background::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: url('https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1920');
    background-size: cover;
    background-position: center;
    opacity: 0.3;
}

.hero-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 20% 50%, rgba(102, 126, 234, 0.4), transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(118, 75, 162, 0.4), transparent 50%);
    animation: pulse 15s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 0.6; }
    50% { opacity: 0.8; }
}

.hero-container {
    position: relative;
    z-index: 1;
    text-align: center;
}

.hero-title {
    font-size: 4rem;
    color: white;
    margin-bottom: 1rem;
    animation: fadeInUp 1s ease;
}

.gradient-text {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-subtitle {
    font-size: 2rem;
    color: rgba(255, 255, 255, 0.9);
    margin-bottom: 1.5rem;
    animation: fadeInUp 1s ease 0.2s both;
}

.hero-description {
    font-size: 1.2rem;
    color: rgba(255, 255, 255, 0.8);
    max-width: 700px;
    margin: 0 auto 2rem;
    animation: fadeInUp 1s ease 0.4s both;
}

.hero-buttons {
    display: flex;
    gap: 1.5rem;
    justify-content: center;
    animation: fadeInUp 1s ease 0.6s both;
}

.btn {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 1rem 2rem;
    border-radius: 50px;
    text-decoration: none;
    font-weight: 600;
    transition: all 0.3s ease;
    border: none;
    cursor: pointer;
}

.btn-primary {
    background: white;
    color: var(--primary);
}

.btn-primary:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 30px rgba(255, 255, 255, 0.3);
}

.btn-secondary {
    background: transparent;
    color: white;
    border: 2px solid white;
}

.btn-secondary:hover {
    background: white;
    color: var(--primary);
    transform: translateY(-3px);
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.scroll-indicator {
    position: absolute;
    bottom: 30px;
    left: 50%;
    transform: translateX(-50%);
    animation: bounce 2s infinite;
}

.mouse {
    width: 30px;
    height: 50px;
    border: 2px solid white;
    border-radius: 20px;
    position: relative;
}

.mouse::before {
    content: '';
    position: absolute;
    top: 10px;
    left: 50%;
    transform: translateX(-50%);
    width: 6px;
    height: 10px;
    background: white;
    border-radius: 3px;
    animation: scroll 1.5s infinite;
}

@keyframes scroll {
    0% { opacity: 1; transform: translateX(-50%) translateY(0); }
    100% { opacity: 0; transform: translateX(-50%) translateY(15px); }
}

@keyframes bounce {
    0%, 20%, 50%, 80%, 100% { transform: translateX(-50%) translateY(0); }
    40% { transform: translateX(-50%) translateY(-10px); }
    60% { transform: translateX(-50%) translateY(-5px); }
}

/* Features Section */
.features {
    padding: 100px 0;
    background: var(--light);
}

.features-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 3rem;
}

.feature-card {
    background: white;
    padding: 3rem 2rem;
    border-radius: 20px;
    text-align: center;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-10px);
}

.feature-icon {
    width: 80px;
    height: 80px;
    margin: 0 auto 1.5rem;
    background: var(--gradient);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
    color: white;
}

.feature-card h3 {
    margin-bottom: 1rem;
    color: var(--dark);
}

/* Projects Section */
.projects-section {
    padding: 80px 0;
    background: var(--light);
}

.page-header {
    background: var(--gradient);
    color: white;
    padding: 150px 0 80px;
    text-align: center;
    margin-bottom: 80px;
}

.page-header h1 {
    font-size: 3.5rem;
    margin-bottom: 1rem;
}

.section-header {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 3rem;
}

.projects-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 2.5rem;
}

.project-card {
    background: white;
    border-radius: 20px;
    overflow: hidden;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s ease;
}

.project-card:hover {
    transform: translateY(-10px);
}

.project-image {
    height: 200px;
    background-size: cover;
    background-position: center;
    position: relative;
}

.project-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: linear-gradient(to bottom, rgba(0,0,0,0.3), transparent);
    display: flex;
    align-items: flex-start;
    padding: 1rem;
}

.project-category {
    background: white;
    color: var(--primary);
    padding: 0.3rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
}

.project-content {
    padding: 2rem;
}

.project-content h3 {
    margin-bottom: 1rem;
    color: var(--dark);
}

.project-tech {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin: 1.5rem 0;
}

.tech-tag {
    background: var(--gradient);
    color: white;
    padding: 0.3rem 1rem;
    border-radius: 15px;
    font-size: 0.85rem;
}

.project-links {
    display: flex;
    gap: 1rem;
    margin-top: 1.5rem;
}

.project-link {
    color: var(--primary);
    text-decoration: none;
    font-weight: 600;
    transition: color 0.3s;
}

.project-link:hover {
    color: var(--secondary);
}

/* Form Section */
.form-section {
    padding: 80px 0;
    background: var(--light);
}

.form-container {
    max-width: 700px;
    margin: 0 auto;
    background: white;
    padding: 3rem;
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.form-group {
    margin-bottom: 1.5rem;
}

.form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 600;
    color: var(--dark);
}

.form-group input,
.form-group textarea,
.form-group select {
    width: 100%;
    padding: 0.8rem;
    border: 2px solid #e2e8f0;
    border-radius: 10px;
    font-family: inherit;
    transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
    outline: none;
    border-color: var(--primary);
}

/* Flash Messages */
.flash-container {
    position: fixed;
    top: 80px;
    right: 20px;
    z-index: 1001;
}

.flash {
    padding: 1rem 1.5rem;
    border-radius: 10px;
    margin-bottom: 1rem;
    animation: slideIn 0.5s ease;
}

.flash-success {
    background: #10b981;
    color: white;
}

@keyframes slideIn {
    from {
        transform: translateX(400px);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

/* Footer */
.footer {
    background: var(--dark);
    color: white;
    padding: 2rem 0;
    text-align: center;
}

.footer-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.social-links {
    display: flex;
    gap: 1.5rem;
}

.social-links a {
    color: white;
    font-size: 1.5rem;
    transition: color 0.3s;
}

.social-links a:hover {
    color: var(--accent);
}

/* Responsive */
@media (max-width: 768px) {
    .hamburger {
        display: flex;
    }

    .nav-menu {
        position: fixed;
        left: -100%;
        top: 70px;
        flex-direction: column;
        background: var(--dark);
        width: 100%;
        text-align: center;
        transition: 0.3s;
        padding: 2rem 0;
    }

    .nav-menu.active {
        left: 0;
    }

    .hero-title {
        font-size: 2.5rem;
    }

    .hero-subtitle {
        font-size: 1.5rem;
    }

    .hero-buttons {
        flex-direction: column;
        align-items: center;
    }

    .footer-content {
        flex-direction: column;
        gap: 1rem;
    }
}
"""

# static/js/script.js
"""
// Mobile Navigation
const hamburger = document.getElementById('hamburger');
const navMenu = document.getElementById('nav-menu');

if (hamburger) {
    hamburger.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });
}

// Close mobile menu when clicking a link
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
        navMenu.classList.remove('active');
    });
});

// Smooth scroll
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Auto-hide flash messages
setTimeout(() => {
    const flashMessages = document.querySelectorAll('.flash');
    flashMessages.forEach(msg => {
        msg.style.animation = 'slideOut 0.5s ease forwards';
        setTimeout(() => msg.remove(), 500);
    });
}, 5000);

// Navbar background on scroll
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 100) {
        navbar.style.background = 'rgba(26, 26, 46, 1)';
    } else {
        navbar.style.background = 'rgba(26, 26, 46, 0.95)';
    }
});
"""
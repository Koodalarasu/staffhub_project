# STAFF HUB - Staff & Student Management System

A complete, production-ready web application built with Django, MySQL, and generic HTML/CSS/JS.

## Features
- **Role-based Authentication**: Admin (Django Superuser), Staff, and Student roles.
- **Staff Management**: Add, Edit, Delete, View Staff members.
- **Student Management**: Add, Edit, Delete, View Students.
- **Attendance**: Track attendance for staff and students.
- **Performance**: Monitor academic and professional performance.
- **Dashboard**: Real-time analytics and charts.
- **Search**: Live search functionality without page reload.
- **Modern UI**: Clean, responsive layout with Sidebar and Navbar.

## Tech Stack
- **Backend**: Django 6.0, Python
- **Database**: MySQL
- **Frontend**: HTML5, Vanilla CSS3, Vanilla JavaScript (ES6)

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- MySQL Server installed and running

### 2. Database Setup
1. Open MySQL Command Line or Workbench.
2. Create the database:
   ```sql
   CREATE DATABASE staffhub_db;
   ```
3. Update `staffhub_project/settings.py` with your MySQL credentials (USER, PASSWORD) if they differ from `root` / `` (empty).

### 3. Installation
1. Clone or download this repository.
2. Navigate to the project directory:
   ```bash
   cd staffhub_project
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 4. Database Migration
Run the following commands to create database tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Admin User
Create a superuser to access the admin panel and dashboard:
```bash
python manage.py createsuperuser
```

### 6. Run Server
Start the development server:
```bash
python manage.py runserver
```

### 7. Access the Application
- Open your browser and go to `http://127.0.0.1:8000/`
- **Login**: Use the superuser credentials you created.
- **Admin Panel**: `http://127.0.0.1:8000/admin/`

## Project Structure
- `core/`: Main app containing Models, Views, Forms, and URLs.
- `templates/`: HTML templates for UI.
- `static/`: CSS and JavaScript files.
- `staffhub_project/`: Project settings and configuration.

# Django Task Manager

A task management web application built with Python and Django.

## Live Demo

https://django-task-manager-6id5.onrender.com

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Active Tasks
![Active Tasks](screenshots/active-tasks.png)

### Completed Tasks
![Completed Tasks](screenshots/completed-tasks.png)

## Features

- User registration and authentication
- Create, edit and delete tasks
- Mark tasks as completed
- Restore completed tasks
- Search tasks by title
- Sort tasks
- Pagination
- User-specific task management
- Task statistics

## Technologies

- Python
- Django
- PostgreSQL
- HTML
- CSS
- JavaScript
- Docker
- Git and GitHub

## Installation

1. Clone the repository:

  
   git clone https://github.com/kairat-backend/django-task-manager.git
   
2. Open the project folder:

  
   cd django-task-manager
   
3. Create a virtual environment:

  
   python -m venv .venv
   
4. Activate the virtual environment:

  
   .venv\Scripts\activate
   
5. Install dependencies:

  
   pip install -r requirements.txt
   
6. Create a .env file and add your own Django SECRET_KEY:

  
   SECRET_KEY=your-secret-key
   
7. Apply migrations:

  
   python manage.py migrate
   
8. Run the development server:

  
   python manage.py runserver
   
## Status

Completed — the application is deployed and running.
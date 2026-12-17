# Django Task Manager

A task management web application built with Python and Django.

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
- SQLite
- HTML
- CSS
- JavaScript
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

  
   pip install Django python-dotenv
   
6. Create a .env file and add your own Django SECRET_KEY:

  
   SECRET_KEY=your-secret-key
   
7. Apply migrations:

  
   python manage.py migrate
   
8. Run the development server:

  
   python manage.py runserver
   
## Status

The project is under development.
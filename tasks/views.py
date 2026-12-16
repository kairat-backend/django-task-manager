from django.shortcuts import render, redirect, get_object_or_404
from .models import Task
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from urllib.parse import urlencode

@login_required
def glav(request):
    active_tasks = Task.objects.filter(user=request.user, completed=False)
    completed_task = Task.objects.filter(user=request.user, completed=True)

    poisk = request.GET.get('search', '')
    if poisk:
        active_tasks = active_tasks.filter(title__icontains=poisk)

    sort = request.GET.get('sort', 'new')
    sort_options = {
        'new': '-created_at',
        'old': 'created_at',
        'title': 'title'
    }

    if sort not in sort_options:
        sort = 'new'

    active_tasks = active_tasks.order_by(sort_options[sort])

    paginator = Paginator(active_tasks, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    stats = Task.objects.filter(user=request.user).aggregate(
        total_count=Count('id'),
        completed_count=Count('id', filter=Q(completed=True)),
        active_count=Count('id', filter=Q(completed=False))
    )

    total_tasks = stats['total_count']
    completed_count = stats['completed_count']
    active_count = stats['active_count']

    return render(request, 'glav.html', { 'completed_task' : completed_task, 'poisk' : poisk, 'total_tasks' : total_tasks, 'completed_count' : completed_count, 'active_count' : active_count, 'sort' : sort, 'page_obj' : page_obj})

@login_required
def add_task(request):
    if request.method != "POST":
        return redirect('/')

    title = request.POST.get('title', '').strip()

    if not title:
        messages.error(request, 'Название не может быть пустым')

    elif len(title) > 200:
        messages.error(request, 'Название не должно превышать 200 символов')

    else:
        Task.objects.create(
            user=request.user,
            title=title,
            completed=False
        )
        messages.success(request, 'Задача успешно добавлена')

    return redirect('/')

@login_required
def complete_task(request, task_id):
    if request.method != 'POST':
        return redirect('/')
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = True
    task.save()
    return redirect('/')

@login_required
def delete_task(request, task_id):
    if request.method != "POST":
        return redirect('/')
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    messages.success(request, 'Задача успешно удалена')
    return redirect('/')

@login_required
def update_task(request, task_id):
    if request.method != "POST":
        return redirect('/')

    task = get_object_or_404(Task, id=task_id, user=request.user)
    title = request.POST.get('title', '').strip()

    if not title:
        messages.error(request, 'Задача пустая')

    elif len(title) > 200:
        messages.error(request, 'Название не должно превышать 200 символов')

    else:
        task.title = title
        task.save()
        messages.success(request, 'Задача успешно обновлена')

    return redirect('/')

@login_required
def restore_task(request, task_id):
    if request.method != "POST":
        return redirect('/')
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = False
    task.save()
    sort = request.POST.get('sort', 'new')
    search = request.POST.get('search', '')
    return redirect(f'/?sort={sort}&search={search}')

def register_user(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            login(request, user)
            return redirect('/')

    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})

def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})

def logout_user(request):
    if request.method == 'POST':
        logout(request)

    return redirect('/login/')

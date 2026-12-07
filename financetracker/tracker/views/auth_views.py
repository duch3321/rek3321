from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tracker.forms import RegisterForm, LoginForm
from tracker.models import UserProfile


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}! 👋')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'tracker/auth/login.html', {'form': form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # signal may have already created profile; use get_or_create to be safe
            UserProfile.objects.get_or_create(user=user)
            _create_default_categories(user)
            login(request, user)
            messages.success(request, f'Welcome to FinTrack, {user.first_name or user.username}! 🎉')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'tracker/auth/register.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


def _create_default_categories(user):
    from tracker.models import Category
    defaults = [
        ('🍔', 'Food & Dining', '#FF6B6B', 'expense'),
        ('🛒', 'Groceries', '#43C6AC', 'expense'),
        ('🚗', 'Transport', '#45B7D1', 'expense'),
        ('🏠', 'Housing', '#6C63FF', 'expense'),
        ('💡', 'Utilities', '#FFEAA7', 'expense'),
        ('💊', 'Health', '#96CEB4', 'expense'),
        ('🎬', 'Entertainment', '#FF8C42', 'expense'),
        ('👕', 'Shopping', '#DDA0DD', 'expense'),
        ('📚', 'Education', '#4ECDC4', 'expense'),
        ('✈️', 'Travel', '#98D8C8', 'expense'),
        ('💼', 'Salary', '#43C6AC', 'income'),
        ('📈', 'Investments', '#6C63FF', 'income'),
        ('🎯', 'Freelance', '#FF8C42', 'income'),
    ]
    for emoji, name, color, ctype in defaults:
        Category.objects.get_or_create(user=user, name=name, defaults={'emoji': emoji, 'color': color, 'type': ctype})


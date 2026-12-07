from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tracker.models import Category
from tracker.forms import CategoryForm


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    expense_cats = categories.filter(type__in=['expense', 'both'])
    income_cats = categories.filter(type__in=['income', 'both'])
    return render(request, 'tracker/categories/list.html', {
        'expense_cats': expense_cats,
        'income_cats': income_cats,
    })


@login_required
def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            try:
                cat.save()
                messages.success(request, f'Category "{cat.name}" created! ✅')
                return redirect('category_list')
            except Exception:
                messages.error(request, 'A category with this name already exists.')
    else:
        form = CategoryForm()
    return render(request, 'tracker/categories/form.html', {'form': form, 'action': 'Add'})


@login_required
def category_edit(request, pk):
    cat = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{cat.name}" updated! ✅')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=cat)
    return render(request, 'tracker/categories/form.html', {'form': form, 'action': 'Edit', 'category': cat})


@login_required
def category_delete(request, pk):
    cat = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, f'Category "{cat.name}" deleted.')
        return redirect('category_list')
    return render(request, 'tracker/transactions/confirm_delete.html', {'object': cat, 'type': 'category'})


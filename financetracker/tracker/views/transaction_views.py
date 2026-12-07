from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils import timezone
from tracker.models import Transaction, RecurringTransaction, Category
from tracker.forms import TransactionForm, RecurringTransactionForm


@login_required
def transaction_list(request):
    txns = Transaction.objects.filter(user=request.user).select_related('category')

    # Filtering
    txn_type = request.GET.get('type', '')
    category_id = request.GET.get('category', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    search = request.GET.get('search', '')

    if txn_type in ('expense', 'income'):
        txns = txns.filter(type=txn_type)
    if category_id:
        txns = txns.filter(category_id=category_id)
    if date_from:
        txns = txns.filter(date__gte=date_from)
    if date_to:
        txns = txns.filter(date__lte=date_to)
    if search:
        txns = txns.filter(Q(note__icontains=search) | Q(category__name__icontains=search))

    paginator = Paginator(txns, 20)
    page = request.GET.get('page')
    transactions = paginator.get_page(page)

    categories = Category.objects.filter(user=request.user)
    context = {
        'transactions': transactions,
        'categories': categories,
        'filters': {'type': txn_type, 'category': category_id, 'date_from': date_from, 'date_to': date_to, 'search': search},
    }
    return render(request, 'tracker/transactions/list.html', context)


@login_required
def transaction_add(request):
    today = timezone.now().date().isoformat()
    if request.method == 'POST':
        form = TransactionForm(request.user, request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.user = request.user
            txn.save()
            messages.success(request, f'Transaction of ${txn.amount} added! ✅')
            next_url = request.GET.get('next', '')
            return redirect(next_url if next_url else 'transaction_list')
    else:
        # Pre-fill type from query param
        initial = {'type': request.GET.get('type', 'expense'), 'date': today}
        form = TransactionForm(request.user, initial=initial)
    return render(request, 'tracker/transactions/form.html', {'form': form, 'action': 'Add', 'today': today})


@login_required
def transaction_edit(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    today = timezone.now().date().isoformat()
    if request.method == 'POST':
        form = TransactionForm(request.user, request.POST, instance=txn)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated! ✅')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user, instance=txn)
    return render(request, 'tracker/transactions/form.html', {'form': form, 'action': 'Edit', 'transaction': txn, 'today': today})


@login_required
def transaction_delete(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        txn.delete()
        messages.success(request, 'Transaction deleted.')
        return redirect('transaction_list')
    return render(request, 'tracker/transactions/confirm_delete.html', {'object': txn, 'type': 'transaction'})


@login_required
def recurring_list(request):
    recurring = RecurringTransaction.objects.filter(user=request.user).select_related('category')
    return render(request, 'tracker/transactions/recurring_list.html', {'recurring': recurring})


@login_required
def recurring_add(request):
    if request.method == 'POST':
        form = RecurringTransactionForm(request.user, request.POST)
        if form.is_valid():
            rec = form.save(commit=False)
            rec.user = request.user
            rec.next_date = rec.start_date
            rec.save()
            messages.success(request, 'Recurring transaction set up! 🔄')
            return redirect('recurring_list')
    else:
        form = RecurringTransactionForm(request.user)
    return render(request, 'tracker/transactions/recurring_form.html', {'form': form})


@login_required
def recurring_delete(request, pk):
    rec = get_object_or_404(RecurringTransaction, pk=pk, user=request.user)
    if request.method == 'POST':
        rec.delete()
        messages.success(request, 'Recurring transaction removed.')
        return redirect('recurring_list')
    return render(request, 'tracker/transactions/confirm_delete.html', {'object': rec, 'type': 'recurring transaction'})


from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum
from decimal import Decimal
from datetime import timedelta
import json
from tracker.models import Transaction, PiggyBank, RecurringTransaction


@login_required
def dashboard(request):
    user = request.user
    today = timezone.now().date()
    month_start = today.replace(day=1)

    # Monthly totals
    monthly_txns = Transaction.objects.filter(user=user, date__gte=month_start)
    monthly_income  = monthly_txns.filter(type='income').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    monthly_expense = monthly_txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    monthly_balance = monthly_income - monthly_expense

    # All-time balance
    all_income  = Transaction.objects.filter(user=user, type='income').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    all_expense = Transaction.objects.filter(user=user, type='expense').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    total_balance = all_income - all_expense

    # Recent transactions
    recent_transactions = Transaction.objects.filter(user=user).select_related('category')[:8]

    # Piggy banks summary
    piggy_banks = PiggyBank.objects.filter(user=user, is_completed=False)[:4]

    # Category spending this month (top 5)
    category_spending = list(
        monthly_txns.filter(type='expense', category__isnull=False)
        .values('category__name', 'category__emoji', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')[:5]
    )

    # JSON for JS category bars
    cat_data_json = json.dumps([
        {
            'name':  c['category__name'],
            'emoji': c['category__emoji'],
            'color': c['category__color'],
            'total': float(c['total']),
        }
        for c in category_spending
    ])

    # Daily spending last 7 days
    daily_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        total = Transaction.objects.filter(user=user, date=day, type='expense').aggregate(total=Sum('amount'))['total'] or 0
        daily_data.append({'day': day.strftime('%a'), 'amount': float(total)})

    # Upcoming recurring
    upcoming_recurring = RecurringTransaction.objects.filter(
        user=user, is_active=True, next_date__lte=today
    ).select_related('category')[:3]

    context = {
        'monthly_income':     monthly_income,
        'monthly_expense':    monthly_expense,
        'monthly_balance':    monthly_balance,
        'total_balance':      total_balance,
        'recent_transactions': recent_transactions,
        'piggy_banks':        piggy_banks,
        'category_spending':  category_spending,
        'cat_data_json':      cat_data_json,
        'daily_data':         json.dumps(daily_data),
        'upcoming_recurring': upcoming_recurring,
        'today':              today,
    }
    return render(request, 'tracker/dashboard.html', context)

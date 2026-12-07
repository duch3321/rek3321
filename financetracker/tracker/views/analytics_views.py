from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.utils import timezone
from decimal import Decimal
import json
from datetime import date, timedelta
from tracker.models import Transaction


@login_required
def analytics(request):
    user = request.user
    today = timezone.now().date()

    period = request.GET.get('period', 'month')

    if period == 'week':
        start_date = today - timedelta(days=6)
    elif period == 'year':
        start_date = today.replace(month=1, day=1)
    elif period == 'all':
        start_date = None
    else:   # month (default)
        period = 'month'
        start_date = today.replace(day=1)

    txns = Transaction.objects.filter(user=user)
    if start_date:
        txns = txns.filter(date__gte=start_date)

    # Totals
    total_income  = txns.filter(type='income').aggregate(total=Sum('amount'))['total']  or Decimal('0')
    total_expense = txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    net = total_income - total_expense

    # Expense by category
    expense_by_cat = list(
        txns.filter(type='expense', category__isnull=False)
        .values('category__name', 'category__emoji', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    # Income by category
    income_by_cat = list(
        txns.filter(type='income', category__isnull=False)
        .values('category__name', 'category__emoji', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    # Time-series data for bar chart
    if period == 'year':
        # Monthly buckets Jan–current month
        time_series = []
        for m in range(1, today.month + 1):
            m_start = today.replace(month=m, day=1)
            # Last day of month
            if m == 12:
                m_end = today.replace(month=12, day=31)
            else:
                import calendar
                last_day = calendar.monthrange(today.year, m)[1]
                m_end = today.replace(month=m, day=last_day)
            m_txns = Transaction.objects.filter(user=user, date__range=(m_start, m_end))
            expense = float(m_txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0)
            income  = float(m_txns.filter(type='income').aggregate(total=Sum('amount'))['total']  or 0)
            time_series.append({'label': m_start.strftime('%b'), 'expense': expense, 'income': income})
    elif period == 'week':
        time_series = []
        for i in range(6, -1, -1):
            day    = today - timedelta(days=i)
            d_txns = Transaction.objects.filter(user=user, date=day)
            expense = float(d_txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0)
            income  = float(d_txns.filter(type='income').aggregate(total=Sum('amount'))['total']  or 0)
            time_series.append({'label': day.strftime('%a %d'), 'expense': expense, 'income': income})
    elif period == 'all':
        # Last 30 days
        time_series = []
        for i in range(29, -1, -1):
            day    = today - timedelta(days=i)
            d_txns = Transaction.objects.filter(user=user, date=day)
            expense = float(d_txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0)
            income  = float(d_txns.filter(type='income').aggregate(total=Sum('amount'))['total']  or 0)
            time_series.append({'label': day.strftime('%d %b'), 'expense': expense, 'income': income})
    else:
        # Month: daily buckets from month start to today
        time_series = []
        day = start_date
        while day <= today:
            d_txns = Transaction.objects.filter(user=user, date=day)
            expense = float(d_txns.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0)
            income  = float(d_txns.filter(type='income').aggregate(total=Sum('amount'))['total']  or 0)
            time_series.append({'label': day.strftime('%d'), 'expense': expense, 'income': income})
            day += timedelta(days=1)

    context = {
        'period':         period,
        'total_income':   total_income,
        'total_expense':  total_expense,
        'net':            net,
        'expense_by_cat': expense_by_cat,
        'income_by_cat':  income_by_cat,
        'total_income_f': float(total_income),
        'time_series_json': json.dumps(time_series),
        'expense_cat_json': json.dumps([
            {
                'name':  c['category__name'],
                'emoji': c['category__emoji'],
                'color': c['category__color'],
                'total': float(c['total']),
            }
            for c in expense_by_cat
        ]),
    }
    return render(request, 'tracker/analytics/analytics.html', context)

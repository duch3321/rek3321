from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class Category(models.Model):
    TYPE_CHOICES = [
        ('expense', 'Expense'),
        ('income', 'Income'),
        ('both', 'Both'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    emoji = models.CharField(max_length=10, default='📁')
    color = models.CharField(max_length=7, default='#6C63FF')  # hex color
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='expense')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ['name']
        unique_together = ['user', 'name']

    def __str__(self):
        return f"{self.emoji} {self.name}"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('expense', 'Expense'),
        ('income', 'Income'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    date = models.DateField(default=timezone.now)
    note = models.TextField(blank=True, default='')
    is_recurring = models.BooleanField(default=False)
    recurring_transaction = models.ForeignKey(
        'RecurringTransaction', on_delete=models.SET_NULL, null=True, blank=True, related_name='generated_transactions'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.type.title()} ${self.amount} on {self.date}"


class RecurringTransaction(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('biweekly', 'Bi-weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recurring_transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=Transaction.TYPE_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.TextField(blank=True, default='')
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='monthly')
    start_date = models.DateField(default=timezone.now)
    next_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Recurring {self.type} ${self.amount} ({self.frequency})"

    def advance_next_date(self):
        from datetime import timedelta
        import calendar
        d = self.next_date
        if self.frequency == 'daily':
            self.next_date = d + timedelta(days=1)
        elif self.frequency == 'weekly':
            self.next_date = d + timedelta(weeks=1)
        elif self.frequency == 'biweekly':
            self.next_date = d + timedelta(weeks=2)
        elif self.frequency == 'monthly':
            # Advance one month, clamping day to month end
            month = d.month % 12 + 1
            year = d.year + (d.month // 12)
            day = min(d.day, calendar.monthrange(year, month)[1])
            from datetime import date as _date
            self.next_date = _date(year, month, day)
        elif self.frequency == 'yearly':
            import calendar as cal
            year = d.year + 1
            day = min(d.day, cal.monthrange(year, d.month)[1])
            from datetime import date as _date
            self.next_date = _date(year, d.month, day)
        self.save()


class PiggyBank(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='piggy_banks')
    name = models.CharField(max_length=100)
    emoji = models.CharField(max_length=10, default='🐷')
    color = models.CharField(max_length=7, default='#FF6B9D')
    goal_amount = models.DecimalField(max_digits=12, decimal_places=2)
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    deadline = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True, default='')
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.emoji} {self.name}"

    @property
    def progress_percent(self):
        if self.goal_amount <= 0:
            return 0
        pct = (self.current_amount / self.goal_amount) * 100
        return min(int(pct), 100)

    @property
    def remaining_amount(self):
        return max(self.goal_amount - self.current_amount, Decimal('0.00'))

    @property
    def days_remaining(self):
        if not self.deadline:
            return None
        from django.utils import timezone
        return (self.deadline - timezone.now().date()).days

    @property
    def days_overdue(self):
        d = self.days_remaining
        if d is None or d >= 0:
            return 0
        return abs(d)


class PiggyBankContribution(models.Model):
    TYPE_CHOICES = [
        ('deposit', 'Deposit'),
        ('withdraw', 'Withdraw'),
    ]
    piggy_bank = models.ForeignKey(PiggyBank, on_delete=models.CASCADE, related_name='contributions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='deposit')
    note = models.CharField(max_length=255, blank=True, default='')
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.type.title()} ${self.amount} to {self.piggy_bank.name}"


class UserProfile(models.Model):
    CURRENCY_CHOICES = [
        ('USD', '$ USD'),
        ('EUR', '€ EUR'),
        ('GBP', '£ GBP'),
        ('KGS', '⊆ KGS'),
        ('RUB', '₽ RUB'),
        ('KZT', '₸ KZT'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    currency = models.CharField(max_length=5, choices=CURRENCY_CHOICES, default='USD')
    dark_mode = models.BooleanField(default=False)
    avatar_emoji = models.CharField(max_length=10, default='👤')

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def currency_symbol(self):
        symbols = {'USD': '$', 'EUR': '€', 'GBP': '£', 'KGS': '⊆', 'RUB': '₽', 'KZT': '₸'}
        return symbols.get(self.currency, '$')

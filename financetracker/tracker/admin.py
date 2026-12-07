from django.contrib import admin
from .models import Category, Transaction, RecurringTransaction, PiggyBank, PiggyBankContribution, UserProfile

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['emoji', 'name', 'type', 'user']
    list_filter = ['type', 'user']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['date', 'type', 'amount', 'category', 'user', 'note']
    list_filter = ['type', 'date', 'user']
    date_hierarchy = 'date'

@admin.register(RecurringTransaction)
class RecurringTransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'amount', 'frequency', 'next_date', 'is_active']

@admin.register(PiggyBank)
class PiggyBankAdmin(admin.ModelAdmin):
    list_display = ['emoji', 'name', 'goal_amount', 'current_amount', 'user', 'is_completed']

@admin.register(PiggyBankContribution)
class PiggyBankContributionAdmin(admin.ModelAdmin):
    list_display = ['piggy_bank', 'type', 'amount', 'date']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'currency', 'dark_mode']

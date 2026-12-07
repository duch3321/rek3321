"""
Management command to process recurring transactions.
Run via: python manage.py process_recurring
(Can be scheduled via cron: 0 6 * * * /path/to/python manage.py process_recurring)
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from tracker.models import RecurringTransaction, Transaction


class Command(BaseCommand):
    help = 'Process due recurring transactions and create actual transaction records.'

    def handle(self, *args, **options):
        today = timezone.now().date()
        due = RecurringTransaction.objects.filter(
            is_active=True,
            next_date__lte=today,
        )

        created = 0
        for rec in due:
            # Skip if end date passed
            if rec.end_date and today > rec.end_date:
                rec.is_active = False
                rec.save()
                continue

            Transaction.objects.create(
                user=rec.user,
                amount=rec.amount,
                type=rec.type,
                category=rec.category,
                date=rec.next_date,
                note=rec.note or f'Auto: {rec.frequency} {rec.type}',
                is_recurring=True,
                recurring_transaction=rec,
            )
            rec.advance_next_date()
            created += 1

        self.stdout.write(self.style.SUCCESS(f'Created {created} recurring transaction(s).'))


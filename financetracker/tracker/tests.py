from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from tracker.models import Category, PiggyBank, Transaction


class AppAndMobileAdaptiveTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='mobile_tester',
            email='tester@example.com',
            password='StrongPassword123!',
            first_name='Alex',
        )
        self.category = Category.objects.create(
            user=self.user,
            name='Groceries',
            emoji='🛒',
            color='#43C6AC',
            type='expense',
        )
        self.txn = Transaction.objects.create(
            user=self.user,
            amount=Decimal('25.50'),
            type='expense',
            category=self.category,
            note='Weekly groceries',
        )
        self.piggy = PiggyBank.objects.create(
            user=self.user,
            name='Vacation',
            goal_amount=Decimal('1000.00'),
            current_amount=Decimal('250.00'),
        )

    def test_healthz_returns_ok(self):
        response = self.client.get(reverse('healthz'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b'ok')

    def test_authenticated_pages_render_with_mobile_nav(self):
        self.client.force_login(self.user)
        urls = [
            reverse('dashboard'),
            reverse('transaction_list'),
            reverse('transaction_add'),
            reverse('analytics'),
            reverse('piggybank_list'),
            reverse('piggybank_detail', args=[self.piggy.pk]),
            reverse('category_list'),
            reverse('recurring_list'),
            reverse('settings'),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, msg=f'Failed for {url}')
            self.assertContains(response, 'viewport-fit=cover')
            self.assertContains(response, 'mobile-bottom-nav')

    def test_responsive_layout_classes_present(self):
        self.client.force_login(self.user)
        cat_resp = self.client.get(reverse('category_list'))
        self.assertContains(cat_resp, 'split-grid')

        pb_resp = self.client.get(reverse('piggybank_detail', args=[self.piggy.pk]))
        self.assertContains(pb_resp, 'split-grid')
        self.assertContains(pb_resp, 'piggy-detail-amount')

        analytics_resp = self.client.get(reverse('analytics'))
        self.assertContains(analytics_resp, 'analytics-doughnut-wrap')

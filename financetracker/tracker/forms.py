from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Category, Transaction, RecurringTransaction, PiggyBank, PiggyBankContribution, UserProfile


EMOJI_CHOICES_EXPENSE = [
    ('🍔', 'Food'), ('🛒', 'Groceries'), ('🚗', 'Transport'), ('🏠', 'Housing'),
    ('👕', 'Clothing'), ('💊', 'Health'), ('🎬', 'Entertainment'), ('📚', 'Education'),
    ('✈️', 'Travel'), ('💡', 'Utilities'), ('🐾', 'Pets'), ('🎮', 'Gaming'),
    ('💅', 'Beauty'), ('🏋️', 'Fitness'), ('🎁', 'Gifts'), ('📱', 'Tech'),
    ('🏦', 'Finance'), ('🍕', 'Restaurants'), ('☕', 'Coffee'), ('📁', 'Other'),
]
EMOJI_CHOICES_INCOME = [
    ('💼', 'Work'), ('💰', 'Salary'), ('📈', 'Investments'), ('🎯', 'Freelance'),
    ('🏆', 'Bonus'), ('🏠', 'Rent'), ('🎁', 'Gift'), ('💡', 'Other'),
]
PIGGY_EMOJI_CHOICES = [
    ('🐷', 'Piggy'), ('🏖️', 'Vacation'), ('🏠', 'Home'), ('🚗', 'Car'),
    ('💍', 'Ring'), ('🎓', 'Education'), ('💻', 'Tech'), ('✈️', 'Travel'),
    ('🏋️', 'Fitness'), ('🎮', 'Gaming'), ('📱', 'Phone'), ('🎁', 'Gift'),
    ('🌴', 'Holiday'), ('💰', 'Savings'), ('🌟', 'Dream'), ('❤️', 'Love'),
]
COLOR_CHOICES = [
    ('#6C63FF', 'Purple'), ('#FF6B9D', 'Pink'), ('#43C6AC', 'Teal'),
    ('#FF8C42', 'Orange'), ('#4ECDC4', 'Cyan'), ('#FF6B6B', 'Red'),
    ('#45B7D1', 'Blue'), ('#96CEB4', 'Green'), ('#FFEAA7', 'Yellow'),
    ('#DDA0DD', 'Plum'), ('#98D8C8', 'Mint'), ('#F7DC6F', 'Gold'),
]


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-input'})


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-input'})


class CategoryForm(forms.ModelForm):
    emoji = forms.ChoiceField(choices=EMOJI_CHOICES_EXPENSE + EMOJI_CHOICES_INCOME, widget=forms.Select(attrs={'class': 'form-select emoji-select'}))
    color = forms.ChoiceField(choices=COLOR_CHOICES, widget=forms.Select(attrs={'class': 'form-select color-select'}))

    class Meta:
        model = Category
        fields = ['name', 'emoji', 'color', 'type']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Category name'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
        }


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['amount', 'type', 'category', 'date', 'note']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0.01', 'placeholder': '0.00'}),
            'type': forms.Select(attrs={'class': 'form-select', 'id': 'id_type'}),
            'category': forms.Select(attrs={'class': 'form-select', 'id': 'id_category'}),
            'date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'note': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Add a note (optional)'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(user=user)
        self.fields['category'].empty_label = 'No category'


class RecurringTransactionForm(forms.ModelForm):
    class Meta:
        model = RecurringTransaction
        fields = ['amount', 'type', 'category', 'note', 'frequency', 'start_date', 'end_date']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0.01'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'note': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'frequency': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(user=user)
        self.fields['category'].empty_label = 'No category'


class PiggyBankForm(forms.ModelForm):
    emoji = forms.ChoiceField(choices=PIGGY_EMOJI_CHOICES, widget=forms.Select(attrs={'class': 'form-select emoji-select'}))
    color = forms.ChoiceField(choices=COLOR_CHOICES, widget=forms.Select(attrs={'class': 'form-select color-select'}))

    class Meta:
        model = PiggyBank
        fields = ['name', 'emoji', 'color', 'goal_amount', 'deadline', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Vacation Fund'}),
            'goal_amount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0.01', 'placeholder': '0.00'}),
            'deadline': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'What are you saving for?'}),
        }


class PiggyBankContributionForm(forms.ModelForm):
    class Meta:
        model = PiggyBankContribution
        fields = ['amount', 'type', 'note', 'date']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01', 'min': '0.01', 'placeholder': '0.00'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'note': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Optional note'}),
            'date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['currency', 'dark_mode', 'avatar_emoji']
        widgets = {
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'dark_mode': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
            'avatar_emoji': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '👤'}),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
        }


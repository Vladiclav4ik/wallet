from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import *
from .choices import *


class UserRegistration(UserCreationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    password2 = forms.CharField(label='Подтвердите пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')


class UserAuthorization(forms.ModelForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))

    class Meta:
        model = User
        fields = ('username', 'password')


class GoalForm(forms.ModelForm):

    title = forms.CharField(label='Название')
    description = forms.CharField(label='Описание', widget=forms.Textarea(attrs={'rows': 3, 'cols': 40}))
    result = forms.DecimalField(label='Цель', min_value=0)

    class Meta:
        model = Goal
        fields = ('title', 'description', 'result')


class EventForm(forms.ModelForm):
    title = forms.CharField(label='Название')
    description = forms.CharField(label='Описание', widget=forms.Textarea(attrs={'rows': 3, 'cols': 40}),
                                  required=False)
    earn = forms.DecimalField(label='Доход', min_value=0, required=False)
    spend = forms.DecimalField(label='Трата', min_value=0, required=False)
    start_time = forms.DateTimeField(label='Дата', widget=forms.DateTimeInput(attrs={'type': 'datetime-local'},
                                                                              format='%Y-%m-%dT%H:%M'))

    class Meta:
        model = Event
        fields = ('title', 'description', 'earn', 'spend', 'start_time')


# class ChangeBudgetForm(forms.ModelForm):
#     description = forms.CharField(label='Описание', widget=forms.Textarea(attrs={'rows': 3, 'cols': 40}))
#     operation = forms.DecimalField(label='Сумма', min_value=0)


class SpendingForm(forms.ModelForm):
    subcategory = forms.ChoiceField(label='Категория')
    description = forms.CharField(label='Описание', widget=forms.Textarea(attrs={'rows': 3, 'cols': 40}))
    operation = forms.DecimalField(label='Сумма', min_value=0)
    priority = forms.ChoiceField(label='Трата', choices=SPENDING_PRIORITY_CHOICES)

    def __init__(self, goals_choices, *args, **kwargs):
        super(SpendingForm, self).__init__(*args, **kwargs)
        self.fields['subcategory'].choices = goals_choices

    class Meta:
        model = Spending
        fields = ('subcategory', 'description', 'operation', 'priority')


class EarningForm(forms.ModelForm):
    category = forms.ChoiceField(label='Категория', choices=EARNING_CHOICES)
    description = forms.CharField(label='Описание', widget=forms.Textarea(attrs={'rows': 3, 'cols': 40}))
    operation = forms.DecimalField(label='Сумма', min_value=0)
    necessity = forms.ChoiceField(label='Доход', choices=EARNING_NECESSITY_CHOICES)

    class Meta:
        model = Earning
        fields = ('category', 'description', 'operation', 'necessity')
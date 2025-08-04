from django.shortcuts import render, redirect
from .forms import *
from django.contrib.auth import authenticate, login, logout
from datetime import datetime, date, timedelta
from django.views import generic
from django.utils.safestring import mark_safe
from .models import *
from .utils import Calendar
from django.core import serializers
import calendar, json, locale
from .choices import *
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

locale.setlocale(
    category=locale.LC_ALL,
    locale="Russian"
)

months = ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']

def account(request):
    global profile_pk
    if request.user.is_authenticated:
        return redirect('/home')
    if request.method == 'POST':
        if 'password2' in request.POST:
            user_form_1 = UserRegistration(request.POST)
            if user_form_1.is_valid():
                user = user_form_1.save()
                prof = Profile()
                prof.user = user
                Profile.objects.create(user=prof.user, money=0)
                user = authenticate(request, username=request.POST['username'], password=request.POST['password1'])
                login(request, user)
                return redirect('/home')
        else:
            user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
            if user is not None:
                profile_pk = user.pk
                prof = Profile.objects.get(user=profile_pk)
                login(request, user)
                return redirect('/home')
    user_form_1 = UserRegistration()
    user_form_2 = UserAuthorization()
    return render(request, 'wallet/profile.html', {'user_form_1': user_form_1, 'user_form_2': user_form_2})


def signout(request):
    logout(request)
    return redirect('/')


def about(request):
    profile = Profile.objects.get(user=request.user.pk)
    today = date.today()
    context = {}
    context['profile_name'] = request.user.username
    month_last_day = calendar.monthrange(today.year, today.month)[1]
    if today.day == month_last_day:
        if today.month == 12:
            end_day = f'{today.year+1}-{1}-{1}'
        else:
            end_day = f'{today.year}-{today.month + 1}-{1}'
    else:
        end_day = f'{today.year}-{today.month}-{today.day + 1}'
    if today.month == 12:
        start_day = f'{today.year}-1-1'
    else:
        start_day = f'{today.year - 1}-{today.month + 1}-1'
    earnings = Earning.objects.filter(profile=profile, start_time__range=(start_day, end_day))
    spendings = Spending.objects.filter(profile=profile, start_time__range=(start_day, end_day))
    amount_earnings_12month = amounts_by_months(earnings, today)
    amount_spendings_12month = amounts_by_months(spendings, today)
    context['total_earning'] = total_amount(amount_earnings_12month)
    context['total_spending'] = total_amount(amount_spendings_12month)
    context['amount_earning_month'] = amount_by_month(earnings.filter(start_time__month = today.month))
    context['amount_spending_month'] = amount_by_month(spendings.filter(start_time__month = today.month))
    context['average_earning'] = monthly_average(context['total_earning'], context['amount_earning_month'], today,
                                                 profile)
    context['average_spending'] = monthly_average(context['total_spending'], context['amount_spending_month'], today,
                                                  profile)
    context['obligatory_amount'], context['desirable_amount'] = spendings_statistics(spendings)
    context['amount_earnings_12month'] = json.dumps(amount_earnings_12month, default=str)
    context['amount_spendings_12month'] = json.dumps(amount_spendings_12month, default=str)
    context['ratio_spend_earn'], context['earning_month'] = ratio_spend_earn(today, earnings, spendings)
    if today.month == 1:
        month = 12
    else:
        month = today.month-1
    desirable_spendings_month = spendings.filter(start_time__month=month, priority='Желательная')
    desirable_spendings_month = spendings_by_subcategories(desirable_spendings_month)
    context['desirable_spendings_month'] = dict(sorted(desirable_spendings_month.items(), key=lambda item: item[1],
                                                       reverse=True))
    income_categories = amounts_by_categories(earnings)
    cost_categories = amounts_by_categories(spendings)
    context['income_categories'] = dict(sorted(income_categories.items(), key=lambda item: item[1], reverse=True))
    context['cost_categories'] = dict(sorted(cost_categories.items(), key=lambda item: item[1], reverse=True))
    return render(request, 'wallet/about.html', context=context)


def calendar_view(request):
    profile = Profile.objects.get(user=request.user.pk)
    if request.method == 'POST':
        event_form = EventForm(request.POST)
        if event_form.is_valid():
            Event.objects.create(profile=profile, **event_form.cleaned_data)
    d = get_date(request.GET.get('month', None))
    cal = Calendar(d.year, d.month)
    html_cal = cal.formatmonth(profile=profile, withyear=True)
    context = {}
    context['calendar'] = mark_safe(html_cal)
    context['prev_month'] = prev_month(d)
    context['next_month'] = next_month(d)
    context['event_form'] = EventForm()
    context['diff'] = Event.objects.filter(profile=profile, start_time__month=d.month, start_time__year=d.year)
    return render(request, 'wallet/calendar.html', context=context)


def prev_month(d):
    first = d.replace(day=1)
    prev_month = first - timedelta(days=1)
    month = 'month=' + str(prev_month.year) + '-' + str(prev_month.month)
    return month


def next_month(d):
    days_in_month = calendar.monthrange(d.year, d.month)[1]
    last = d.replace(day=days_in_month)
    next_month = last + timedelta(days=1)
    month = 'month=' + str(next_month.year) + '-' + str(next_month.month)
    return month


def get_date(req_day):
    if req_day:
        year, month = (int(x) for x in req_day.split('-'))
        return date(year, month, day=1)
    return datetime.today()


@csrf_exempt
def delete_item(request, id):
    if request.method == 'POST':
        item = Goal.objects.get(id=id)
        item.delete()
        return JsonResponse({'success': True})
    else:
        return JsonResponse({'success': False})

def goals(request):
    profile = Profile.objects.get(user=request.user.pk)
    if request.method == 'POST':


        goal_form = GoalForm(request.POST)
        if goal_form.is_valid():
            Goal.objects.create(profile=profile, **goal_form.cleaned_data)
    context = {}
    context['goal_form'] = GoalForm()
    context['goals'] = Goal.objects.filter(profile=profile)
    return render(request, 'wallet/goals.html', context=context)


def main(request):
    profile = Profile.objects.get(user=request.user.pk)
    today = date.today()
    all_spending_choices = merge_spending_choices(profile)
    if request.method == 'POST':
        if profile.profile_activation is None:
            profile.profile_activation = today.strftime('%Y-%m-%d')
        if 'necessity' in request.POST:
            earning_form = EarningForm(request.POST)
            if earning_form.is_valid():
                earning = Earning.objects.create(profile=profile, **earning_form.cleaned_data)
                profile.money += earning.operation
        else:
            spending_form = SpendingForm(all_spending_choices, request.POST)
            if spending_form.is_valid():
                category = category_definition(all_spending_choices, request.POST['subcategory'])
                spending = Spending.objects.create(profile=profile, category=category, **spending_form.cleaned_data)
                profile.money -= spending.operation
                if category == 'Цели':
                    goal = Goal.objects.get(title=request.POST['subcategory'])
                    goal.current_amount += spending.operation
                    if goal.current_amount >= goal.result:
                        goal.completeness = True
                    goal.save()
        profile.save()
    context = {}
    context['earnings_year'] = Earning.objects.filter(profile=profile, start_time__year=today.year)
    context['spendings_year'] = Spending.objects.filter(profile=profile, start_time__year=today.year)
    context['earnings_month'] = context['earnings_year'].filter(start_time__month=today.month)
    context['spendings_month'] = context['spendings_year'].filter(start_time__month=today.month)
    context['amount_earnings_month'] = json.dumps(amounts_by_categories(context['earnings_month']), default=str)
    context['amount_spendings_month'] = json.dumps(amounts_by_categories(context['spendings_month']), default=str)
    context['amount_earnings_year'] = json.dumps(amounts_by_categories(context['earnings_year']), default=str)
    context['amount_spendings_year'] = json.dumps(amounts_by_categories(context['spendings_year']), default=str)
    context['money'] = profile.money
    context['EarningForm'] = EarningForm()
    context['SpendingForm'] = SpendingForm(all_spending_choices)
    return render(request, 'wallet/index.html', context=context)


def category_definition(ALL_SPENDING_CHOICES, subcategory):
    for i in range(len(ALL_SPENDING_CHOICES)):
        for subcategories in ALL_SPENDING_CHOICES[i][1]:
            if subcategory in subcategories:
                return ALL_SPENDING_CHOICES[i][0]


def amounts_by_categories(operations):
    amount_operations = {}
    for operation in operations:
        if operation.category in amount_operations:
            amount_operations[operation.category] += operation.operation
        else:
            amount_operations[operation.category] = operation.operation
    return amount_operations


def spendings_by_subcategories(operations):
    amount_operations = {}
    for operation in operations:
        if f'{operation.category} ({operation.subcategory})' in amount_operations:
            amount_operations[f'{operation.category} ({operation.subcategory})'] += operation.operation
        else:
            amount_operations[f'{operation.category} ({operation.subcategory})'] = operation.operation
    return amount_operations


def amounts_by_months(operations, today):
    amount_operations = {}
    year = today.year
    month = 0
    if today.month != 12:
        year -= 1
        month = today.month
    for i in range(12):
        if month == 12:
            year += 1
            month = 0
        key = f'{months[month]} {year}'
        amount_operations[key] = 0
        month += 1
    for operation in operations:
        amount_operations[operation.get_month_year] += operation.operation
    return amount_operations


def amount_by_month(operations):
    sum = 0
    for operation in operations:
        sum += operation.operation
    return sum


def ratio_spend_earn(today, earnings, spendings):
    month = today.month-1
    year = today.year
    if today.month == 1:
        month = 12
        year -= 1
    earnings = earnings.filter(start_time__year = year, start_time__month = month)
    spendings = spendings.filter(start_time__year = year, start_time__month = month)
    amount_earnings = amount_spendings = 0
    for earning in earnings:
        amount_earnings += earning.operation
    for spending in spendings:
        amount_spendings += spending.operation
    if amount_spendings == 0:
        return None
    return amount_earnings/amount_spendings, amount_earnings/4


def total_amount(amount_operations):
    sum = 0
    for months in amount_operations:
        sum += amount_operations[months]
    return sum


def monthly_average(total_amount, monthly_amount, today, profile):
    if profile.profile_activation is None:
        return None
    count_months = today.month-profile.get_month+(today.year-profile.get_year)*12
    if count_months > 11:
        count_months = 11
    if count_months != 0:
        return monthly_amount/((total_amount-monthly_amount)/count_months)*100
    return None


def spendings_statistics(spendings):
    amount = desirable_amount = obligatory_amount = 0
    for spending in spendings:
        if spending.priority == 'Обязательная':
            obligatory_amount += spending.operation
        else:
            desirable_amount += spending.operation
        amount += spending.operation
    return obligatory_amount/amount*100, desirable_amount/amount*100


def merge_spending_choices(profile):
    goals_list = Goal.objects.filter(profile=profile, completeness=False)
    mas = []
    for a in goals_list:
        mas.append([a.title, a.title])
    mas = tuple((goal[0], goal[0]) for goal in mas)
    tt = ('Цели',)
    t = tt + (mas,)
    return SPENDING_CHOICES + (t,)
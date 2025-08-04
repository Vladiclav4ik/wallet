from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    money = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    profile_activation = models.DateField(null=True)

    @property
    def get_month(self):
        return int(self.profile_activation.strftime('%m'))

    @property
    def get_year(self):
        return int(self.profile_activation.strftime('%Y'))


class Plan(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(null=True)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True)

    class Meta:
        abstract = True


class Goal(Plan):
    completeness = models.BooleanField(default=False)
    current_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    result = models.DecimalField(max_digits=10, decimal_places=2, default=0)


class Event(Plan):
    earn = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    spend = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    start_time = models.DateTimeField(null=True)

    @property
    def get_day(self):
        return self.start_time.strftime('%d')


class ChangeBudget(models.Model):
    category = models.CharField(max_length=16)
    description = models.TextField(null=True)
    start_time = models.DateTimeField(auto_now_add=True)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True)
    operation = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def get_month_year(self):
        return self.start_time.strftime('%b %Y')

    class Meta:
        abstract = True


class Earning(ChangeBudget):
    necessity = models.CharField(max_length=14, null=True)


class Spending(ChangeBudget):
    subcategory = models.CharField(max_length=22, null=True)
    priority = models.CharField(max_length=12, null=True)
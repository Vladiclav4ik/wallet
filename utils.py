# from datetime import datetime, timedelta
from calendar import LocaleHTMLCalendar
from .models import Event, Profile


class Calendar(LocaleHTMLCalendar):

    def __init__(self, year=None, month=None):
        self.year = year
        self.month = month
        self.locale = 'ru_RU.UTF-8'
        super(Calendar, self).__init__()

    def formatday(self, day, events):
        events_per_day = events.filter(start_time__day=day)
        d = ''
        max_events = 2
        for event in events_per_day:
            if max_events == 0:
                d += '<li> * </li>'
                break
            d += f'<li> {event.title} </li>'
            max_events -= 1


        if day != 0:
            return f"<td><span class='date'>{day}</span><ul> {d} </ul></td>"
        return '<td></td>'

    def formatweek(self, theweek, events):
        week = ''
        for d, weekday in theweek:
            week += self.formatday(d, events)
        return f'<tr> {week} </tr>'

    def formatmonth(self, profile, withyear=True):
        events = Event.objects.filter(profile=profile, start_time__month=self.month, start_time__year=self.year)
        cal = f'<table border="0"  cellpadding="0" cellspacing="0" class="calendar">\n'
        cal += f'{self.formatmonthname(self.year, self.month, withyear=withyear)}\n'
        cal += f'{self.formatweekheader()}\n'
        for week in self.monthdays2calendar(self.year, self.month):
            cal += f'{self.formatweek(week, events)}\n'
        cal += '</table>'
        return cal
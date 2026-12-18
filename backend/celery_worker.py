
from celery import Celery, Task
from celery.schedules import crontab
from app import app

celery_app = Celery(
    'tasks',
    broker='redis://localhost:6379/1',
    backend='redis://localhost:6379/2',
    include=['tasks']
)

class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)

celery_app.Task = FlaskTask

celery_app.conf.timezone = 'Asia/Kolkata'

celery_app.conf.beat_schedule = {

    'monthly-user-report': {
        'task': 'tasks.monthly_user_report',
        'schedule': crontab(
            hour=0,
            minute=0,
            day_of_month='1'
        )
    },

    'daily-reminder': {
        'task': 'tasks.daily_reminder',
        'schedule': 20.0
    }
}

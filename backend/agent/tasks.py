from celery import shared_task

from . import runner


@shared_task(ignore_result=True)
def run_agent(run_id):
    runner.execute(run_id)


@shared_task(ignore_result=True)
def restart_stuck_runs():
    runner.restart_stuck()

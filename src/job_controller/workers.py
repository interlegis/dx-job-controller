import os
import django
from django.db import connections


def init_worker(settings_module: str):
    os.environ["DJANGO_SETTINGS_MODULE"] = settings_module
    django.setup()
    connections.close_all()


def run_schedule_worker(schedule_id: int):
    from django.utils import timezone
    from django.utils.translation import gettext as _
    from job_controller.models import JobSchedule

    message = ""
    try:
        schedule = JobSchedule.objects.select_related("job").get(
            pk=schedule_id, status=JobSchedule.STATUS_SCHEDULED
        )
        print(
            _("Starting {job_name} at {start}...").format(
                job_name=schedule.job.job_name, start=timezone.localtime()
            )
        )
        schedule.run_job()
        message = "success!"
    except JobSchedule.DoesNotExist:
        message = _("Schedule {id} is not ready to execute").format(
            id=schedule_id
        )
    except Exception as e:
        # Se houver uma exceção específica como DoesNotExecute, trate-a aqui
        # importando-a do módulo onde ela é definida.
        message = _("Job finished with error: {err_msg}").format(err_msg=str(e))
    finally:
        connections.close_all()

    return message

"""The flows' rules, one module per noun; what another domain uses is named here, and nothing else."""

from runtime.flows.service.runs import receive_mail
from runtime.flows.service.schedules import delete_schedules

__all__ = ["delete_schedules", "receive_mail"]

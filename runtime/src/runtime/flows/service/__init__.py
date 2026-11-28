"""The flows' rules, one module per noun; what another domain uses is named here, and nothing else."""

from runtime.flows.service.runs import receive_mail

__all__ = ["receive_mail"]

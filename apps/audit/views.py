from django.shortcuts import render
from apps.common.decorators import internal_required
from .models import AuditLog


@internal_required
def audit_log_list(request):
    logs = AuditLog.objects.select_related("user")[:500]
    return render(request, "adminhub/audit/list.html", {"logs": logs})

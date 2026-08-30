from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from apps.common.decorators import internal_required
from .models import NotificationTemplate, Notification


@internal_required
def template_list(request):
    templates = NotificationTemplate.objects.all()
    return render(request, "adminhub/notifications/templates.html", {"templates": templates})


@internal_required
def notification_log(request):
    notifications = Notification.objects.select_related("recipient")
    return render(request, "adminhub/notifications/log.html", {"notifications": notifications})

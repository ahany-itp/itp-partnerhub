from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import redirect, render


def delete_object(request, obj, success_url, object_name="record"):
    """Shared confirmation/POST delete helper for CRUD screens."""
    label = str(obj)
    if request.method == "POST":
        try:
            obj.delete()
        except ProtectedError:
            messages.error(request, f"{object_name} cannot be deleted because it is used by other records.")
            return redirect(success_url)
        messages.success(request, f"{object_name} deleted successfully.")
        return redirect(success_url)
    return render(
        request,
        "includes/confirm_delete.html",
        {
            "title": f"Delete {object_name}",
            "object_label": label,
            "cancel_url": success_url,
        },
    )

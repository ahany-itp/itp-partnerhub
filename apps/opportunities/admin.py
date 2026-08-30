from django.contrib import admin
from .models import Opportunity, OpportunityActivity, OpportunityDocument

@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ("opportunity_id", "partner", "customer", "stage", "estimated_value", "probability", "expected_close_date")
    list_filter = ("stage", "solution_family", "partner")
    search_fields = ("opportunity_id", "customer__name", "partner__name")

admin.site.register(OpportunityActivity)
admin.site.register(OpportunityDocument)

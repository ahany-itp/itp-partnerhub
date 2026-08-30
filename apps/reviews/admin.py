from django.contrib import admin
from .models import MonthlyReview, ReviewActionItem

class ReviewActionItemInline(admin.TabularInline):
    model = ReviewActionItem
    extra = 0

@admin.register(MonthlyReview)
class MonthlyReviewAdmin(admin.ModelAdmin):
    list_display = ("partner", "review_month", "scheduled_at", "status", "forecast_value")
    list_filter = ("status", "review_month")
    inlines = [ReviewActionItemInline]

admin.site.register(ReviewActionItem)

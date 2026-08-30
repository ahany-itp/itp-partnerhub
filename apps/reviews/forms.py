from django import forms
from .models import MonthlyReview, ReviewActionItem


class MonthlyReviewForm(forms.ModelForm):
    class Meta:
        model = MonthlyReview
        exclude = ["created_by", "updated_by"]
        widgets = {
            "review_month": forms.DateInput(attrs={"type": "date"}),
            "scheduled_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "pipeline_summary": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class ReviewActionItemForm(forms.ModelForm):
    class Meta:
        model = ReviewActionItem
        exclude = ["created_by", "updated_by"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}

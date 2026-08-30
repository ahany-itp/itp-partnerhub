from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import MonthlyReviewForm, ReviewActionItemForm
from .models import MonthlyReview, ReviewActionItem


@partner_required
def partner_reviews(request):
    reviews = MonthlyReview.objects.filter(partner=request.user.partner)
    return render(request, "partner/reviews/list.html", {"reviews": reviews})


@internal_required
def admin_reviews_dashboard(request):
    reviews = MonthlyReview.objects.select_related("partner")
    return render(request, "adminhub/reviews/dashboard.html", {"reviews": reviews})


@internal_required
def monthly_review_create(request):
    if request.method == "POST":
        form = MonthlyReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.created_by = request.user
            review.updated_by = request.user
            review.save()
            messages.success(request, "Monthly review scheduled.")
            return redirect("reviews:admin_reviews_dashboard")
    else:
        form = MonthlyReviewForm()
    return render(request, "adminhub/reviews/form.html", {"form": form, "title": "Create Monthly Review"})


@internal_required
def monthly_review_detail(request, pk):
    review = get_object_or_404(MonthlyReview.objects.select_related("partner"), pk=pk)
    action_form = ReviewActionItemForm(initial={"review": review})
    return render(request, "adminhub/reviews/detail.html", {"review": review, "action_form": action_form})


@internal_required
def action_item_create(request, pk):
    review = get_object_or_404(MonthlyReview, pk=pk)
    if request.method == "POST":
        form = ReviewActionItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.review = review
            item.created_by = request.user
            item.updated_by = request.user
            item.save()
            messages.success(request, "Action item added.")
    return redirect("reviews:monthly_review_detail", pk=review.pk)


@internal_required
def action_items(request):
    items = ReviewActionItem.objects.select_related("review", "review__partner", "owner")
    return render(request, "adminhub/reviews/action_items.html", {"items": items})


@internal_required
def monthly_review_edit(request, pk):
    review = get_object_or_404(MonthlyReview, pk=pk)
    if request.method == "POST":
        form = MonthlyReviewForm(request.POST, instance=review)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Monthly review updated.")
            return redirect("reviews:monthly_review_detail", pk=obj.pk)
    else:
        form = MonthlyReviewForm(instance=review)
    return render(request, "adminhub/reviews/form.html", {"form": form, "title": "Edit Monthly Review"})


@internal_required
def monthly_review_delete(request, pk):
    review = get_object_or_404(MonthlyReview, pk=pk)
    return delete_object(request, review, reverse("reviews:admin_reviews_dashboard"), "Monthly review")


@internal_required
def action_item_delete(request, pk):
    item = get_object_or_404(ReviewActionItem, pk=pk)
    return delete_object(request, item, reverse("reviews:action_items"), "Review action item")

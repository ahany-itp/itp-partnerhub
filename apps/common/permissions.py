"""Central role-based CRUD permissions for ITP PartnerHub.

The application uses two layers:
1. Django's native auth permissions: app.view_model, app.add_model,
   app.change_model, app.delete_model.
2. A role matrix that maps the business roles in accounts.UserRole to the CRUD
   operations each role may perform.

Server-side access is enforced by CrudPermissionMiddleware and by helper
functions that can also be used in views/templates.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from django.apps import apps
from django.contrib.auth.models import Group, Permission

from apps.accounts.models import UserRole

# Django native CRUD actions. These are the actual permission codenames:
#   add_model, view_model, change_model, delete_model
CRUD_ACTIONS = ("add", "view", "change", "delete")

# Business wording used in the UI.
CRUD_OPERATION_LABELS = {
    "add": "Create",
    "view": "Read",
    "change": "Update",
    "delete": "Delete",
}
CRUD_OPERATION_ALIASES = {
    "create": "add",
    "read": "view",
    "update": "change",
    "delete": "delete",
    "add": "add",
    "view": "view",
    "change": "change",
}
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


@dataclass(frozen=True)
class ModelCrud:
    model_label: str
    actions: frozenset[str]


def _crud(model_label: str, actions: Iterable[str]) -> ModelCrud:
    return ModelCrud(model_label=model_label, actions=frozenset(actions))


def _all(actions: Iterable[str] = CRUD_ACTIONS) -> frozenset[str]:
    return frozenset(actions)


# Canonical model labels used by the permission matrix.
ALL_MODEL_LABELS = [
    "accounts.User",
    "partners.PartnerTier",
    "partners.Partner",
    "partners.PartnerApplication",
    "partners.PartnerDocument",
    "partners.PartnerBusinessPlan",
    "catalog.ProductFamily",
    "catalog.ProductService",
    "catalog.SupportPackage",
    "leads.CustomerAccount",
    "leads.CustomerContact",
    "leads.Lead",
    "leads.LeadAttachment",
    "leads.LeadStatusHistory",
    "leads.LeadInformationRequest",
    "leads.DuplicateLeadMatch",
    "deal_protection.DealProtection",
    "deal_protection.ProtectionExtensionRequest",
    "opportunities.Opportunity",
    "opportunities.OpportunityActivity",
    "opportunities.OpportunityDocument",
    "pricing.PricingRequest",
    "pricing.PricingRequestLine",
    "pricing.PricingApproval",
    "pricing.PricingAttachment",
    "technical_requests.TechnicalRequest",
    "technical_requests.TechnicalRequestAttachment",
    "technical_requests.TechnicalRequestUpdate",
    "renewals.Renewal",
    "renewals.RenewalActivity",
    "resources.PartnerResource",
    "resources.ResourceDownload",
    "reviews.MonthlyReview",
    "reviews.ReviewActionItem",
    "notifications.Notification",
    "notifications.NotificationTemplate",
    "audit.AuditLog",
]

VIEW_ALL = [_crud(label, ["view"]) for label in ALL_MODEL_LABELS]
FULL_ALL = [_crud(label, CRUD_ACTIONS) for label in ALL_MODEL_LABELS]

ROLE_CRUD_MATRIX: dict[str, list[ModelCrud]] = {
    # Platform owner: unrestricted application-level CRUD.
    UserRole.SUPER_ADMIN: FULL_ALL,

    # Owns partner ecosystem operations and can manage partner-facing workflows.
    UserRole.CHANNEL_MANAGER: [
        _crud("accounts.User", ["view", "add", "change"]),
        _crud("partners.PartnerTier", ["view"]),
        _crud("partners.Partner", CRUD_ACTIONS),
        _crud("partners.PartnerApplication", CRUD_ACTIONS),
        _crud("partners.PartnerDocument", ["view", "change", "delete"]),
        _crud("partners.PartnerBusinessPlan", ["view", "change"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("catalog.SupportPackage", ["view"]),
        _crud("leads.CustomerAccount", CRUD_ACTIONS),
        _crud("leads.CustomerContact", CRUD_ACTIONS),
        _crud("leads.Lead", CRUD_ACTIONS),
        _crud("leads.LeadAttachment", ["view", "change", "delete"]),
        _crud("leads.LeadStatusHistory", ["view", "add"]),
        _crud("leads.LeadInformationRequest", ["view", "add", "change"]),
        _crud("leads.DuplicateLeadMatch", ["view", "add", "change"]),
        _crud("deal_protection.DealProtection", CRUD_ACTIONS),
        _crud("deal_protection.ProtectionExtensionRequest", ["view", "add", "change"]),
        _crud("opportunities.Opportunity", CRUD_ACTIONS),
        _crud("opportunities.OpportunityActivity", ["view", "add", "change"]),
        _crud("opportunities.OpportunityDocument", ["view", "add", "change", "delete"]),
        _crud("pricing.PricingRequest", ["view", "change"]),
        _crud("pricing.PricingRequestLine", ["view", "change"]),
        _crud("technical_requests.TechnicalRequest", ["view", "change"]),
        _crud("technical_requests.TechnicalRequestUpdate", ["view", "add", "change"]),
        _crud("renewals.Renewal", ["view", "add", "change"]),
        _crud("renewals.RenewalActivity", ["view", "add", "change"]),
        _crud("resources.PartnerResource", ["view", "add", "change", "delete"]),
        _crud("resources.ResourceDownload", ["view"]),
        _crud("reviews.MonthlyReview", ["view", "add", "change"]),
        _crud("reviews.ReviewActionItem", ["view", "add", "change"]),
        _crud("notifications.Notification", ["view", "add", "change"]),
        _crud("notifications.NotificationTemplate", ["view"]),
        _crud("audit.AuditLog", ["view"]),
    ],

    # Sales management: pipeline, leads, opportunities, customers and renewals.
    UserRole.SALES_MANAGER: [
        _crud("partners.Partner", ["view"]),
        _crud("partners.PartnerApplication", ["view", "change"]),
        _crud("partners.PartnerBusinessPlan", ["view", "change"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("catalog.SupportPackage", ["view"]),
        _crud("leads.CustomerAccount", ["view", "add", "change"]),
        _crud("leads.CustomerContact", ["view", "add", "change"]),
        _crud("leads.Lead", ["view", "add", "change"]),
        _crud("leads.LeadStatusHistory", ["view", "add"]),
        _crud("leads.LeadInformationRequest", ["view", "add", "change"]),
        _crud("leads.DuplicateLeadMatch", ["view", "add", "change"]),
        _crud("deal_protection.DealProtection", ["view", "add", "change"]),
        _crud("deal_protection.ProtectionExtensionRequest", ["view", "change"]),
        _crud("opportunities.Opportunity", ["view", "add", "change"]),
        _crud("opportunities.OpportunityActivity", ["view", "add", "change"]),
        _crud("pricing.PricingRequest", ["view"]),
        _crud("technical_requests.TechnicalRequest", ["view"]),
        _crud("renewals.Renewal", ["view", "add", "change"]),
        _crud("renewals.RenewalActivity", ["view", "add", "change"]),
        _crud("reviews.MonthlyReview", ["view", "add", "change"]),
        _crud("reviews.ReviewActionItem", ["view", "add", "change"]),
        _crud("resources.PartnerResource", ["view"]),
        _crud("audit.AuditLog", ["view"]),
    ],

    # Pre-sales: technical execution and technical updates only.
    UserRole.PRE_SALES_ENGINEER: [
        _crud("partners.Partner", ["view"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("leads.CustomerAccount", ["view"]),
        _crud("leads.CustomerContact", ["view"]),
        _crud("leads.Lead", ["view"]),
        _crud("deal_protection.DealProtection", ["view"]),
        _crud("opportunities.Opportunity", ["view"]),
        _crud("opportunities.OpportunityActivity", ["view", "add"]),
        _crud("technical_requests.TechnicalRequest", ["view", "change"]),
        _crud("technical_requests.TechnicalRequestUpdate", ["view", "add", "change"]),
        _crud("resources.PartnerResource", ["view"]),
    ],

    # Finance/commercial: pricing and commercial approval.
    UserRole.FINANCE_MANAGER: [
        _crud("partners.Partner", ["view"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("catalog.SupportPackage", ["view"]),
        _crud("leads.Lead", ["view"]),
        _crud("opportunities.Opportunity", ["view"]),
        _crud("pricing.PricingRequest", ["view", "add", "change"]),
        _crud("pricing.PricingRequestLine", ["view", "add", "change"]),
        _crud("pricing.PricingApproval", ["view", "add", "change"]),
        _crud("pricing.PricingAttachment", ["view", "add", "change"]),
        _crud("renewals.Renewal", ["view", "change"]),
        _crud("leads.Lead", ["view"]),
        _crud("audit.AuditLog", ["view"]),
    ],

    # Marketing: resources, website visibility and partner profile support.
    UserRole.MARKETING_MANAGER: [
        _crud("partners.Partner", ["view", "change"]),
        _crud("partners.PartnerDocument", ["view"]),
        _crud("partners.PartnerBusinessPlan", ["view"]),
        _crud("resources.PartnerResource", ["view", "add", "change", "delete"]),
        _crud("resources.ResourceDownload", ["view"]),
        _crud("notifications.NotificationTemplate", ["view", "add", "change"]),
        _crud("notifications.Notification", ["view", "add"]),
        _crud("leads.Lead", ["view"]),
        _crud("audit.AuditLog", ["view"]),
    ],

    # Executive: read-only visibility.
    UserRole.EXECUTIVE_VIEWER: VIEW_ALL,

    # Partner admin: can manage own partner-side workflows.
    UserRole.PARTNER_ADMIN: [
        _crud("partners.Partner", ["view", "change"]),
        _crud("partners.PartnerDocument", ["view", "add", "change", "delete"]),
        _crud("partners.PartnerBusinessPlan", ["view", "add", "change"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("catalog.SupportPackage", ["view"]),
        _crud("leads.CustomerAccount", ["view", "add", "change"]),
        _crud("leads.CustomerContact", ["view", "add", "change"]),
        _crud("leads.Lead", ["view", "add", "change"]),
        _crud("leads.LeadAttachment", ["view", "add", "change", "delete"]),
        _crud("leads.LeadInformationRequest", ["view", "change"]),
        _crud("deal_protection.DealProtection", ["view"]),
        _crud("deal_protection.ProtectionExtensionRequest", ["view", "add"]),
        _crud("opportunities.Opportunity", ["view", "change"]),
        _crud("opportunities.OpportunityActivity", ["view", "add", "change"]),
        _crud("opportunities.OpportunityDocument", ["view", "add", "change", "delete"]),
        _crud("pricing.PricingRequest", ["view", "add", "change"]),
        _crud("pricing.PricingRequestLine", ["view", "add", "change"]),
        _crud("pricing.PricingAttachment", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequest", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequestAttachment", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequestUpdate", ["view"]),
        _crud("renewals.Renewal", ["view", "change"]),
        _crud("renewals.RenewalActivity", ["view", "add", "change"]),
        _crud("resources.PartnerResource", ["view"]),
        _crud("resources.ResourceDownload", ["view", "add"]),
        _crud("reviews.MonthlyReview", ["view"]),
        _crud("reviews.ReviewActionItem", ["view", "change"]),
        _crud("notifications.Notification", ["view", "change"]),
    ],

    # Partner sales: commercial/user-submitted deal workflow.
    UserRole.PARTNER_SALES: [
        _crud("partners.Partner", ["view"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("catalog.SupportPackage", ["view"]),
        _crud("leads.CustomerAccount", ["view", "add", "change"]),
        _crud("leads.CustomerContact", ["view", "add", "change"]),
        _crud("leads.Lead", ["view", "add", "change"]),
        _crud("leads.LeadAttachment", ["view", "add", "change"]),
        _crud("deal_protection.DealProtection", ["view"]),
        _crud("deal_protection.ProtectionExtensionRequest", ["view", "add"]),
        _crud("opportunities.Opportunity", ["view", "change"]),
        _crud("opportunities.OpportunityActivity", ["view", "add"]),
        _crud("pricing.PricingRequest", ["view", "add", "change"]),
        _crud("pricing.PricingRequestLine", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequest", ["view", "add"]),
        _crud("renewals.Renewal", ["view"]),
        _crud("resources.PartnerResource", ["view"]),
        _crud("resources.ResourceDownload", ["view", "add"]),
        _crud("notifications.Notification", ["view", "change"]),
    ],

    # Partner pre-sales: technical side of partner workflow.
    UserRole.PARTNER_PRE_SALES: [
        _crud("partners.Partner", ["view"]),
        _crud("catalog.ProductFamily", ["view"]),
        _crud("catalog.ProductService", ["view"]),
        _crud("leads.Lead", ["view"]),
        _crud("deal_protection.DealProtection", ["view"]),
        _crud("opportunities.Opportunity", ["view"]),
        _crud("opportunities.OpportunityActivity", ["view", "add"]),
        _crud("technical_requests.TechnicalRequest", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequestAttachment", ["view", "add", "change"]),
        _crud("technical_requests.TechnicalRequestUpdate", ["view"]),
        _crud("resources.PartnerResource", ["view"]),
        _crud("resources.ResourceDownload", ["view", "add"]),
        _crud("notifications.Notification", ["view", "change"]),
    ],
}


# Route-level CRUD map. This is the central enforcement layer for the web UI.
# Values can be (model_label, action) or (model_label, {"GET": "view", "POST": "change"}).
CRUD_PERMISSION_ROUTES = {
    "accounts:my_profile": ("accounts.User", {"GET": "view", "POST": "change"}),
    "accounts:notification_preferences": ("notifications.Notification", {"GET": "view", "POST": "change"}),
    "accounts:notification_center": ("notifications.Notification", "view"),
    "accounts:internal_user_list": ("accounts.User", "view"),
    "accounts:internal_user_create": ("accounts.User", {"GET": "add", "POST": "add"}),
    "accounts:internal_user_edit": ("accounts.User", {"GET": "view", "POST": "change"}),
    "accounts:internal_user_delete": ("accounts.User", {"GET": "view", "POST": "delete"}),
    "accounts:permission_matrix": ("accounts.User", {"GET": "change", "POST": "change"}),

    "partners_admin:admin_dashboard": ("partners.Partner", "view"),
    "partners_admin:partner_application_queue": ("partners.PartnerApplication", "view"),
    "partners_admin:partner_application_detail": ("partners.PartnerApplication", "view"),
    "partners_admin:partner_application_decision": ("partners.PartnerApplication", {"GET": "view", "POST": "change"}),
    "partners_admin:partner_application_approve": ("partners.PartnerApplication", "change"),
    "partners_admin:partner_application_reject": ("partners.PartnerApplication", "change"),
    "partners_admin:partner_directory": ("partners.Partner", "view"),
    "partners_admin:partner_create": ("partners.Partner", {"GET": "add", "POST": "add"}),
    "partners_admin:partner_detail": ("partners.Partner", "view"),
    "partners_admin:partner_edit": ("partners.Partner", {"GET": "view", "POST": "change"}),
    "partners_admin:partner_suspend": ("partners.Partner", "delete"),
    "partners_admin:partner_delete": ("partners.Partner", {"GET": "view", "POST": "delete"}),
    "partners_admin:partner_document_review": ("partners.PartnerDocument", {"GET": "view", "POST": "change"}),
    "partners_admin:partner_business_plan_review": ("partners.PartnerBusinessPlan", {"GET": "view", "POST": "change"}),
    "partners_admin:tier_list": ("partners.PartnerTier", "view"),
    "partners_admin:tier_create": ("partners.PartnerTier", {"GET": "add", "POST": "add"}),
    "partners_admin:tier_edit": ("partners.PartnerTier", {"GET": "view", "POST": "change"}),
    "partners_admin:tier_delete": ("partners.PartnerTier", {"GET": "view", "POST": "delete"}),

    "partners:partner_dashboard": ("partners.Partner", "view"),
    "partners:partner_profile": ("partners.Partner", {"GET": "view", "POST": "change"}),
    "partners:partner_documents": ("partners.PartnerDocument", {"GET": "view", "POST": "add"}),
    "partners:public_profile": ("partners.Partner", "view"),
    "partners:business_plan": ("partners.PartnerBusinessPlan", "view"),
    "partners:business_plan_create": ("partners.PartnerBusinessPlan", {"GET": "add", "POST": "add"}),
    "partners:business_plan_detail": ("partners.PartnerBusinessPlan", "view"),
    "partners:business_plan_edit": ("partners.PartnerBusinessPlan", {"GET": "view", "POST": "change"}),
    "partners:business_plan_delete": ("partners.PartnerBusinessPlan", {"GET": "view", "POST": "delete"}),

    "catalog:dashboard": ("catalog.ProductService", "view"),
    "catalog:product_family_list": ("catalog.ProductFamily", "view"),
    "catalog:product_family_create": ("catalog.ProductFamily", {"GET": "add", "POST": "add"}),
    "catalog:product_family_edit": ("catalog.ProductFamily", {"GET": "view", "POST": "change"}),
    "catalog:product_family_delete": ("catalog.ProductFamily", {"GET": "view", "POST": "delete"}),
    "catalog:product_list": ("catalog.ProductService", "view"),
    "catalog:product_create": ("catalog.ProductService", {"GET": "add", "POST": "add"}),
    "catalog:product_edit": ("catalog.ProductService", {"GET": "view", "POST": "change"}),
    "catalog:product_delete": ("catalog.ProductService", {"GET": "view", "POST": "delete"}),
    "catalog:product_import": ("catalog.ProductService", {"GET": "add", "POST": "add"}),
    "catalog:support_package_list": ("catalog.SupportPackage", "view"),
    "catalog:support_package_create": ("catalog.SupportPackage", {"GET": "add", "POST": "add"}),
    "catalog:support_package_edit": ("catalog.SupportPackage", {"GET": "view", "POST": "change"}),
    "catalog:support_package_delete": ("catalog.SupportPackage", {"GET": "view", "POST": "delete"}),

    "leads:lead_list": ("leads.Lead", "view"),
    "leads:lead_create": ("leads.Lead", {"GET": "add", "POST": "add"}),
    "leads:lead_detail": ("leads.Lead", "view"),
    "leads:lead_edit": ("leads.Lead", {"GET": "view", "POST": "change"}),
    "leads:lead_delete": ("leads.Lead", {"GET": "view", "POST": "delete"}),
    "leads:lead_history": ("leads.LeadStatusHistory", "view"),
    "leads:lead_more_info_response": ("leads.LeadInformationRequest", {"GET": "view", "POST": "change"}),
    "leads:lead_review_queue": ("leads.Lead", "view"),
    "leads:lead_review_detail": ("leads.Lead", "view"),
    "leads:lead_review_decision": ("leads.Lead", {"GET": "view", "POST": "change"}),
    "leads:lead_admin_delete": ("leads.Lead", {"GET": "view", "POST": "delete"}),
    "leads:customer_list": ("leads.CustomerAccount", "view"),
    "leads:customer_create": ("leads.CustomerAccount", {"GET": "add", "POST": "add"}),
    "leads:customer_merge": ("leads.CustomerAccount", {"GET": "change", "POST": "change"}),
    "leads:customer_detail": ("leads.CustomerAccount", "view"),
    "leads:customer_edit": ("leads.CustomerAccount", {"GET": "view", "POST": "change"}),
    "leads:customer_delete": ("leads.CustomerAccount", {"GET": "view", "POST": "delete"}),
    "leads:customer_contact_create": ("leads.CustomerContact", {"GET": "add", "POST": "add"}),

    "deal_protection:protected_deal_list": ("deal_protection.DealProtection", "view"),
    "deal_protection:protected_deal_detail": ("deal_protection.DealProtection", "view"),
    "deal_protection:protected_deal_delete": ("deal_protection.DealProtection", {"GET": "view", "POST": "delete"}),
    "deal_protection:request_extension": ("deal_protection.ProtectionExtensionRequest", {"GET": "add", "POST": "add"}),
    "deal_protection:admin_protection_registry": ("deal_protection.DealProtection", "view"),
    "deal_protection:admin_protection_delete": ("deal_protection.DealProtection", {"GET": "view", "POST": "delete"}),
    "deal_protection:extension_requests": ("deal_protection.ProtectionExtensionRequest", "view"),
    "deal_protection:extension_decision": ("deal_protection.ProtectionExtensionRequest", {"GET": "view", "POST": "change"}),

    "opportunities:opportunity_list": ("opportunities.Opportunity", "view"),
    "opportunities:opportunity_detail": ("opportunities.Opportunity", "view"),
    "opportunities:opportunity_update": ("opportunities.Opportunity", {"GET": "view", "POST": "change"}),
    "opportunities:opportunity_delete": ("opportunities.Opportunity", {"GET": "view", "POST": "delete"}),
    "opportunities:opportunity_add_activity": ("opportunities.OpportunityActivity", {"GET": "add", "POST": "add"}),
    "opportunities:admin_pipeline": ("opportunities.Opportunity", "view"),
    "opportunities:admin_opportunity_detail": ("opportunities.Opportunity", "view"),
    "opportunities:admin_opportunity_update": ("opportunities.Opportunity", {"GET": "view", "POST": "change"}),
    "opportunities:admin_opportunity_delete": ("opportunities.Opportunity", {"GET": "view", "POST": "delete"}),

    "pricing:pricing_request_list": ("pricing.PricingRequest", "view"),
    "pricing:pricing_request_create": ("pricing.PricingRequest", {"GET": "add", "POST": "add"}),
    "pricing:pricing_request_detail": ("pricing.PricingRequest", "view"),
    "pricing:pricing_request_edit": ("pricing.PricingRequest", {"GET": "view", "POST": "change"}),
    "pricing:pricing_request_delete": ("pricing.PricingRequest", {"GET": "view", "POST": "delete"}),
    "pricing:pricing_approval_queue": ("pricing.PricingRequest", "view"),
    "pricing:pricing_approval_detail": ("pricing.PricingRequest", "view"),
    "pricing:pricing_decision": ("pricing.PricingRequest", {"GET": "view", "POST": "change"}),
    "pricing:pricing_admin_delete": ("pricing.PricingRequest", {"GET": "view", "POST": "delete"}),

    "technical_requests:technical_request_list": ("technical_requests.TechnicalRequest", "view"),
    "technical_requests:technical_request_create": ("technical_requests.TechnicalRequest", {"GET": "add", "POST": "add"}),
    "technical_requests:technical_request_detail": ("technical_requests.TechnicalRequest", "view"),
    "technical_requests:technical_request_edit": ("technical_requests.TechnicalRequest", {"GET": "view", "POST": "change"}),
    "technical_requests:technical_request_delete": ("technical_requests.TechnicalRequest", {"GET": "view", "POST": "delete"}),
    "technical_requests:technical_request_board": ("technical_requests.TechnicalRequest", "view"),
    "technical_requests:technical_request_admin_detail": ("technical_requests.TechnicalRequest", {"GET": "view", "POST": "change"}),
    "technical_requests:technical_request_admin_delete": ("technical_requests.TechnicalRequest", {"GET": "view", "POST": "delete"}),

    "renewals:renewal_list": ("renewals.Renewal", "view"),
    "renewals:renewal_detail": ("renewals.Renewal", "view"),
    "renewals:renewal_dashboard": ("renewals.Renewal", "view"),
    "renewals:renewal_create": ("renewals.Renewal", {"GET": "add", "POST": "add"}),
    "renewals:renewal_admin_detail": ("renewals.Renewal", {"GET": "view", "POST": "change"}),
    "renewals:renewal_delete": ("renewals.Renewal", {"GET": "view", "POST": "delete"}),

    "resources:resource_center": ("resources.PartnerResource", "view"),
    "resources:resource_detail": ("resources.PartnerResource", "view"),
    "resources:resource_download": ("resources.ResourceDownload", "add"),
    "resources:resource_manager": ("resources.PartnerResource", "view"),
    "resources:resource_upload": ("resources.PartnerResource", {"GET": "add", "POST": "add"}),
    "resources:resource_edit": ("resources.PartnerResource", {"GET": "view", "POST": "change"}),
    "resources:resource_delete": ("resources.PartnerResource", {"GET": "view", "POST": "delete"}),

    "reviews:partner_reviews": ("reviews.MonthlyReview", "view"),
    "reviews:admin_reviews_dashboard": ("reviews.MonthlyReview", "view"),
    "reviews:monthly_review_create": ("reviews.MonthlyReview", {"GET": "add", "POST": "add"}),
    "reviews:monthly_review_detail": ("reviews.MonthlyReview", "view"),
    "reviews:monthly_review_edit": ("reviews.MonthlyReview", {"GET": "view", "POST": "change"}),
    "reviews:monthly_review_delete": ("reviews.MonthlyReview", {"GET": "view", "POST": "delete"}),
    "reviews:action_item_create": ("reviews.ReviewActionItem", {"GET": "add", "POST": "add"}),
    "reviews:action_items": ("reviews.ReviewActionItem", "view"),
    "reviews:action_item_delete": ("reviews.ReviewActionItem", {"GET": "view", "POST": "delete"}),

    "notifications:template_list": ("notifications.NotificationTemplate", "view"),
    "notifications:notification_log": ("notifications.Notification", "view"),

    "reports:partner_reports": ("leads.Lead", "view"),
    "reports:partner_report_detail": ("leads.Lead", "view"),
    "reports:admin_reports": ("leads.Lead", "view"),
    "reports:admin_report_detail": ("leads.Lead", "view"),

    "audit:audit_log_list": ("audit.AuditLog", "view"),
}

PUBLIC_ROUTES = {
    "accounts:login",
    "accounts:logout",
    "accounts:password_reset",
    "accounts:password_reset_done",
    "accounts:password_reset_confirm",
    "accounts:password_reset_complete",
    "partners:partner_application_landing",
    "partners:partner_application_create",
    "partners:application_success",
}

SYSTEM_ROUTES = {
    "home",
    "accounts:dashboard_redirect",
    "accounts:accept_terms",
}


def split_model_label(model_label: str) -> tuple[str, str]:
    app_label, model_name = model_label.split(".", 1)
    return app_label, model_name


def permission_codename(model_label: str, action: str) -> str | None:
    if action not in CRUD_ACTIONS:
        return None
    app_label, model_name = split_model_label(model_label)
    try:
        model = apps.get_model(app_label, model_name)
    except LookupError:
        return None
    return f"{app_label}.{action}_{model._meta.model_name}"


def role_allows(user, model_label: str, action: str) -> bool:
    if not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    role = getattr(user, "role", None)
    if not role:
        return False
    for item in ROLE_CRUD_MATRIX.get(role, []):
        if item.model_label == model_label and action in item.actions:
            return True
    return False


def user_has_crud_permission(user, model_label: str, action: str) -> bool:
    """Return the effective CRUD permission for a user.

    Runtime enforcement is based on Django's editable Group/User permissions.
    ROLE_CRUD_MATRIX is used to seed default groups, while Super Admins can
    change those permissions from the Permission Matrix screen. This makes
    Create, Read, Update and Delete configurable instead of hard-coded.
    """
    if not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    normalized_action = normalize_crud_action(action)
    if not normalized_action:
        return False
    codename = permission_codename(model_label, normalized_action)
    if not codename:
        # Invalid model labels should never silently pass.
        return False
    return user.has_perm(codename)


def normalize_crud_action(action: str | None) -> str | None:
    if not action:
        return None
    return CRUD_OPERATION_ALIASES.get(str(action).lower())


def model_verbose_name(model_label: str) -> str:
    app_label, model_name = split_model_label(model_label)
    try:
        model = apps.get_model(app_label, model_name)
    except LookupError:
        return model_label
    return str(model._meta.verbose_name).title()


def get_permission_catalog() -> list[dict]:
    """Return every business model with Create/Read/Update/Delete options.

    This is used by the Permission Matrix UI and by tests to make sure every
    system module has explicit CRUD choices.
    """
    catalog = []
    for model_label in ALL_MODEL_LABELS:
        app_label, model_name = split_model_label(model_label)
        try:
            model = apps.get_model(app_label, model_name)
        except LookupError:
            continue
        operations = []
        for action in CRUD_ACTIONS:
            operations.append({
                "action": action,
                "business_name": CRUD_OPERATION_LABELS[action],
                "permission_codename": f"{action}_{model._meta.model_name}",
                "full_permission": f"{app_label}.{action}_{model._meta.model_name}",
            })
        catalog.append({
            "model_label": model_label,
            "app_label": app_label,
            "model_name": model_name,
            "verbose_name": str(model._meta.verbose_name).title(),
            "operations": operations,
        })
    return catalog

def route_required_permission(view_name: str | None, method: str = "GET") -> tuple[str, str] | None:
    if not view_name:
        return None
    rule = CRUD_PERMISSION_ROUTES.get(view_name)
    if not rule:
        return None
    model_label, action_rule = rule
    if isinstance(action_rule, dict):
        action = action_rule.get(method.upper())
        if not action:
            action = action_rule.get("WRITE") if method.upper() in WRITE_METHODS else action_rule.get("GET", "view")
    else:
        action = action_rule
    return model_label, normalize_crud_action(action) or "view"


def role_label(role_value: str) -> str:
    return dict(UserRole.choices).get(role_value, role_value)


def sync_role_permissions() -> None:
    """Create/update Django Groups and attach model permissions per role."""
    for role_value, label in UserRole.choices:
        group, _ = Group.objects.get_or_create(name=label)
        group.permissions.clear()
        wanted = []
        for item in ROLE_CRUD_MATRIX.get(role_value, []):
            app_label, model_name = split_model_label(item.model_label)
            try:
                model = apps.get_model(app_label, model_name)
            except LookupError:
                continue
            for action in item.actions:
                if action not in CRUD_ACTIONS:
                    continue
                try:
                    permission = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=f"{action}_{model._meta.model_name}",
                    )
                except Permission.DoesNotExist:
                    continue
                wanted.append(permission)
        group.permissions.add(*wanted)


def sync_user_role_group(user) -> None:
    """Attach a user to the Django Group that matches the role field."""
    role = getattr(user, "role", None)
    if not role or not getattr(user, "pk", None):
        return
    labels = {label for _, label in UserRole.choices}
    user.groups.remove(*list(user.groups.filter(name__in=labels)))
    group, _ = Group.objects.get_or_create(name=role_label(role))
    user.groups.add(group)

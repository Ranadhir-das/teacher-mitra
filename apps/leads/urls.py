from django.urls import path
from . import views

app_name = "leads"
urlpatterns = [
    path("", views.lead_list, name="list"),
    path("export/", views.lead_export, name="export"),
    path("import/", views.lead_import, name="import"),
    path("import/sample/", views.lead_import_sample, name="import-sample"),
    path("new/", views.lead_edit, name="create"),
    path("bulk/", views.bulk_action, name="bulk"),
    path("tags/", views.tag_manage, name="tags"),
    path("tags/<int:pk>/", views.tag_manage, name="tag-edit"),
    path("vaani-sync/", views.vaani_sync_monitor, name="vaani-sync"),
    path("<int:pk>/", views.lead_detail, name="detail"),
    path("<int:pk>/edit/", views.lead_edit, name="edit"),
    path("<int:pk>/vaani-sync/", views.lead_vaani_retry, name="vaani-retry"),
    path("<int:pk>/call-feedback/<int:feedback_id>/", views.call_feedback_update, name="call-feedback-update"),
    path("<int:pk>/<str:action>/", views.lead_action, name="action"),
]

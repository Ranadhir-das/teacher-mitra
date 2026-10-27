from django.urls import path
from . import views

app_name = "assessments"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.assessment_create, name="create"),
    path("<str:reference>/", views.assessment_detail, name="detail"),
    path("<str:reference>/print-sheet/", views.printable_sheet_download, name="print_sheet"),
    path("<str:reference>/upload-sheet/", views.sheet_upload, name="upload_sheet"),
    path("<str:reference>/review/", views.fingerprint_review, name="review"),
    path("<str:reference>/generate-report/", views.generate_report_view, name="generate_report"),
    path("<str:reference>/report/v<int:version>/", views.report_download, name="report_download"),
    path("crops/<int:crop_id>/view/", views.crop_image_view, name="crop_image"),
]

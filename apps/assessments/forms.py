from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from PIL import Image

from apps.assessments.models import Assessment, FingerprintSheet, FingerprintCrop


class AssessmentRegistrationForm(forms.ModelForm):
    record_consent = forms.BooleanField(
        required=False,
        label="I verify that student/guardian consent has been obtained and verified for biometric collection",
        help_text="Required before fingerprint collection can proceed.",
    )

    class Meta:
        model = Assessment
        fields = [
            "centre",
            "student_name",
            "date_of_birth",
            "gender",
            "student_photo",
            "guardian_name",
            "guardian_relationship",
            "guardian_phone",
            "guardian_email",
            "assessment_date",
            "counsellor_observations",
            "recommendations",
            "counsellor_notes",
            "parent_feedback",
            "follow_up_date",
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "assessment_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "follow_up_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "student_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Student full name"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "centre": forms.Select(attrs={"class": "form-select"}),
            "guardian_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Parent / Guardian name"}),
            "guardian_relationship": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Mother, Father"}),
            "guardian_phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "10-digit mobile number"}),
            "guardian_email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "guardian@example.com"}),
            "counsellor_observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "recommendations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "counsellor_notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "parent_feedback": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        centres_queryset = kwargs.pop("centres_queryset", None)
        super().__init__(*args, **kwargs)
        if centres_queryset is not None:
            self.fields["centre"].queryset = centres_queryset
        if self.instance and self.instance.consent_status == Assessment.ConsentStatus.GRANTED:
            self.fields["record_consent"].initial = True

    def clean(self):
        cleaned_data = super().clean()
        dob = cleaned_data.get("date_of_birth")
        if dob:
            today = timezone.localdate()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 0 or age > 100:
                self.add_error("date_of_birth", "Please enter a valid date of birth.")
            if age < 18 and not (cleaned_data.get("guardian_name") or "").strip():
                self.add_error("guardian_name", "Parent / Guardian name is mandatory for minors under 18 years.")
        return cleaned_data


class SheetUploadForm(forms.ModelForm):
    class Meta:
        model = FingerprintSheet
        fields = ["file", "source_type"]
        widgets = {
            "source_type": forms.Select(attrs={"class": "form-select"}),
            "file": forms.FileInput(attrs={"class": "form-control", "accept": "image/jpeg,image/png"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["source_type"].choices = [
            choice
            for choice in FingerprintSheet.SourceType.choices
            if choice[0] in ("PHOTO", "SCAN")
        ]

    def clean_file(self):
        upload = self.cleaned_data.get("file")
        if not upload:
            raise ValidationError("Please choose a file to upload.")

        # Max 12MB limit
        if upload.size > 12 * 1024 * 1024:
            raise ValidationError("File size exceeds 12 MB limit. Please compress or resize.")

        # Content validation
        upload.seek(0)
        try:
            with Image.open(upload) as img:
                if img.format not in ("JPEG", "PNG"):
                    raise ValidationError("Upload must be a valid JPEG or PNG image.")
                img.verify()
        except Exception as exc:
            raise ValidationError(f"Invalid or corrupted image file: {exc}")
        finally:
            upload.seek(0)

        return upload


class FingerprintReviewForm(forms.Form):
    """Allows staff reviewer to classify all 10 fingerprints in one clean form."""
    def __init__(self, *args, **kwargs):
        crops = kwargs.pop("crops", [])
        super().__init__(*args, **kwargs)
        for crop in crops:
            field_name = f"pattern_{crop.finger}"
            notes_name = f"notes_{crop.finger}"
            self.fields[field_name] = forms.ChoiceField(
                choices=FingerprintCrop.PatternClassification.choices,
                initial=crop.pattern,
                label=crop.get_finger_display(),
                widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
            )
            self.fields[notes_name] = forms.CharField(
                required=False,
                initial=crop.staff_notes,
                widget=forms.TextInput(attrs={"class": "form-control form-control-sm", "placeholder": "Notes (optional)"}),
            )

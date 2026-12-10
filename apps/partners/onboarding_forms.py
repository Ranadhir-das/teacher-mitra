from django import forms
from .models import Partner
from .onboarding import FIELDS, DOCUMENT_TYPES
from apps.documents.models import Document


class OnboardingForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = FIELDS
        labels = {
            "business_name": "Business / Organization Name",
            "contact_person": "Contact Person Full Name",
            "partner_type": "Partner Type",
            "tax_type": "Tax Registration Type",
            "tax_identifier": "PAN / GST Number",
            "tax_explanation": "Reason Tax ID Is Not Applicable",
            "pincode": "PIN / Postal Code",
        }
        widgets = {
            "business_name": forms.TextInput(attrs={"autocomplete": "organization", "placeholder": "e.g. Horizon Education Centre"}),
            "contact_person": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Full name of primary contact"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "partner@organization.com"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "+91 98XXXXXXXX"}),
            "alternate_phone": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "Optional secondary number"}),
            "address": forms.Textarea(attrs={"rows": 3, "autocomplete": "street-address", "placeholder": "Street, building, landmark"}),
            "city": forms.TextInput(attrs={"autocomplete": "address-level2", "placeholder": "City"}),
            "state": forms.TextInput(attrs={"autocomplete": "address-level1", "placeholder": "State"}),
            "pincode": forms.TextInput(attrs={"autocomplete": "postal-code", "inputmode": "numeric", "placeholder": "e.g. 700091"}),
            "tax_identifier": forms.TextInput(attrs={"placeholder": "e.g. ABCDE1234F or 22AAAAA0000A1Z5", "autocapitalize": "characters"}),
            "tax_explanation": forms.Textarea(attrs={"rows": 3, "placeholder": "Explain briefly why PAN/GST does not apply to your setup"}),
        }


class UploadForm(forms.Form):
    document_type = forms.ChoiceField(choices=[(code, label) for code, label in Document.Type.choices if code in DOCUMENT_TYPES])
    file = forms.FileField(help_text="PDF, PNG or JPEG; maximum 10 MB.")


class ReviewForm(forms.Form):
    decision = forms.ChoiceField(choices=[("approve", "Approve partner"), ("changes", "Request changes"), ("reject", "Reject application")])
    enable_fingerprint_assessment = forms.BooleanField(
        required=False,
        label="Enable Fingerprint Assessment access upon approval",
        help_text="Grants this partner access to the Fingerprint Assessment module and auto-provisions their isolated Assessment Centre.",
    )
    feedback = forms.CharField(
        required=False,
        max_length=5000,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Welcome note (optional for approval) or clear instructions (required for changes/rejection)..."}),
    )

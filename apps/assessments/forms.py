from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from PIL import Image

from apps.assessments.models import (
    Assessment,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentQuestionnaire,
    PersonalDevelopmentGoal,
)
from apps.assessments.services.questionnaire_scoring import (
    calculate_bird_archetype,
    calculate_learning_preferences,
    calculate_multiple_intelligences,
    generate_contextual_swot,
    match_career_exploration,
)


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
            "student_phone",
            "student_address",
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
            "date_of_birth": forms.DateInput(attrs={"type": "date", "class": "form-control", "autocomplete": "bday"}),
            "assessment_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "follow_up_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "student_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Student full name", "autocomplete": "name"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "centre": forms.Select(attrs={"class": "form-select"}),
            "student_phone": forms.TextInput(attrs={"type": "tel", "inputmode": "tel", "autocomplete": "tel", "class": "form-control", "placeholder": "Student mobile number (optional)"}),
            "student_address": forms.Textarea(attrs={"class": "form-control", "rows": 2, "autocomplete": "street-address", "placeholder": "City, District, State, PIN (shown on report profile)"}),
            "guardian_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Parent / Guardian name"}),
            "guardian_relationship": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Mother, Father"}),
            "guardian_phone": forms.TextInput(attrs={"type": "tel", "inputmode": "tel", "autocomplete": "tel", "class": "form-control", "placeholder": "10-digit mobile number"}),
            "guardian_email": forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email", "placeholder": "guardian@example.com"}),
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


class AssessmentProfileEditForm(forms.ModelForm):
    """Allows authorized staff to update student photo, phone, address, guardian & remarks."""
    class Meta:
        model = Assessment
        fields = [
            "student_name",
            "date_of_birth",
            "gender",
            "student_photo",
            "student_phone",
            "student_address",
            "guardian_name",
            "guardian_relationship",
            "guardian_phone",
            "guardian_email",
            "assessment_date",
            "counsellor_observations",
            "recommendations",
            "parent_feedback",
            "follow_up_date",
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date", "class": "form-control", "autocomplete": "bday"}),
            "assessment_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "follow_up_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "student_name": forms.TextInput(attrs={"class": "form-control", "autocomplete": "name"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "student_photo": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/jpeg,image/png"}),
            "student_phone": forms.TextInput(attrs={"type": "tel", "inputmode": "tel", "autocomplete": "tel", "class": "form-control", "placeholder": "Student mobile number"}),
            "student_address": forms.Textarea(attrs={"class": "form-control", "rows": 2, "autocomplete": "street-address", "placeholder": "City, District, State, PIN"}),
            "guardian_name": forms.TextInput(attrs={"class": "form-control"}),
            "guardian_relationship": forms.TextInput(attrs={"class": "form-control"}),
            "guardian_phone": forms.TextInput(attrs={"type": "tel", "inputmode": "tel", "autocomplete": "tel", "class": "form-control"}),
            "guardian_email": forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email"}),
            "counsellor_observations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "recommendations": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "parent_feedback": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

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
    """Allows staff reviewer to classify all 10 fingerprints and refine observations."""
    def __init__(self, *args, **kwargs):
        crops = kwargs.pop("crops", [])
        assessment = kwargs.pop("assessment", None)
        super().__init__(*args, **kwargs)
        for crop in crops:
            field_name = f"pattern_{crop.finger}"
            subtype_name = f"subtype_{crop.finger}"
            ridge_name = f"ridge_{crop.finger}"
            notes_name = f"notes_{crop.finger}"
            self.fields[field_name] = forms.ChoiceField(
                choices=FingerprintCrop.PatternClassification.choices,
                initial=crop.pattern,
                label=crop.get_finger_display(),
                widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
            )
            self.fields[subtype_name] = forms.CharField(
                required=False,
                max_length=16,
                initial=crop.pattern_subtype,
                widget=forms.TextInput(attrs={"class": "form-control form-control-sm", "placeholder": "Code e.g. W2, UL, RL, AS"}),
            )
            self.fields[ridge_name] = forms.IntegerField(
                required=False,
                min_value=0,
                max_value=45,
                initial=crop.ridge_count,
                widget=forms.NumberInput(attrs={"class": "form-control form-control-sm", "min": 0, "max": 45, "placeholder": "RC (0-45)"}),
            )
            self.fields[notes_name] = forms.CharField(
                required=False,
                initial=crop.staff_notes,
                widget=forms.TextInput(attrs={"class": "form-control form-control-sm", "placeholder": "Notes (optional)"}),
            )
        if assessment:
            self.fields["counsellor_observations"] = forms.CharField(
                required=False,
                initial=assessment.counsellor_observations,
                widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
                label="Student Intake Dialogue & Observations",
                help_text="Document qualitative discussion, stated interests, and study engagement.",
            )
            self.fields["recommendations"] = forms.CharField(
                required=False,
                initial=assessment.recommendations,
                widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
                label="Educational Recommendations & Next Steps",
                help_text="Practical study habits and guidance plan (not derived from fingerprints).",
            )


class AssessmentConsentForm(forms.Form):
    """
    Dedicated form for reviewing and recording biometric collection consent.
    Ensures explicit decision recording, identification of the consenting party,
    verification method tracking, and staff verification confirmation.
    """
    DECISION_CHOICES = [
        ("", "-- Select Consent Decision --"),
        (Assessment.ConsentStatus.GRANTED, "Grant Consent — Verified consent obtained from candidate / guardian"),
        (Assessment.ConsentStatus.REVOKED, "Decline / Revoke Consent — Consent withheld, declined, or withdrawn"),
    ]

    CONSENTING_PARTY_CHOICES = [
        ("GUARDIAN", "Parent / Legal Guardian"),
        ("STUDENT", "Candidate / Student (Self, 18+ only)"),
        ("REPRESENTATIVE", "Authorized Legal Representative"),
    ]

    CONSENT_METHOD_CHOICES = [
        ("WRITTEN_FORM", "Signed Physical Consent Form on File"),
        ("IN_PERSON", "In-Person Verification & Consent at Centre"),
        ("DIGITAL_VERIFIED", "Verified Electronic / Digital Consent"),
    ]

    decision = forms.ChoiceField(
        choices=DECISION_CHOICES,
        required=True,
        label="Consent Decision / Outcome",
        widget=forms.Select(attrs={"class": "form-select"}),
        help_text="Explicitly record the decision. Consent is never preselected.",
    )

    consenting_party = forms.ChoiceField(
        choices=CONSENTING_PARTY_CHOICES,
        required=True,
        label="Consenting Person",
        widget=forms.Select(attrs={"class": "form-select"}),
        help_text="Who provided or revoked the biometric consent.",
    )

    consenting_party_name = forms.CharField(
        max_length=180,
        required=False,
        label="Name of Consenting Person",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Full legal name"}),
        help_text="Full legal name of the parent, guardian, or student providing consent.",
    )

    consent_method = forms.ChoiceField(
        choices=CONSENT_METHOD_CHOICES,
        required=True,
        label="Verification / Collection Method",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    notes = forms.CharField(
        required=False,
        label="Verification Notes & Evidence Reference",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 3,
            "placeholder": "Document ID, signed form reference, or reason for decline/revocation...",
        }),
        help_text="Optional physical form reference, verification details, or notes.",
    )

    confirmation = forms.BooleanField(
        required=False,
        label="I certify that I have verified the identity of the consenting person, explained the voluntary nature and purpose of biometric collection, and accurately recorded their decision.",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def __init__(self, *args, **kwargs):
        self.assessment = kwargs.pop("assessment", None)
        super().__init__(*args, **kwargs)
        if self.assessment:
            is_minor = self.assessment.is_minor or (self.assessment.age is not None and self.assessment.age < 18)
            if is_minor:
                self.fields["consenting_party"].initial = "GUARDIAN"
                if self.assessment.guardian_name:
                    self.fields["consenting_party_name"].initial = self.assessment.guardian_name
            else:
                self.fields["consenting_party"].initial = "STUDENT"
                if self.assessment.student_name:
                    self.fields["consenting_party_name"].initial = self.assessment.student_name

    def clean(self):
        cleaned_data = super().clean()
        decision = cleaned_data.get("decision")
        confirmation = cleaned_data.get("confirmation")
        consenting_party = cleaned_data.get("consenting_party")
        consenting_party_name = (cleaned_data.get("consenting_party_name") or "").strip()

        is_minor = False
        if self.assessment:
            is_minor = self.assessment.is_minor or (self.assessment.age is not None and self.assessment.age < 18)

        if is_minor and consenting_party == "STUDENT" and decision == Assessment.ConsentStatus.GRANTED:
            self.add_error(
                "consenting_party",
                "For minors under 18 years, biometric consent must be obtained from a parent or legal guardian.",
            )

        if decision == Assessment.ConsentStatus.GRANTED:
            if not confirmation:
                self.add_error(
                    "confirmation",
                    "You must certify that identity has been verified and consent terms explained before granting consent.",
                )
            if not consenting_party_name:
                self.add_error(
                    "consenting_party_name",
                    "Please enter the full legal name of the consenting person.",
                )

        return cleaned_data


class AssessmentQuestionnaireForm(forms.ModelForm):
    """
    Comprehensive structured questionnaire form covering all 7 categories:
    A. Personal Interests
    B. Self-reported Learning Preferences
    C. Study Habits
    D. Personality Reflection (Bird Archetypes + Reflection)
    E. Career Exploration
    F. Parent/Guardian Observations
    G. Counsellor Observations
    Plus Multiple Intelligences exploratory interest ratings.
    """
    # Category A: Personal Interests
    favorite_subjects = forms.CharField(
        required=False,
        label="Favorite Subjects",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Mathematics, Physics, Computer Science"}),
        help_text="Subjects the candidate enjoys most.",
    )
    difficult_subjects = forms.CharField(
        required=False,
        label="Subjects Found Difficult / Challenging",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Chemistry, Language"}),
    )
    favorite_activities = forms.CharField(
        required=False,
        label="Favorite Activities",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Reading, Coding, Science experiments, Sports"}),
    )
    hobbies = forms.CharField(
        required=False,
        label="Hobbies & Personal Interests",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Chess, Robotics club, Photography"}),
    )
    voluntary_topics = forms.CharField(
        required=False,
        label="Topics Explored Voluntarily",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Topics student reads or watches videos about outside school"}),
    )
    extracurricular_activities = forms.CharField(
        required=False,
        label="Preferred Extracurricular Activities",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Debate club, music, sports team, science fairs"}),
    )

    # Category B: Self-Reported Learning Preferences (1 to 5 scale)
    pref_visual = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Visual Explanations (Diagrams, flowcharts, videos)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_listening = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Listening & Discussion (Verbal lessons, peer dialogue)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_reading = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Reading & Written Notes (Textbooks, summaries)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_hands_on = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Hands-on Practice (Demonstrations, building, experiments)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_individual = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Individual Study (Quiet solitary concentration)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_collaborative = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Collaborative Study (Group work, peer study pods)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    pref_practice = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Structured Practice (Step-by-step problem sets, drills)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )

    # Category C: Study Habits
    study_schedule = forms.CharField(
        required=False, label="Study Schedule & Routine",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 2 hours after school, morning study"}),
    )
    concentration_environment = forms.CharField(
        required=False, label="Concentration Environment",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Quiet bedroom desk, library, prone to phone distractions"}),
    )
    revision_frequency = forms.CharField(
        required=False, label="Revision Frequency",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Weekly active recall, only night before exams"}),
    )
    note_taking_habits = forms.CharField(
        required=False, label="Note-Taking Habits",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Bulleted lists, Cornell notes, highlighting"}),
    )
    homework_habits = forms.CharField(
        required=False, label="Homework Habits",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Completes promptly on assigned day"}),
    )
    exam_prep_habits = forms.CharField(
        required=False, label="Exam Preparation Habits",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Timed past papers 2 weeks in advance"}),
    )
    time_management_difficulties = forms.CharField(
        required=False, label="Time Management Difficulties",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Underestimating task duration, spending too long on single problems"}),
    )

    # Category D: Personality Reflection & Bird Archetypes
    eagle_score = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Eagle Score: Goal-directed, action-focused, decisive (1-5)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    owl_score = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Owl Score: Analytical, methodical, detail-oriented, systematic (1-5)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    peacock_score = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Peacock Score: Expressive, enthusiastic, socially energetic (1-5)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    dove_score = forms.IntegerField(
        required=False, min_value=1, max_value=5, label="Dove Score: Cooperative, supportive, relationship-oriented (1-5)",
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5, "placeholder": "1-5"}),
    )
    reflection_teamwork = forms.CharField(required=False, label="Teamwork Role", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Organizer, contributor, mediator"}))
    reflection_independence = forms.CharField(required=False, label="Independence", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Comfort working independently"}))
    reflection_decision_making = forms.CharField(required=False, label="Decision-Making", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Decisive vs Deliberate"}))
    reflection_speaking_in_groups = forms.CharField(required=False, label="Speaking in Groups", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Comfort presenting before peers"}))
    reflection_response_to_challenges = forms.CharField(required=False, label="Response to Challenges", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Reaction to setback or hard problems"}))
    reflection_organization = forms.CharField(required=False, label="Organization", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Desk, notebook, and schedule discipline"}))
    reflection_creativity = forms.CharField(required=False, label="Creativity", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Developing original ideas"}))
    reflection_persistence = forms.CharField(required=False, label="Persistence", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Sticking with multi-day tasks"}))
    reflection_asking_for_help = forms.CharField(required=False, label="Asking for Help", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Readiness to ask teachers or counsellors"}))

    # Multiple Intelligences Exploratory Ratings (1 to 5)
    mi_linguistic = forms.IntegerField(required=False, min_value=1, max_value=5, label="Linguistic / Verbal Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_logical_mathematical = forms.IntegerField(required=False, min_value=1, max_value=5, label="Logical / Mathematical Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_visual_spatial = forms.IntegerField(required=False, min_value=1, max_value=5, label="Visual / Spatial Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_bodily_kinesthetic = forms.IntegerField(required=False, min_value=1, max_value=5, label="Bodily / Kinesthetic Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_musical = forms.IntegerField(required=False, min_value=1, max_value=5, label="Musical / Rhythmic Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_interpersonal = forms.IntegerField(required=False, min_value=1, max_value=5, label="Interpersonal / Social Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_intrapersonal = forms.IntegerField(required=False, min_value=1, max_value=5, label="Intrapersonal / Reflective Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))
    mi_naturalistic = forms.IntegerField(required=False, min_value=1, max_value=5, label="Naturalistic / Ecological Interest (1-5)", widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}))

    # Category E: Career Exploration
    career_areas_of_interest = forms.CharField(
        required=False, label="Career Areas of Interest",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Software engineering, Architecture, Medical research"}),
    )
    preferred_work_activities = forms.CharField(
        required=False, label="Preferred Work Activities",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Building systems, laboratory experiments, creative drafting"}),
    )
    connected_subjects = forms.CharField(
        required=False, label="Subjects Connected to Career Interests",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Mathematics, Computer Science, Biology"}),
    )
    skills_to_develop = forms.CharField(
        required=False, label="Key Skills to Develop",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Advanced coding, public presentation, data visualization"}),
    )
    career_concerns_questions = forms.CharField(
        required=False, label="Career Questions & Uncertainties",
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Questions or concerns for the counsellor"}),
    )

    # Category F: Parent/Guardian Observations
    parent_observed_interests = forms.CharField(required=False, label="Observed Interests at Home", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    parent_observed_strengths = forms.CharField(required=False, label="Observed Personal Strengths", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    parent_development_areas = forms.CharField(required=False, label="Key Growth / Development Areas", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    parent_preferred_support_methods = forms.CharField(required=False, label="Preferred Support Methods at Home", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    parent_goals = forms.CharField(required=False, label="Parent / Guardian Aspirations & Goals", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))

    # Category G: Counsellor Observations
    counsellor_interview_notes = forms.CharField(required=False, label="Counsellor Interview Notes", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    counsellor_observed_engagement = forms.CharField(required=False, label="Observed Engagement & Inquiry", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    counsellor_student_goals = forms.CharField(required=False, label="Agreed Student Goals", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    counsellor_recommendations = forms.CharField(required=False, label="Pedagogical Recommendations", widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}))
    counsellor_follow_up = forms.CharField(required=False, label="Follow-up Checkpoint", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 4-week review"}))

    class Meta:
        model = AssessmentQuestionnaire
        fields = ["respondent_type", "status"]
        widgets = {
            "respondent_type": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            pi = self.instance.personal_interests or {}
            self.fields["favorite_subjects"].initial = pi.get("favorite_subjects", "")
            self.fields["difficult_subjects"].initial = pi.get("difficult_subjects", "")
            self.fields["favorite_activities"].initial = pi.get("favorite_activities", "")
            self.fields["hobbies"].initial = pi.get("hobbies", "")
            self.fields["voluntary_topics"].initial = pi.get("voluntary_topics", "")
            self.fields["extracurricular_activities"].initial = pi.get("extracurricular_activities", "")

            lp = self.instance.learning_preferences or {}
            self.fields["pref_visual"].initial = lp.get("visual_materials")
            self.fields["pref_listening"].initial = lp.get("listening_discussion")
            self.fields["pref_reading"].initial = lp.get("reading_writing")
            self.fields["pref_hands_on"].initial = lp.get("hands_on_demos")
            self.fields["pref_individual"].initial = lp.get("individual_study")
            self.fields["pref_collaborative"].initial = lp.get("collaborative_study")
            self.fields["pref_practice"].initial = lp.get("practice_problem_solving")

            sh = self.instance.study_habits or {}
            self.fields["study_schedule"].initial = sh.get("study_schedule", "")
            self.fields["concentration_environment"].initial = sh.get("concentration_environment", "")
            self.fields["revision_frequency"].initial = sh.get("revision_frequency", "")
            self.fields["note_taking_habits"].initial = sh.get("note_taking_habits", "")
            self.fields["homework_habits"].initial = sh.get("homework_habits", "")
            self.fields["exam_prep_habits"].initial = sh.get("exam_prep_habits", "")
            self.fields["time_management_difficulties"].initial = sh.get("time_management_difficulties", "")

            pr = self.instance.personality_reflection or {}
            self.fields["eagle_score"].initial = pr.get("eagle_score")
            self.fields["owl_score"].initial = pr.get("owl_score")
            self.fields["peacock_score"].initial = pr.get("peacock_score")
            self.fields["dove_score"].initial = pr.get("dove_score")
            self.fields["reflection_teamwork"].initial = pr.get("teamwork", "")
            self.fields["reflection_independence"].initial = pr.get("independence", "")
            self.fields["reflection_decision_making"].initial = pr.get("decision_making", "")
            self.fields["reflection_speaking_in_groups"].initial = pr.get("speaking_in_groups", "")
            self.fields["reflection_response_to_challenges"].initial = pr.get("response_to_challenges", "")
            self.fields["reflection_organization"].initial = pr.get("organization", "")
            self.fields["reflection_creativity"].initial = pr.get("creativity", "")
            self.fields["reflection_persistence"].initial = pr.get("persistence", "")
            self.fields["reflection_asking_for_help"].initial = pr.get("asking_for_help", "")

            mi = self.instance.multiple_intelligences or {}
            self.fields["mi_linguistic"].initial = mi.get("linguistic")
            self.fields["mi_logical_mathematical"].initial = mi.get("logical_mathematical")
            self.fields["mi_visual_spatial"].initial = mi.get("visual_spatial")
            self.fields["mi_bodily_kinesthetic"].initial = mi.get("bodily_kinesthetic")
            self.fields["mi_musical"].initial = mi.get("musical")
            self.fields["mi_interpersonal"].initial = mi.get("interpersonal")
            self.fields["mi_intrapersonal"].initial = mi.get("intrapersonal")
            self.fields["mi_naturalistic"].initial = mi.get("naturalistic")

            ce = self.instance.career_exploration or {}
            self.fields["career_areas_of_interest"].initial = ce.get("career_areas_of_interest", "")
            self.fields["preferred_work_activities"].initial = ce.get("preferred_work_activities", "")
            self.fields["connected_subjects"].initial = ce.get("connected_subjects", "")
            self.fields["skills_to_develop"].initial = ce.get("skills_to_develop", "")
            self.fields["career_concerns_questions"].initial = ce.get("career_concerns_questions", "")

            po = self.instance.parent_observations or {}
            self.fields["parent_observed_interests"].initial = po.get("observed_interests", "")
            self.fields["parent_observed_strengths"].initial = po.get("observed_strengths", "")
            self.fields["parent_development_areas"].initial = po.get("development_areas", "")
            self.fields["parent_preferred_support_methods"].initial = po.get("preferred_support_methods", "")
            self.fields["parent_goals"].initial = po.get("parent_goals", "")

            co = self.instance.counsellor_observations or {}
            self.fields["counsellor_interview_notes"].initial = co.get("interview_notes", "")
            self.fields["counsellor_observed_engagement"].initial = co.get("observed_engagement", "")
            self.fields["counsellor_student_goals"].initial = co.get("student_goals", "")
            self.fields["counsellor_recommendations"].initial = co.get("recommendations", "")
            self.fields["counsellor_follow_up"].initial = co.get("follow_up", "")

    def clean(self):
        cleaned_data = super().clean()

        was_completed = (
            bool(self.instance and self.instance.pk)
            and self.instance.status == AssessmentQuestionnaire.Status.COMPLETED
            and bool(self.instance.calculated_metrics)
        )
        prev_payload = (
            {
                "personal_interests": dict(self.instance.personal_interests or {}),
                "learning_preferences": dict(self.instance.learning_preferences or {}),
                "study_habits": dict(self.instance.study_habits or {}),
                "personality_reflection": dict(self.instance.personality_reflection or {}),
                "multiple_intelligences": dict(self.instance.multiple_intelligences or {}),
                "career_exploration": dict(self.instance.career_exploration or {}),
                "parent_observations": dict(self.instance.parent_observations or {}),
                "counsellor_observations": dict(self.instance.counsellor_observations or {}),
            }
            if was_completed
            else None
        )
        prev_metrics = dict(self.instance.calculated_metrics) if was_completed else None

        # Category A
        personal_interests = {
            "favorite_subjects": cleaned_data.get("favorite_subjects", "").strip(),
            "difficult_subjects": cleaned_data.get("difficult_subjects", "").strip(),
            "favorite_activities": cleaned_data.get("favorite_activities", "").strip(),
            "hobbies": cleaned_data.get("hobbies", "").strip(),
            "voluntary_topics": cleaned_data.get("voluntary_topics", "").strip(),
            "extracurricular_activities": cleaned_data.get("extracurricular_activities", "").strip(),
        }
        self.instance.personal_interests = personal_interests

        # Category B
        learning_preferences = {
            "visual_materials": cleaned_data.get("pref_visual"),
            "listening_discussion": cleaned_data.get("pref_listening"),
            "reading_writing": cleaned_data.get("pref_reading"),
            "hands_on_demos": cleaned_data.get("pref_hands_on"),
            "individual_study": cleaned_data.get("pref_individual"),
            "collaborative_study": cleaned_data.get("pref_collaborative"),
            "practice_problem_solving": cleaned_data.get("pref_practice"),
        }
        self.instance.learning_preferences = learning_preferences

        # Category C
        study_habits = {
            "study_schedule": cleaned_data.get("study_schedule", "").strip(),
            "concentration_environment": cleaned_data.get("concentration_environment", "").strip(),
            "revision_frequency": cleaned_data.get("revision_frequency", "").strip(),
            "note_taking_habits": cleaned_data.get("note_taking_habits", "").strip(),
            "homework_habits": cleaned_data.get("homework_habits", "").strip(),
            "exam_prep_habits": cleaned_data.get("exam_prep_habits", "").strip(),
            "time_management_difficulties": cleaned_data.get("time_management_difficulties", "").strip(),
        }
        self.instance.study_habits = study_habits

        # Category D
        personality_reflection = {
            "eagle_score": cleaned_data.get("eagle_score"),
            "owl_score": cleaned_data.get("owl_score"),
            "peacock_score": cleaned_data.get("peacock_score"),
            "dove_score": cleaned_data.get("dove_score"),
            "teamwork": cleaned_data.get("reflection_teamwork", "").strip(),
            "independence": cleaned_data.get("reflection_independence", "").strip(),
            "decision_making": cleaned_data.get("reflection_decision_making", "").strip(),
            "speaking_in_groups": cleaned_data.get("reflection_speaking_in_groups", "").strip(),
            "response_to_challenges": cleaned_data.get("reflection_response_to_challenges", "").strip(),
            "organization": cleaned_data.get("reflection_organization", "").strip(),
            "creativity": cleaned_data.get("reflection_creativity", "").strip(),
            "persistence": cleaned_data.get("reflection_persistence", "").strip(),
            "asking_for_help": cleaned_data.get("reflection_asking_for_help", "").strip(),
        }
        self.instance.personality_reflection = personality_reflection

        # Multiple Intelligences
        multiple_intelligences = {
            "linguistic": cleaned_data.get("mi_linguistic"),
            "logical_mathematical": cleaned_data.get("mi_logical_mathematical"),
            "visual_spatial": cleaned_data.get("mi_visual_spatial"),
            "bodily_kinesthetic": cleaned_data.get("mi_bodily_kinesthetic"),
            "musical": cleaned_data.get("mi_musical"),
            "interpersonal": cleaned_data.get("mi_interpersonal"),
            "intrapersonal": cleaned_data.get("mi_intrapersonal"),
            "naturalistic": cleaned_data.get("mi_naturalistic"),
        }
        self.instance.multiple_intelligences = multiple_intelligences

        # Category E
        career_exploration = {
            "career_areas_of_interest": cleaned_data.get("career_areas_of_interest", "").strip(),
            "preferred_work_activities": cleaned_data.get("preferred_work_activities", "").strip(),
            "connected_subjects": cleaned_data.get("connected_subjects", "").strip(),
            "skills_to_develop": cleaned_data.get("skills_to_develop", "").strip(),
            "career_concerns_questions": cleaned_data.get("career_concerns_questions", "").strip(),
        }
        self.instance.career_exploration = career_exploration

        # Category F
        parent_observations = {
            "observed_interests": cleaned_data.get("parent_observed_interests", "").strip(),
            "observed_strengths": cleaned_data.get("parent_observed_strengths", "").strip(),
            "development_areas": cleaned_data.get("parent_development_areas", "").strip(),
            "preferred_support_methods": cleaned_data.get("parent_preferred_support_methods", "").strip(),
            "parent_goals": cleaned_data.get("parent_goals", "").strip(),
        }
        self.instance.parent_observations = parent_observations

        # Category G
        counsellor_observations = {
            "interview_notes": cleaned_data.get("counsellor_interview_notes", "").strip(),
            "observed_engagement": cleaned_data.get("counsellor_observed_engagement", "").strip(),
            "student_goals": cleaned_data.get("counsellor_student_goals", "").strip(),
            "recommendations": cleaned_data.get("counsellor_recommendations", "").strip(),
            "follow_up": cleaned_data.get("counsellor_follow_up", "").strip(),
        }
        self.instance.counsellor_observations = counsellor_observations

        new_payload = {
            "personal_interests": personal_interests,
            "learning_preferences": learning_preferences,
            "study_habits": study_habits,
            "personality_reflection": personality_reflection,
            "multiple_intelligences": multiple_intelligences,
            "career_exploration": career_exploration,
            "parent_observations": parent_observations,
            "counsellor_observations": counsellor_observations,
        }

        requested_status = cleaned_data.get("status") or AssessmentQuestionnaire.Status.DRAFT

        # Preserve historical completed questionnaire scores if responses were not modified
        if (
            was_completed
            and requested_status == AssessmentQuestionnaire.Status.COMPLETED
            and prev_payload == new_payload
            and prev_metrics
        ):
            self.instance.calculated_metrics = prev_metrics
            return cleaned_data

        # Run domain-independent scoring algorithms
        archetype_result = calculate_bird_archetype(personality_reflection)
        learning_styles_result = calculate_learning_preferences(learning_preferences)
        mi_result = calculate_multiple_intelligences(multiple_intelligences)
        swot_result = generate_contextual_swot(
            personal_interests=personal_interests,
            study_habits=study_habits,
            personality_reflection=personality_reflection,
            parent_obs=parent_observations,
            counsellor_obs=counsellor_observations,
        )
        career_matches = match_career_exploration(
            personal_interests=personal_interests,
            career_exploration=career_exploration,
            counsellor_obs=counsellor_observations,
        )

        core_domain_statuses = (
            archetype_result.get("status"),
            learning_styles_result.get("status"),
            mi_result.get("status"),
        )
        all_core_completed = all(s == "COMPLETED" for s in core_domain_statuses)
        any_response_provided = any(
            s != "UNASSESSED" for s in (*core_domain_statuses, swot_result.get("status"))
        ) or any(
            bool(v)
            for cat in new_payload.values()
            for v in cat.values()
            if v is not None and v != ""
        )

        if requested_status == AssessmentQuestionnaire.Status.DRAFT:
            # Preserve DRAFT workflow: do not publish completed metrics on a draft
            cleaned_data["status"] = AssessmentQuestionnaire.Status.DRAFT
            self.instance.status = AssessmentQuestionnaire.Status.DRAFT
            self.instance.calculated_metrics = {}
            return cleaned_data

        if not any_response_provided:
            # Completely empty questionnaire cannot be marked PARTIAL or COMPLETED
            cleaned_data["status"] = AssessmentQuestionnaire.Status.DRAFT
            self.instance.status = AssessmentQuestionnaire.Status.DRAFT
            self.instance.calculated_metrics = {}
            return cleaned_data

        if requested_status == AssessmentQuestionnaire.Status.COMPLETED and not all_core_completed:
            # Do not automatically mark incomplete questionnaires as completed
            cleaned_data["status"] = AssessmentQuestionnaire.Status.PARTIAL
            self.instance.status = AssessmentQuestionnaire.Status.PARTIAL

        self.instance.calculated_metrics = {
            "archetype": archetype_result,
            "learning_preferences": learning_styles_result,
            "multiple_intelligences": mi_result,
            "swot": swot_result,
            "career_matches": career_matches,
        }

        return cleaned_data


class PersonalDevelopmentGoalForm(forms.ModelForm):
    class Meta:
        model = PersonalDevelopmentGoal
        fields = [
            "timeframe",
            "goal_title",
            "why_it_matters",
            "action_steps",
            "support_needed",
            "target_date",
            "status",
            "review_notes",
        ]
        widgets = {
            "timeframe": forms.Select(attrs={"class": "form-select"}),
            "goal_title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Set up daily 45-min active revision routine"}),
            "why_it_matters": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Why this milestone is important"}),
            "action_steps": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Step 1: ...\nStep 2: ..."}),
            "support_needed": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Home study desk, revision notebook"}),
            "target_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "review_notes": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Reviewer progress observations"}),
        }


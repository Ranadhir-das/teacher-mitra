"""
TeacherMitra V3 Complete Report — Page Builder Modules (Parts I–VI: P3-A through P3-F)
"""

from apps.assessments.services.v3_complete_report.pages.part1_foundation import (
    build_part1_foundation_pages,
)
from apps.assessments.services.v3_complete_report.pages.part2_biometrics import (
    build_part2_biometrics_pages,
)
from apps.assessments.services.v3_complete_report.pages.part3_study_reflection import (
    build_part3_study_reflection_pages,
)
from apps.assessments.services.v3_complete_report.pages.part4_activity_domains import (
    build_part4_activity_domains_pages,
)
from apps.assessments.services.v3_complete_report.pages.part5_academic_careers import (
    build_part5_academic_careers_pages,
)
from apps.assessments.services.v3_complete_report.pages.part6_action_plan import (
    build_part6_action_plan_pages,
)
from apps.assessments.services.v3_complete_report.pages.part7_governance import (
    build_part7_governance_pages,
)
from apps.assessments.services.v3_complete_report.pages.final_34_part1_to_3 import (
    build_final34_parts_1_to_3,
)
from apps.assessments.services.v3_complete_report.pages.final_34_part4_to_6 import (
    build_final34_parts_4_to_6,
)

__all__ = [
    "build_part1_foundation_pages",
    "build_part2_biometrics_pages",
    "build_part3_study_reflection_pages",
    "build_part4_activity_domains_pages",
    "build_part5_academic_careers_pages",
    "build_part6_action_plan_pages",
    "build_part7_governance_pages",
]

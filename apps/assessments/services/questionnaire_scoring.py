"""
TeacherMitra Questionnaire Scoring & Analytics Service
Calculates evidence-based profiles from structured student questionnaires:
- Bird-style personality archetype reflection (Eagle, Owl, Peacock, Dove)
- 7-Dimension self-reported learning preferences and actionable study strategies
- 8-Domain multiple intelligences exploratory activity interests
- Contextual 4-Quadrant educational SWOT reflection with strict source provenance
- Exploratory multidisciplinary subject & career pathway alignment

SCIENTIFIC INTEGRITY RULE:
All metrics and profiles are derived exclusively from structured student, parent,
and counsellor responses. Biometric fingerprints are NEVER used to infer personality,
learning modalities, multiple intelligences, or career aptitude.
"""

import math
from typing import Dict, Any, List, Optional


SCORING_RULES_VERSION = "1.0"
REPORT_SCHEMA_VERSION = "1.0"


def _parse_valid_rating(val: Any, min_val: float = 0.0, max_val: float = 5.0) -> Optional[float]:
    """
    Validates a numeric rating response item.
    - Rejects None, empty strings, booleans, non-numeric values, NaN/Inf, and out-of-range numbers.
    - Preserves legitimate zero scores (0 / 0.0 / "0") and distinguishes them from missing data (None).
    """
    if val is None or val == "" or isinstance(val, bool):
        return None
    if isinstance(val, str) and not val.strip():
        return None
    try:
        num = float(val)
    except (ValueError, TypeError):
        return None
    if math.isnan(num) or math.isinf(num):
        return None
    if num < min_val or num > max_val:
        return None
    return num


def _match_bird_domain_key(key: str) -> Optional[str]:
    """
    Maps a response item key strictly to one of the four bird archetypes if and only if
    it belongs to the bird archetype reflection domain. Unrelated keys return None.
    """
    if not isinstance(key, str):
        return None
    k = key.strip().lower()
    for bird_lower, bird_upper in (
        ("eagle", "EAGLE"),
        ("owl", "OWL"),
        ("peacock", "PEACOCK"),
        ("dove", "DOVE"),
    ):
        if k == bird_lower or k.startswith(f"{bird_lower}_"):
            return bird_upper
    return None

# -----------------------------------------------------------------------------
# 1. BIRD PERSONALITY ARCHETYPE SCORING
# -----------------------------------------------------------------------------

ARCHETYPE_DEFINITIONS = {
    "EAGLE": {
        "name": "Eagle",
        "title": "Action-Oriented & Decisive",
        "description": "Goal-directed, challenge-seeking, takes initiative, thrives on autonomy and tangible outcomes.",
        "strengths": ["Decisive problem solving", "Focus on clear objectives", "Self-motivated execution", "Willingness to tackle difficult tasks"],
        "growth_areas": ["Patience with iterative processes", "Active listening during team deliberation", "Managing pacing without rushing"],
        "learning_context": "Benefits from high-agency projects, competitive milestones, and independent decision making.",
    },
    "OWL": {
        "name": "Owl",
        "title": "Analytical & Methodical",
        "description": "Systematic, detail-focused, values evidence, logic, precision, and thorough preparation.",
        "strengths": ["Deep analytical rigor", "Thorough organization and planning", "High attention to detail", "Methodical research discipline"],
        "growth_areas": ["Avoiding over-analysis paralysis", "Decision making with incomplete data", "Comfort with rapid unstructured brainstorming"],
        "learning_context": "Thrives with structured syllabi, step-by-step logic models, and empirical inquiry frameworks.",
    },
    "PEACOCK": {
        "name": "Peacock",
        "title": "Expressive & Enthusiastic",
        "description": "Socially energetic, articulate, innovative, inspiring, learns through dialogue, creativity, and presentation.",
        "strengths": ["Compelling verbal communication", "Creative concept synthesis", "High social energy and enthusiasm", "Engaging peer collaboration"],
        "growth_areas": ["Sustaining attention on repetitive drills", "Detailed follow-through on routine tasks", "Structured time management"],
        "learning_context": "Excels in interactive seminars, presentation projects, debates, and dynamic creative challenges.",
    },
    "DOVE": {
        "name": "Dove",
        "title": "Cooperative & Relationship-Oriented",
        "description": "Empathetic, steady, patient, excels in supportive teamwork, active listening, and harmonious problem solving.",
        "strengths": ["Reliable and trustworthy collaborator", "Empathetic active listening", "Conflict mediation in groups", "Consistent steady follow-through"],
        "growth_areas": ["Speaking up assertively in unfamiliar groups", "Managing high-pressure time-crunched deadlines", "Embracing disruptive change"],
        "learning_context": "Flourishes in psychologically safe learning spaces, cooperative study pairs, and mentorship circles.",
    },
}


def calculate_bird_archetype(responses: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes bird personality archetype reflection profile.
    - Validates completeness independently using only bird archetype response keys.
    - Preserves legitimate zero scores (0.0) without generating default 25.0% percentages.
    - Returns explicit UNASSESSED, PARTIAL, or COMPLETED result states with provenance.
    """
    data_source = "Student Self-Report (Questionnaire: Personality Reflection)"
    evidence_source = "personality_reflection"
    disclaimer = (
        "These bird archetypes are illustrative educational reflection tools designed to foster self-awareness. "
        "They are not clinical personality diagnoses, permanent traits, or deterministic career forecasts. "
        "They are never derived from biometric fingerprints."
    )

    if not responses or not isinstance(responses, dict):
        return {
            "status": "UNASSESSED",
            "result_state": "UNASSESSED",
            "message": "No personality archetype responses recorded.",
            "primary": None,
            "secondary": None,
            "is_mixed": False,
            "delta": None,
            "profile_label": "Unassessed",
            "summary": "Personality reflection questionnaire has not been completed.",
            "scores": None,
            "averages": None,
            "total_answered": 0,
            "invalid_items": [],
            "data_source": data_source,
            "evidence_source": evidence_source,
            "scoring_version": SCORING_RULES_VERSION,
            "disclaimer": disclaimer,
        }

    raw_scores = {"EAGLE": 0.0, "OWL": 0.0, "PEACOCK": 0.0, "DOVE": 0.0}
    counts = {"EAGLE": 0, "OWL": 0, "PEACOCK": 0, "DOVE": 0}
    invalid_items: List[str] = []

    for key, val in responses.items():
        bird_key = _match_bird_domain_key(key)
        if bird_key is None:
            continue
        if val is None or val == "" or (isinstance(val, str) and not val.strip()):
            continue
        val_num = _parse_valid_rating(val, min_val=0.0, max_val=5.0)
        if val_num is None:
            invalid_items.append(str(key))
            continue

        raw_scores[bird_key] += val_num
        counts[bird_key] += 1

    total_answered = sum(counts.values())
    birds_covered = sum(1 for b in ("EAGLE", "OWL", "PEACOCK", "DOVE") if counts[b] > 0)

    if total_answered == 0:
        return {
            "status": "UNASSESSED",
            "result_state": "UNASSESSED",
            "message": "No valid personality archetype responses recorded.",
            "primary": None,
            "secondary": None,
            "is_mixed": False,
            "delta": None,
            "profile_label": "Unassessed",
            "summary": "No valid bird archetype items recorded.",
            "scores": None,
            "averages": None,
            "total_answered": 0,
            "invalid_items": invalid_items,
            "data_source": data_source,
            "evidence_source": evidence_source,
            "scoring_version": SCORING_RULES_VERSION,
            "disclaimer": disclaimer,
        }

    if total_answered < 4 or birds_covered < 4:
        partial_averages = {
            b: round(raw_scores[b] / counts[b], 2) if counts[b] > 0 else None
            for b in ("EAGLE", "OWL", "PEACOCK", "DOVE")
        }
        return {
            "status": "PARTIAL",
            "result_state": "PARTIAL",
            "message": "Partially completed (all 4 archetypes and at least 4 items required for full profile).",
            "primary": None,
            "secondary": None,
            "is_mixed": False,
            "delta": None,
            "profile_label": "Partial / In Progress",
            "summary": "Questionnaire partially completed; comparative percentage shares require all four archetype items.",
            "scores": None,
            "averages": partial_averages,
            "total_answered": total_answered,
            "birds_covered": birds_covered,
            "invalid_items": invalid_items,
            "data_source": data_source,
            "evidence_source": evidence_source,
            "scoring_version": SCORING_RULES_VERSION,
            "disclaimer": disclaimer,
        }

    averages = {
        bird: (raw_scores[bird] / counts[bird])
        for bird in ("EAGLE", "OWL", "PEACOCK", "DOVE")
    }

    total_pts = sum(averages.values())
    if total_pts == 0.0:
        # Legitimate all-zero scores: preserve 0.0% without fabricating 25.0%
        pcts = {"EAGLE": 0.0, "OWL": 0.0, "PEACOCK": 0.0, "DOVE": 0.0}
        return {
            "status": "COMPLETED",
            "result_state": "COMPLETED",
            "primary": None,
            "secondary": None,
            "is_mixed": False,
            "delta": 0.0,
            "profile_label": "Zero Score Recorded (No Dominant Archetype)",
            "summary": "All archetype reflection items were recorded with a score of 0.0.",
            "scores": pcts,
            "averages": {k: round(v, 2) for k, v in averages.items()},
            "total_answered": total_answered,
            "invalid_items": invalid_items,
            "data_source": data_source,
            "evidence_source": evidence_source,
            "scoring_version": SCORING_RULES_VERSION,
            "disclaimer": disclaimer,
        }

    pcts = {
        bird: round((averages[bird] / total_pts * 100.0), 1)
        for bird in ("EAGLE", "OWL", "PEACOCK", "DOVE")
    }

    sorted_birds = sorted(pcts.items(), key=lambda x: x[1], reverse=True)
    top_bird, top_score = sorted_birds[0]
    second_bird, second_score = sorted_birds[1]

    delta = round(top_score - second_score, 1)
    is_mixed = delta <= 4.0

    primary = top_bird
    secondary = second_bird

    if is_mixed:
        profile_label = f"Balanced / Mixed ({ARCHETYPE_DEFINITIONS[top_bird]['name']} - {ARCHETYPE_DEFINITIONS[second_bird]['name']})"
        summary_text = (
            f"The candidate exhibits an evenly balanced reflection between the {ARCHETYPE_DEFINITIONS[top_bird]['name']} "
            f"({top_score}%) and {ARCHETYPE_DEFINITIONS[second_bird]['name']} ({second_score}%) archetypes (delta: {delta}%). "
            f"This indicates situational adaptability across both goal-directed and reflective study modes."
        )
    else:
        profile_label = f"{ARCHETYPE_DEFINITIONS[top_bird]['name']} (Primary) / {ARCHETYPE_DEFINITIONS[second_bird]['name']} (Secondary)"
        summary_text = (
            f"The candidate shows a primary preference for {ARCHETYPE_DEFINITIONS[top_bird]['name']} traits ({top_score}%), "
            f"supported by secondary {ARCHETYPE_DEFINITIONS[second_bird]['name']} characteristics ({second_score}%)."
        )

    return {
        "status": "COMPLETED",
        "result_state": "COMPLETED",
        "primary": primary,
        "secondary": secondary,
        "is_mixed": is_mixed,
        "delta": delta,
        "profile_label": profile_label,
        "summary": summary_text,
        "scores": pcts,
        "averages": {k: round(v, 2) for k, v in averages.items()},
        "total_answered": total_answered,
        "invalid_items": invalid_items,
        "data_source": data_source,
        "evidence_source": evidence_source,
        "scoring_version": SCORING_RULES_VERSION,
        "disclaimer": disclaimer,
    }


# -----------------------------------------------------------------------------
# 2. LEARNING PREFERENCES & STUDY STRATEGY SCORING
# -----------------------------------------------------------------------------

LEARNING_PREFERENCE_DIMENSIONS = {
    "visual_materials": {
        "name": "Visual Materials",
        "description": "Diagrams, flowcharts, concept maps, video explanations, color coding.",
        "strategy": "Convert dense textbook prose into spatial flowcharts and labelled diagrams.",
        "icon": "eye",
    },
    "listening_discussion": {
        "name": "Listening & Discussion",
        "description": "Verbal explanations, audio lectures, peer discussions, debate.",
        "strategy": "Explain concepts aloud to a peer; record and replay summary audio notes.",
        "icon": "headphones",
    },
    "reading_writing": {
        "name": "Reading & Writing",
        "description": "Detailed written notes, summaries, reading textbooks, written self-tests.",
        "strategy": "Use the Cornell note-taking format; draft bulleted chapter syntheses.",
        "icon": "book-open",
    },
    "hands_on_demos": {
        "name": "Hands-on Practice & Doing",
        "description": "Physical demonstrations, experiments, real-world building, simulations.",
        "strategy": "Build physical or digital models; link theoretical formulas to real applications.",
        "icon": "tool",
    },
    "individual_study": {
        "name": "Individual Independent Focus",
        "description": "Solitary quiet study, self-paced progression, uninterrupted concentration.",
        "strategy": "Implement structured 45-minute distraction-free Pomodoro intervals at a dedicated desk.",
        "icon": "user",
    },
    "collaborative_study": {
        "name": "Collaborative Group Study",
        "description": "Group study circles, peer quizzing, shared problem-solving boards.",
        "strategy": "Form a 2-to-3 person study pod for weekly quiz drills and mutual concept checking.",
        "icon": "users",
    },
    "practice_problem_solving": {
        "name": "Structured Practice & Problem-Solving",
        "description": "Step-by-step problem sets, worked examples, timed sprint quizzes.",
        "strategy": "Practice with past papers under timed conditions; maintain an active error log.",
        "icon": "check-circle",
    },
}


def calculate_learning_preferences(responses: Dict[str, Any]) -> Dict[str, Any]:
    """
    Scores the 7 self-reported learning preference dimensions (scale 0-100%).
    - Validates completeness independently across the 7 learning preference keys.
    - Unanswered or invalid dimensions are marked with score=None ('Unreported'), never fabricated.
    - Legitimate zero ratings (0 / 0.0) are preserved as score=0.0 ('Low').
    """
    data_source = "Student Self-Report (Questionnaire: Learning Preferences)"
    evidence_source = "learning_preferences"
    disclaimer = (
        "Learning preferences represent self-reported study habits and contextual comfort zones, "
        "not fixed biological learning styles. Cognitive science confirms that multi-modal study "
        "(combining visual, auditory, and practice) yields the best retention regardless of self-described modality."
    )

    scored_dims = {}
    recommendations = []
    invalid_items: List[str] = []
    input_dict = responses if isinstance(responses, dict) else {}

    for dim_key, meta in LEARNING_PREFERENCE_DIMENSIONS.items():
        val = input_dict.get(dim_key)
        if val is None or val == "" or (isinstance(val, str) and not val.strip()):
            scored_dims[dim_key] = {
                "name": meta["name"],
                "score": None,
                "level": "Unreported",
                "description": meta["description"],
            }
            continue

        val_num = _parse_valid_rating(val, min_val=0.0, max_val=5.0)
        if val_num is None:
            invalid_items.append(dim_key)
            scored_dims[dim_key] = {
                "name": meta["name"],
                "score": None,
                "level": "Unreported",
                "description": meta["description"],
            }
            continue

        pct = max(0.0, min(100.0, round((val_num / 5.0) * 100.0, 1)))
        level = "High" if pct >= 75 else ("Moderate" if pct >= 50 else "Low")

        scored_dims[dim_key] = {
            "name": meta["name"],
            "score": pct,
            "level": level,
            "description": meta["description"],
        }

        if pct >= 65:
            recommendations.append({
                "dimension": meta["name"],
                "level": level,
                "score": pct,
                "strategy": meta["strategy"],
            })

    recommendations.sort(key=lambda x: x["score"], reverse=True)
    valid_count = sum(1 for d in scored_dims.values() if d["score"] is not None)
    total_dims = len(LEARNING_PREFERENCE_DIMENSIONS)

    if valid_count == 0:
        status = "UNASSESSED"
    elif valid_count < total_dims:
        status = "PARTIAL"
    else:
        status = "COMPLETED"

    return {
        "status": status,
        "result_state": status,
        "valid_dimensions_count": valid_count,
        "total_dimensions": total_dims,
        "dimensions": scored_dims,
        "top_recommendations": recommendations[:4],
        "invalid_items": invalid_items,
        "data_source": data_source,
        "evidence_source": evidence_source,
        "scoring_version": SCORING_RULES_VERSION,
        "disclaimer": disclaimer,
    }


# -----------------------------------------------------------------------------
# 3. MULTIPLE INTELLIGENCES EXPLORATORY FRAMEWORK
# -----------------------------------------------------------------------------

MI_DOMAINS = {
    "linguistic": {
        "name": "Linguistic & Verbal",
        "focus": "Reading, writing, storytelling, language nuance, debating.",
        "sample_activities": ["Creative writing", "Debate & speech", "Book analysis", "Language learning"],
        "growth_avenues": ["Keep a reflective journal", "Draft short essays or articles for school magazines"],
    },
    "logical_mathematical": {
        "name": "Logical & Mathematical",
        "focus": "Puzzles, algorithmic reasoning, numerical analysis, experimental logic.",
        "sample_activities": ["Coding & algorithms", "Math olympiad problems", "Scientific experiments", "Chess"],
        "growth_avenues": ["Engage with structured programming challenges", "Explore data analytics and logic puzzles"],
    },
    "visual_spatial": {
        "name": "Visual & Spatial",
        "focus": "3D thinking, graphic design, map reading, architectural visualization.",
        "sample_activities": ["3D modeling", "Sketching & design", "Architecture exploration", "Photography"],
        "growth_avenues": ["Practice CAD or UI design tools", "Create visual infographics of academic topics"],
    },
    "bodily_kinesthetic": {
        "name": "Bodily & Kinesthetic",
        "focus": "Physical coordination, athletic discipline, craftsmanship, hands-on building.",
        "sample_activities": ["Competitive sports", "Dance or martial arts", "Robotics assembly", "Lab craftsmanship"],
        "growth_avenues": ["Join athletics or physical training", "Participate in hands-on maker workshops"],
    },
    "musical": {
        "name": "Musical & Rhythmic",
        "focus": "Rhythm, pitch, musical composition, auditory pattern recognition.",
        "sample_activities": ["Instrument performance", "Vocal training", "Music production", "Audio editing"],
        "growth_avenues": ["Learn an acoustic or digital instrument", "Explore rhythm-based memorization techniques"],
    },
    "interpersonal": {
        "name": "Interpersonal & Social",
        "focus": "Group empathy, leadership, teamwork, negotiation, peer mentorship.",
        "sample_activities": ["Student council / clubs", "Peer tutoring", "Community volunteering", "Team sports"],
        "growth_avenues": ["Lead a school study group or volunteer project", "Practice structured active listening"],
    },
    "intrapersonal": {
        "name": "Intrapersonal & Reflective",
        "focus": "Self-awareness, independent goal setting, philosophical reflection, metacognition.",
        "sample_activities": ["Mindfulness / meditation", "Personal goal tracking", "Independent research", "Reading"],
        "growth_avenues": ["Conduct weekly self-reflection reviews", "Set longitudinal 90-day personal goals"],
    },
    "naturalistic": {
        "name": "Naturalistic & Ecological",
        "focus": "Biological observation, environmental systems, botany, wildlife, geology.",
        "sample_activities": ["Nature exploration", "Gardening / botany", "Environmental club", "Animal care"],
        "growth_avenues": ["Participate in local conservation initiatives", "Conduct outdoor ecological field logs"],
    },
}


def calculate_multiple_intelligences(responses: Dict[str, Any]) -> Dict[str, Any]:
    """
    Scores the 8 Multiple Intelligences exploratory interest domains.
    - Validates completeness independently across the 8 MI domain keys.
    - Unanswered or invalid items receive score=None ('Unreported'), never fabricated defaults.
    - Legitimate zero scores (0 / 0.0) are preserved as score=0.0 ('Exploratory').
    """
    data_source = "Student Self-Report (Questionnaire: Multiple Intelligences Survey)"
    evidence_source = "multiple_intelligences"
    disclaimer = (
        "The Multiple Intelligences framework (Howard Gardner) presented here reflects self-reported activity "
        "interests and engagement preferences. It is not an IQ test, does not measure innate general intelligence (g-factor), "
        "and must not be interpreted as a fixed cognitive ceiling. It is strictly never derived from fingerprints."
    )

    scored_domains = {}
    sorted_items = []
    invalid_items: List[str] = []
    input_dict = responses if isinstance(responses, dict) else {}

    for domain_key, meta in MI_DOMAINS.items():
        val = input_dict.get(domain_key)
        if val is None or val == "" or (isinstance(val, str) and not val.strip()):
            scored_domains[domain_key] = {
                "name": meta["name"],
                "score": None,
                "level": "Unreported",
                "focus": meta["focus"],
                "growth_avenues": meta["growth_avenues"],
            }
            continue

        val_num = _parse_valid_rating(val, min_val=0.0, max_val=5.0)
        if val_num is None:
            invalid_items.append(domain_key)
            scored_domains[domain_key] = {
                "name": meta["name"],
                "score": None,
                "level": "Unreported",
                "focus": meta["focus"],
                "growth_avenues": meta["growth_avenues"],
            }
            continue

        pct = max(0.0, min(100.0, round((val_num / 5.0) * 100.0, 1)))
        level = "High Interest" if pct >= 75 else ("Moderate Interest" if pct >= 50 else "Exploratory")

        domain_info = {
            "name": meta["name"],
            "score": pct,
            "level": level,
            "focus": meta["focus"],
            "sample_activities": meta["sample_activities"],
            "growth_avenues": meta["growth_avenues"],
        }
        scored_domains[domain_key] = domain_info
        sorted_items.append((domain_key, domain_info))

    sorted_items.sort(key=lambda x: x[1]["score"] if x[1]["score"] is not None else -1.0, reverse=True)
    valid_count = len(sorted_items)
    total_domains = len(MI_DOMAINS)

    if valid_count == 0:
        status = "UNASSESSED"
    elif valid_count < total_domains:
        status = "PARTIAL"
    else:
        status = "COMPLETED"

    positive_items = [item[1] for item in sorted_items if (item[1]["score"] or 0.0) > 0.0]

    return {
        "status": status,
        "result_state": status,
        "valid_count": valid_count,
        "total_domains": total_domains,
        "domains": scored_domains,
        "top_domains": positive_items[:3],
        "exploratory_domains": [item[1] for item in sorted_items[-2:]] if len(sorted_items) >= 4 else [],
        "invalid_items": invalid_items,
        "data_source": data_source,
        "evidence_source": evidence_source,
        "scoring_version": SCORING_RULES_VERSION,
        "disclaimer": disclaimer,
    }


# -----------------------------------------------------------------------------
# 4. CONTEXTUAL EDUCATIONAL SWOT SYNTHESIS
# -----------------------------------------------------------------------------

def generate_contextual_swot(
    personal_interests: Dict[str, Any],
    study_habits: Dict[str, Any],
    personality_reflection: Dict[str, Any],
    parent_obs: Dict[str, Any],
    counsellor_obs: Dict[str, Any],
    academic_history: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Synthesizes a 4-Quadrant SWOT reflection with strict source provenance.
    If data is missing, clearly flags sections as UNASSESSED or PARTIAL rather than fabricating entries.
    """
    personal_interests = personal_interests if isinstance(personal_interests, dict) else {}
    study_habits = study_habits if isinstance(study_habits, dict) else {}
    personality_reflection = personality_reflection if isinstance(personality_reflection, dict) else {}
    parent_obs = parent_obs if isinstance(parent_obs, dict) else {}
    counsellor_obs = counsellor_obs if isinstance(counsellor_obs, dict) else {}

    strengths = []
    weaknesses = []
    opportunities = []
    threats = []

    # 1. Strengths from student questionnaire & parent/counsellor notes
    fav_subjects = personal_interests.get("favorite_subjects", [])
    if isinstance(fav_subjects, str) and fav_subjects.strip():
        fav_subjects = [s.strip() for s in fav_subjects.split(",") if s.strip()]
    elif isinstance(fav_subjects, list):
        fav_subjects = [str(s).strip() for s in fav_subjects if str(s).strip()]
    else:
        fav_subjects = []
    if fav_subjects:
        strengths.append({
            "point": f"Reported strong interest in {', '.join(fav_subjects[:3])}.",
            "source": "Student Questionnaire — Category A (favorite_subjects)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "personal_interests.favorite_subjects",
            "is_recorded_evidence": True,
        })

    hobbies = str(personal_interests.get("hobbies", "") or "").strip()
    if hobbies:
        strengths.append({
            "point": f"Self-directed hobbies and creative pursuits: {hobbies}.",
            "source": "Student Questionnaire — Category A (hobbies)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "personal_interests.hobbies",
            "is_recorded_evidence": True,
        })

    parent_strengths = str(
        parent_obs.get("observed_strengths", "") or parent_obs.get("strengths", "") or ""
    ).strip()
    if parent_strengths:
        strengths.append({
            "point": parent_strengths,
            "source": "Guardian Observation — Category F (observed_strengths)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "parent_observations.observed_strengths",
            "is_recorded_evidence": True,
        })

    counsellor_notes_text = str(
        counsellor_obs.get("interview_notes", "")
        or counsellor_obs.get("observed_engagement", "")
        or counsellor_obs.get("session_observations", "")
        or counsellor_obs.get("observations", "")
        or ""
    ).strip()
    if counsellor_notes_text:
        snippet = counsellor_notes_text[:180].rstrip() + ("..." if len(counsellor_notes_text) > 180 else "")
        strengths.append({
            "point": snippet,
            "source": "Approved Counsellor Observation (Recorded Session Note)",
            "source_model": "Assessment / AssessmentQuestionnaire",
            "source_field": "counsellor_observations",
            "is_recorded_evidence": True,
        })

    # 2. Areas for Development (Growth Edges / Weaknesses)
    diff_subjects = personal_interests.get("difficult_subjects", [])
    if isinstance(diff_subjects, str) and diff_subjects.strip():
        diff_subjects = [s.strip() for s in diff_subjects.split(",") if s.strip()]
    elif isinstance(diff_subjects, list):
        diff_subjects = [str(s).strip() for s in diff_subjects if str(s).strip()]
    else:
        diff_subjects = []
    if diff_subjects:
        weaknesses.append({
            "point": f"Reported lower confidence or friction in {', '.join(diff_subjects[:3])}.",
            "source": "Student Questionnaire — Category A (difficult_subjects)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "personal_interests.difficult_subjects",
            "is_recorded_evidence": True,
        })

    time_mgmt = str(study_habits.get("time_management_difficulties", "") or "").strip()
    if time_mgmt:
        weaknesses.append({
            "point": f"Reported time-management challenge: {time_mgmt}.",
            "source": "Student Questionnaire — Category B (time_management_difficulties)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "study_habits.time_management_difficulties",
            "is_recorded_evidence": True,
        })

    revision_freq = str(study_habits.get("revision_frequency", "") or "").strip()
    if revision_freq and any(kw in revision_freq.lower() for kw in ("rare", "exam", "irregular")):
        weaknesses.append({
            "point": f"Reported revision cadence ({revision_freq}) may benefit from lighter weekly spacing.",
            "source": "Student Questionnaire — Category B (revision_frequency)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "study_habits.revision_frequency",
            "is_recorded_evidence": True,
        })

    parent_growth = str(
        parent_obs.get("development_areas", "") or parent_obs.get("areas_needing_support", "") or ""
    ).strip()
    if parent_growth:
        weaknesses.append({
            "point": parent_growth,
            "source": "Guardian Observation — Category F (areas_needing_support)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "parent_observations.areas_needing_support",
            "is_recorded_evidence": True,
        })

    # 3. Opportunities (External Enablers & Strategic Growth — strictly recorded!)
    extracurricular = str(personal_interests.get("extracurricular_activities", "") or "").strip()
    if extracurricular:
        opportunities.append({
            "point": f"Active or interested in extracurricular clubs/activities: {extracurricular}.",
            "source": "Student Questionnaire — Category A (extracurricular_activities)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "personal_interests.extracurricular_activities",
            "is_recorded_evidence": True,
        })

    voluntary_topics = str(personal_interests.get("voluntary_topics", "") or "").strip()
    if voluntary_topics:
        opportunities.append({
            "point": f"Self-motivated curiosity outside class: {voluntary_topics}.",
            "source": "Student Questionnaire — Category A (voluntary_topics)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "personal_interests.voluntary_topics",
            "is_recorded_evidence": True,
        })

    parent_support = str(parent_obs.get("preferred_support_methods", "") or "").strip()
    if parent_support:
        opportunities.append({
            "point": f"Recorded family support preference: {parent_support}.",
            "source": "Guardian Observation — Category F (preferred_support_methods)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "parent_observations.preferred_support_methods",
            "is_recorded_evidence": True,
        })

    counsellor_recs = str(
        counsellor_obs.get("recommendations", "") or counsellor_obs.get("actionable_recommendations", "") or ""
    ).strip()
    if counsellor_recs:
        opportunities.append({
            "point": counsellor_recs,
            "source": "Approved Counsellor Recommendation — Category G",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "counsellor_observations.actionable_recommendations",
            "is_recorded_evidence": True,
        })

    # 4. Threats / Study-Environment Friction (STRICTLY ONLY IF RECORDED — ZERO FABRICATION!)
    conc_env = str(study_habits.get("concentration_environment", "") or "").strip()
    if conc_env and any(kw in conc_env.lower() for kw in ("phone", "noise", "distract", "tv", "crowd", "mobile")):
        threats.append({
            "point": f"Reported study-environment distraction: {conc_env}.",
            "source": "Student Questionnaire — Category B (concentration_environment)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "study_habits.concentration_environment",
            "is_recorded_evidence": True,
        })

    parent_concerns = str(parent_obs.get("environmental_challenges", "") or parent_obs.get("study_risks", "") or "").strip()
    if parent_concerns:
        threats.append({
            "point": parent_concerns,
            "source": "Guardian Observation — Category F (environmental_challenges)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "parent_observations.environmental_challenges",
            "is_recorded_evidence": True,
        })

    counsellor_risks = str(counsellor_obs.get("academic_risks", "") or "").strip()
    if counsellor_risks:
        threats.append({
            "point": counsellor_risks,
            "source": "Approved Counsellor Observation — Category G (academic_risks)",
            "source_model": "AssessmentQuestionnaire",
            "source_field": "counsellor_observations.academic_risks",
            "is_recorded_evidence": True,
        })

    evidence_item_count = len(strengths) + len(weaknesses) + len(opportunities) + len(threats)

    if evidence_item_count == 0:
        status = "UNASSESSED"
    elif bool(strengths and weaknesses):
        status = "COMPLETED"
    else:
        status = "PARTIAL"

    # Generic educational examples are kept strictly separate from recorded student evidence
    generic_educational_examples = [
        {
            "category": "Generic Study Environment Tip",
            "point": "Keep phones and notifications out of reach during short focused study blocks.",
            "is_recorded_evidence": False,
        },
        {
            "category": "Generic Subject Mastery Tip",
            "point": "Revisit foundational prerequisites early when a topic feels challenging rather than waiting for exams.",
            "is_recorded_evidence": False,
        },
    ]

    return {
        "status": status,
        "result_state": status,
        "evidence_item_count": evidence_item_count,
        "strengths": strengths if strengths else [{"point": "No specific strengths recorded yet.", "source": "Pending Intake", "is_recorded_evidence": False}],
        "weaknesses": weaknesses if weaknesses else [{"point": "No specific growth areas recorded yet.", "source": "Pending Intake", "is_recorded_evidence": False}],
        "opportunities": opportunities if opportunities else [{"point": "No specific extracurricular or support opportunities recorded yet.", "source": "Pending Intake", "is_recorded_evidence": False}],
        "threats": threats if threats else [{"point": "No study-environment or academic risks were recorded during intake.", "source": "No Risk Recorded (Intake)", "is_recorded_evidence": False}],
        "generic_educational_examples": generic_educational_examples,
        "data_source": "Multi-Source Questionnaire & Intake Synthesis (Strictly Recorded Fields Only)",
        "evidence_source": "personal_interests,study_habits,parent_observations,counsellor_observations",
        "scoring_version": SCORING_RULES_VERSION,
        "disclaimer": (
            "Every student-specific SWOT entry is traced exclusively to recorded questionnaire, "
            "guardian, or approved counsellor fields. Unconducted assessments and unrecorded risks "
            "are never fabricated; generic study tips are displayed in a separate educational panel."
        ),
    }


# -----------------------------------------------------------------------------
# 5. CAREER FAMILY EXPLORATION & SUBJECT MAPPING
# -----------------------------------------------------------------------------

CAREER_FAMILIES = [
    {
        "id": "tech_computing",
        "title": "Technology, Engineering & Computing",
        "keywords": ["math", "physics", "computer", "coding", "software", "robotics", "ai", "technology"],
        "description": "Appeals to students who enjoy structured analytical problem solving, logical systems, and functional design.",
        "foundation_subjects": ["Mathematics", "Physics", "Computer Science", "Statistics"],
        "core_skills": ["Algorithmic thinking", "Software programming", "Systems design", "Data structures"],
        "investigative_questions": [
            "Do you enjoy troubleshooting broken logic or debugging code?",
            "Are you excited by building practical applications from scratch?",
        ],
    },
    {
        "id": "healthcare_biotech",
        "title": "Healthcare, Biological Sciences & Medicine",
        "keywords": ["biology", "chemistry", "medicine", "health", "biotech", "doctor", "genetics", "nature"],
        "description": "Suited for students fascinated by living systems, medical problem solving, and empirical laboratory research.",
        "foundation_subjects": ["Biology", "Chemistry", "Physics", "Mathematics"],
        "core_skills": ["Empirical methodology", "Laboratory precision", "Biological systems modeling", "Diagnostic inquiry"],
        "investigative_questions": [
            "Do biological processes and physiological mechanisms captivate your attention?",
            "Do you feel driven to improve human or environmental health through science?",
        ],
    },
    {
        "id": "economics_analytics",
        "title": "Analytics, Economics & Strategic Management",
        "keywords": ["economics", "commerce", "business", "math", "finance", "strategy", "management"],
        "description": "Engages students drawn to data-driven strategy, organizational dynamics, markets, and quantitative modeling.",
        "foundation_subjects": ["Economics", "Applied Mathematics", "Accountancy", "Statistics"],
        "core_skills": ["Quantitative financial analysis", "Strategic communication", "Market research", "Operational planning"],
        "investigative_questions": [
            "Do economic trends, global trade, and organizational incentives interest you?",
            "Do you enjoy extracting meaningful decisions from complex data charts?",
        ],
    },
    {
        "id": "design_media",
        "title": "Design, Media & Applied Creative Arts",
        "keywords": ["art", "design", "drawing", "media", "writing", "film", "architecture", "animation"],
        "description": "Ideal for students who integrate visual storytelling, spatial intuition, user empathy, and aesthetic composition.",
        "foundation_subjects": ["Fine Arts", "Visual Communication", "Psychology", "Design Thinking"],
        "core_skills": ["Visual prototyping", "Spatial narrative design", "User experience empathy", "Creative synthesis"],
        "investigative_questions": [
            "Do you naturally visualize layouts, physical environments, or brand experiences?",
            "Do you enjoy iterative creative drafting and human-centered design critique?",
        ],
    },
    {
        "id": "social_policy",
        "title": "Education, Social Sciences & Public Policy",
        "keywords": ["history", "civics", "political", "psychology", "teaching", "law", "social", "languages"],
        "description": "Resonates with students passionate about governance, societal well-being, education, ethics, and legal frameworks.",
        "foundation_subjects": ["Political Science", "History", "Psychology", "Sociology", "Law"],
        "core_skills": ["Critical text analysis", "Public advocacy & rhetoric", "Ethical policy deliberation", "Intercultural empathy"],
        "investigative_questions": [
            "Are you intrigued by constitutional rights, educational equity, or legal reasoning?",
            "Do you enjoy debating public issues and mediating differing viewpoints?",
        ],
    },
]


def match_career_exploration(
    personal_interests: Dict[str, Any],
    career_exploration: Dict[str, Any],
    counsellor_obs: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Identifies aligned career exploration families based on student's self-reported
    favorite subjects, stated career interest areas, and skills to develop.
    """
    personal_interests = personal_interests if isinstance(personal_interests, dict) else {}
    career_exploration = career_exploration if isinstance(career_exploration, dict) else {}

    fav_subjects = personal_interests.get("favorite_subjects", [])
    if isinstance(fav_subjects, str):
        fav_subjects = [s.strip().lower() for s in fav_subjects.split(",") if s.strip()]
    elif isinstance(fav_subjects, list):
        fav_subjects = [str(s).strip().lower() for s in fav_subjects if str(s).strip()]
    else:
        fav_subjects = []

    career_interests = career_exploration.get("career_areas_of_interest", [])
    if isinstance(career_interests, str):
        career_interests = [c.strip().lower() for c in career_interests.split(",") if c.strip()]
    elif isinstance(career_interests, list):
        career_interests = [str(c).strip().lower() for c in career_interests if str(c).strip()]
    else:
        career_interests = []

    combined_tokens = set(fav_subjects + career_interests)
    has_career_inputs = len(combined_tokens) > 0

    matched_families = []
    for fam in CAREER_FAMILIES:
        overlap = [kw for kw in fam["keywords"] if any(kw in token for token in combined_tokens)] if has_career_inputs else []
        score = len(overlap)

        if not has_career_inputs:
            status = "Awaiting student interest & career survey responses"
            match_level = "Unassessed"
        elif score >= 2 or any(token in fam["title"].lower() for token in career_interests):
            status = "Interest match based on recorded responses"
            match_level = "High Alignment"
        elif score == 1:
            status = "Worth exploring (Foundational subject overlap)"
            match_level = "Moderate Alignment"
        else:
            status = "Further exploration recommended"
            match_level = "Exploratory"

        matched_families.append({
            "id": fam["id"],
            "title": fam["title"],
            "description": fam["description"],
            "match_level": match_level,
            "status": status,
            "foundation_subjects": fam["foundation_subjects"],
            "core_skills": fam["core_skills"],
            "investigative_questions": fam["investigative_questions"],
            "matched_keywords": overlap,
            "data_source": "Student Self-Report (Personal Interests & Career Exploration)",
            "scoring_version": SCORING_RULES_VERSION,
        })

    level_order = {"High Alignment": 0, "Moderate Alignment": 1, "Exploratory": 2, "Unassessed": 3}
    matched_families.sort(key=lambda x: level_order.get(x["match_level"], 99))

    return matched_families


# -----------------------------------------------------------------------------
# 6. QUESTIONNAIRE COMPLETENESS & FINGERPRINT REVIEW INTEGRITY HELPERS
# -----------------------------------------------------------------------------

def evaluate_questionnaire_results(questionnaire: Any, fallback_counsellor_notes: str = "") -> Dict[str, Any]:
    """
    Evaluates a questionnaire instance safely without overwriting historical completed scores.
    - If questionnaire is None -> returns UNASSESSED across all domains with no fabricated scores.
    - If questionnaire.status == 'DRAFT' -> marks overall completion_status='DRAFT' and prevents
      draft responses from being represented as completed assessment profiles in rendered reports.
    - If questionnaire.status == 'COMPLETED' and calculated_metrics already exists -> preserves
      the stored historical scores and enriches provenance metadata without recalculating in DB.
    - Otherwise computes each domain independently from its own validated response items.
    """
    if questionnaire is None:
        arch = calculate_bird_archetype({})
        pref = calculate_learning_preferences({})
        mi = calculate_multiple_intelligences({})
        swot = generate_contextual_swot({}, {}, {}, {}, {})
        careers = match_career_exploration({}, {}, {})
        return {
            "has_questionnaire": False,
            "completion_status": "UNASSESSED",
            "db_status": None,
            "is_completed": False,
            "is_draft": False,
            "is_partial": False,
            "version": None,
            "scoring_version": SCORING_RULES_VERSION,
            "archetype": arch,
            "learning_preferences": pref,
            "multiple_intelligences": mi,
            "swot": swot,
            "career_matches": careers,
        }

    db_status = getattr(questionnaire, "status", "DRAFT")
    scoring_ver = getattr(questionnaire, "scoring_version", None) or SCORING_RULES_VERSION
    stored_metrics = getattr(questionnaire, "calculated_metrics", None) or {}

    q_personal = getattr(questionnaire, "personal_interests", None) or {}
    q_learning = getattr(questionnaire, "learning_preferences", None) or {}
    q_study = getattr(questionnaire, "study_habits", None) or {}
    q_personality = getattr(questionnaire, "personality_reflection", None) or {}
    q_mi = getattr(questionnaire, "multiple_intelligences", None) or {}
    q_career = getattr(questionnaire, "career_exploration", None) or {}
    q_parent = getattr(questionnaire, "parent_observations", None) or {}
    q_counsellor = getattr(questionnaire, "counsellor_observations", None) or {}

    # Preserve historical completed questionnaire scores when present
    if db_status == "COMPLETED" and isinstance(stored_metrics, dict) and stored_metrics:
        arch = dict(stored_metrics.get("archetype") or calculate_bird_archetype(q_personality))
        pref = dict(stored_metrics.get("learning_preferences") or calculate_learning_preferences(q_learning))
        mi = dict(stored_metrics.get("multiple_intelligences") or calculate_multiple_intelligences(q_mi))
        swot = dict(stored_metrics.get("swot") or generate_contextual_swot(q_personal, q_study, q_personality, q_parent, q_counsellor))
        careers = list(stored_metrics.get("career_matches") or match_career_exploration(q_personal, q_career, q_counsellor))

        arch.setdefault("data_source", "Student Self-Report (Questionnaire: Personality Reflection)")
        arch.setdefault("scoring_version", scoring_ver)
        pref.setdefault("data_source", "Student Self-Report (Questionnaire: Learning Preferences)")
        pref.setdefault("scoring_version", scoring_ver)
        mi.setdefault("data_source", "Student Self-Report (Questionnaire: Multiple Intelligences Survey)")
        mi.setdefault("scoring_version", scoring_ver)
        swot.setdefault("data_source", "Multi-Source Questionnaire & Intake Synthesis")
        swot.setdefault("scoring_version", scoring_ver)
    else:
        arch = calculate_bird_archetype(q_personality)
        pref = calculate_learning_preferences(q_learning)
        mi = calculate_multiple_intelligences(q_mi)
        swot = generate_contextual_swot(q_personal, q_study, q_personality, q_parent, q_counsellor)
        careers = match_career_exploration(q_personal, q_career, q_counsellor)

    domain_states = [
        arch.get("status", "UNASSESSED"),
        pref.get("status", "UNASSESSED"),
        mi.get("status", "UNASSESSED"),
    ]

    if db_status == "DRAFT":
        # Draft questionnaires must NEVER be represented as completed
        completion_status = "DRAFT"
        # Suppress finalized numerical scores on unsubmitted draft questionnaires
        draft_arch = calculate_bird_archetype({})
        draft_arch["status"] = "DRAFT"
        draft_arch["result_state"] = "DRAFT"
        draft_arch["draft_domain_state"] = arch.get("status", "UNASSESSED")
        draft_arch["message"] = "Questionnaire is in DRAFT status; finalize submission to publish profile."

        draft_pref = calculate_learning_preferences({})
        draft_pref["status"] = "DRAFT"
        draft_pref["result_state"] = "DRAFT"
        draft_pref["draft_domain_state"] = pref.get("status", "UNASSESSED")

        draft_mi = calculate_multiple_intelligences({})
        draft_mi["status"] = "DRAFT"
        draft_mi["result_state"] = "DRAFT"
        draft_mi["draft_domain_state"] = mi.get("status", "UNASSESSED")

        draft_swot = generate_contextual_swot({}, {}, {}, {}, {})
        draft_swot["status"] = "DRAFT"
        draft_swot["result_state"] = "DRAFT"

        return {
            "has_questionnaire": True,
            "completion_status": "DRAFT",
            "db_status": db_status,
            "is_completed": False,
            "is_draft": True,
            "is_partial": False,
            "version": getattr(questionnaire, "version", 1),
            "scoring_version": scoring_ver,
            "archetype": draft_arch,
            "learning_preferences": draft_pref,
            "multiple_intelligences": draft_mi,
            "swot": draft_swot,
            "career_matches": match_career_exploration({}, {}, {}),
        }

    # For PARTIAL or COMPLETED db_status, determine true validated completion status
    if all(s == "UNASSESSED" for s in domain_states) and swot.get("status") == "UNASSESSED":
        completion_status = "UNASSESSED"
    elif all(s == "COMPLETED" for s in domain_states) and db_status == "COMPLETED":
        completion_status = "COMPLETED"
    else:
        completion_status = "PARTIAL"

    return {
        "has_questionnaire": True,
        "completion_status": completion_status,
        "db_status": db_status,
        "is_completed": completion_status == "COMPLETED",
        "is_draft": False,
        "is_partial": completion_status == "PARTIAL",
        "version": getattr(questionnaire, "version", 1),
        "scoring_version": scoring_ver,
        "archetype": arch,
        "learning_preferences": pref,
        "multiple_intelligences": mi,
        "swot": swot,
        "career_matches": careers,
    }


def summarize_fingerprint_review(crops: List[Any]) -> Dict[str, Any]:
    """
    Computes an authoritative summary of fingerprint capture, quality, review, and classification states.
    Strictly distinguishes:
    - NOT_CAPTURED
    - AWAITING_REVIEW
    - CLASSIFIED (Arch, Loop, Whorl)
    - CONFIRMED_UNCLASSIFIABLE (Reviewed and confirmed UNCLEAR)
    - REJECTED_QUALITY (Degraded quality / rejected)
    """
    pattern_counts = {"ARCH": 0, "LOOP": 0, "WHORL": 0, "UNCLEAR": 0, "NOT_CAPTURED": 0}
    verified_pattern_distribution = {"ARCH": 0, "LOOP": 0, "WHORL": 0}
    review_state_counts = {
        "NOT_CAPTURED": 0,
        "AWAITING_REVIEW": 0,
        "CLASSIFIED": 0,
        "CONFIRMED_UNCLASSIFIABLE": 0,
        "REJECTED_QUALITY": 0,
    }

    crop_list = list(crops or [])
    for c in crop_list:
        pat = getattr(c, "pattern", "UNCLEAR")
        if pat in pattern_counts:
            pattern_counts[pat] += 1
        else:
            pattern_counts["UNCLEAR"] += 1

        r_state = getattr(c, "review_state", None)
        if r_state is None:
            is_rev = bool(getattr(c, "reviewed_at", None) is not None or getattr(c, "reviewed_by_id", None) is not None)
            q_stat = getattr(c, "quality_status", "CLEAR")
            if pat == "NOT_CAPTURED" or q_stat == "MISSING":
                r_state = "NOT_CAPTURED"
            elif not is_rev:
                r_state = "AWAITING_REVIEW"
            elif pat in ("ARCH", "LOOP", "WHORL"):
                r_state = "CLASSIFIED"
            elif q_stat in ("BLURRED", "LOW_CONTRAST", "SMUDGED", "PARTIAL"):
                r_state = "REJECTED_QUALITY"
            else:
                r_state = "CONFIRMED_UNCLASSIFIABLE"

        review_state_counts[r_state] = review_state_counts.get(r_state, 0) + 1
        if r_state == "CLASSIFIED" and pat in verified_pattern_distribution:
            verified_pattern_distribution[pat] += 1

    # Missing digits out of 10 standard fingers are also counted as not_captured if < 10 crops exist
    missing_records = max(0, 10 - len(crop_list))
    total_not_captured = review_state_counts["NOT_CAPTURED"] + missing_records

    classified_count = sum(verified_pattern_distribution.values())
    awaiting_count = review_state_counts["AWAITING_REVIEW"]
    confirmed_unclear_count = review_state_counts["CONFIRMED_UNCLASSIFIABLE"]
    rejected_quality_count = review_state_counts["REJECTED_QUALITY"]

    if len(crop_list) == 0 or total_not_captured == 10:
        overall_status = "NOT_CAPTURED"
    elif awaiting_count > 0:
        overall_status = "AWAITING_REVIEW"
    elif classified_count > 0:
        overall_status = "REVIEWED_CLASSIFIED"
    elif rejected_quality_count > 0 and confirmed_unclear_count == 0:
        overall_status = "REJECTED_QUALITY"
    else:
        overall_status = "REVIEWED_UNCLASSIFIABLE"

    return {
        "overall_status": overall_status,
        "total_crop_records": len(crop_list),
        "not_captured_count": total_not_captured,
        "awaiting_review_count": awaiting_count,
        "classified_count": classified_count,
        "valid_pattern_count": classified_count,
        "confirmed_unclassifiable_count": confirmed_unclear_count,
        "rejected_quality_count": rejected_quality_count,
        "review_state_counts": review_state_counts,
        "verified_pattern_distribution": verified_pattern_distribution,
        "pattern_distribution": pattern_counts,
        "data_source": "Physical Anatomical Fingerprint Observation (Non-Inferential)",
    }



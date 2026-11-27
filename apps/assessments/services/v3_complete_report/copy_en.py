"""
TeacherMitra V3 Complete Report — English Editorial Copy & Terminology (P3-A: Pages 1–10)
=========================================================================================
Contains structured, student- and family-friendly English editorial copy for Part I
(Foundation, Orientation, Profile, Dynamic TOC, Executive Summary, Methodology) and
Part II (Dermatoglyphic Anatomy, Pattern Classification, Right-Hand & Left-Hand Galleries).
"""

from typing import Dict, Any, Tuple

COPY_EN: Dict[str, Any] = {
    "edition_pill": "TEACHERMITRA V3 COMPLETE REPORT • BILINGUAL EDITION",
    "hero_title": "Student Potential, Learning Preferences & Career Exploration Report",
    "hero_subtitle": "A Structured Self-Discovery, Study Strategy & Multidisciplinary Guidance Portfolio",
    "cover_card_title": "CANDIDATE & ASSESSMENT IDENTITY",
    "lbl_student_name": "Student Name",
    "lbl_reference": "Assessment Reference",
    "lbl_dob_age": "Date of Birth & Age",
    "lbl_gender": "Gender",
    "lbl_centre": "Assessment Centre",
    "lbl_revision_date": "Assessment Revision & Date",
    "lbl_schema_template": "Schema & Template Version",
    "lbl_report_mode": "Adaptive Report Mode",
    "lbl_consent": "Biometric Consent",
    "lbl_assessor": "Supervising Assessor",
    "lbl_data_mode": "Record Provenance",
    "mode_complete": "COMPLETE REPORT (All Core Intakes Verified)",
    "mode_incomplete": "INCOMPLETE / SUMMARY REPORT (Pending Full Intake)",
    "cover_scope_title": "SCIENTIFIC SCOPE & EDUCATIONAL PURPOSE",
    "cover_scope_body": (
        "This report brings together two strictly independent records: (1) physical dermatoglyphic documentation "
        "of the student's ten finger impressions, and (2) educational reflections derived from structured student "
        "questionnaires and counselling observations. Fingerprint patterns are permanent anatomical traits formed "
        "before birth and are never used to infer intelligence, personality, or career aptitude."
    ),

    # Page 2: Welcome & Reading Guide
    "p2_tag": "PART I • SECTION 02 • WELCOME & READING GUIDE",
    "p2_title": "Welcome to Your Discovery Journey & Guide to Reading This Report",
    "p2_lead": (
        "Written for students, parents, and educators to read together: this portfolio celebrates how you enjoy "
        "learning today while offering practical ideas for school projects, study habits, and future exploration."
    ),
    "p2_letter_title": "1. A Welcome Note for the Student & Family",
    "p2_letter_p1": (
        "Every student learns, explores, and solves problems in their own way. Some students love drawing diagrams "
        "or building working models with their hands; others enjoy reading stories, debating ideas, or solving step-by-step "
        "puzzles. None of these preferences is 'better' or fixed forever—your brain grows stronger in every subject "
        "whenever you practise with curiosity and the right study tools."
    ),
    "p2_letter_p2": (
        "This report separates two distinct types of information so there is never any confusion: Part II documents "
        "your ten physical fingerprint ridge patterns (Arch, Loop, and Whorl) purely as anatomical biology, while the "
        "educational sections reflect your own questionnaire answers, study habits, and personal development goals."
    ),
    "p2_journey_title": "2. Your Four-Step Reading & Action Journey",
    "p2_status_title": "3. Understanding Assessment Status & Adaptive Report Modes",
    "p2_how_to_use_title": "4. How Students, Guardians & Educators Should Use This Report",
    "p2_how_to_use_body": (
        "• <strong>For the Student:</strong> Read your reported interests and pick one 30-day study habit (such as a 45-minute Pomodoro block or visual Mind-Map) to try this week.<br/>"
        "• <strong>For Parents & Guardians:</strong> Focus on encouragement and distraction-free study routines rather than comparing scores with siblings or peers.<br/>"
        "• <strong>For Teachers & Counsellors:</strong> Use the provenance badges to see which domains are completed vs. awaiting intake, and pair textbook lessons with multimodal activities."
    ),

    # Page 3: Student Profile & Provenance
    "p3_tag": "PART I • SECTION 03 • STUDENT PROFILE & DATA PROVENANCE",
    "p3_title": "Candidate Profile, Evidence Architecture & Domain Provenance",
    "p3_lead": (
        "Every section in a TeacherMitra assessment identifies its instrument, respondent, completion status, "
        "and interpretation boundary so families and educators can distinguish physical observations from self-reported reflections."
    ),
    "p3_sub1": "1. Registered Candidate, Guardian, Consent & Version Metadata",
    "p3_sub2": "2. Three-Tier Evidence & Scientific Separation Architecture",
    "p3_sub3": "3. Assessment Domain Completeness, Instrument & Provenance Register",

    # Page 4: Dynamic Table of Contents
    "p4_tag": "PART I • SECTION 04 • TABLE OF CONTENTS & REPORT NAVIGATION",
    "p4_title": "Contents, Six-Part Architecture & Implemented Section Directory",
    "p4_lead": (
        "This dynamic table of contents lists every active section and its exact measured page number in this edition. "
        "PDF bookmarks match these page numbers 1-to-1, including any adaptive continuation pages."
    ),
    "p4_sub1": "1. Six-Part TeacherMitra V3 Report Architecture",
    "p4_sub2": "2. Active Section & Page Directory (Synchronized with PDF Bookmarks)",
    "p4_sub3": "3. Adaptive Report Mode & Edition Scope Notice",

    # Page 5: Executive Summary
    "p5_tag": "PART I • SECTION 05 • PERSONAL DEVELOPMENT EXECUTIVE SUMMARY",
    "p5_title": "Executive Snapshot: Completion State, Verified Observations & Milestones",
    "p5_lead": (
        "A one-page synthesis of what has been verified so far across physical fingerprint review, self-reported "
        "learning preferences, activity interests, and registered 30/90/180-day development milestones."
    ),
    "p5_sub1": "1. Assessment Completion & Adaptive Mode Overview",
    "p5_sub2": "2. Verified Findings & Domain-by-Domain Snapshot",
    "p5_sub3": "3. Registered Personal Development Goals & Outstanding Intake Checklist",

    # Page 6: Educational Methodology
    "p6_tag": "PART I • SECTION 06 • SCIENTIFIC ASSESSMENT METHODOLOGY",
    "p6_title": "Assessment Methodology, Multimodal Learning & Scientific Boundaries",
    "p6_lead": (
        "Grounded in educational psychology and growth-mindset pedagogy, TeacherMitra helps students reflect on how "
        "they enjoy learning today while equipping families and teachers with practical, non-deterministic study strategies."
    ),
    "p6_sub1": "1. The Whole-Child Multimodal Study Ecosystem",
    "p6_sub2": "2. Scientific Governance & Ethical Boundaries (Evidence vs. Rejected Claims)",
    "p6_sub3": "3. Transparent Scoring Formulas & Interpretation Guidelines",

    # Page 7: Fingerprint Anatomy
    "p7_tag": "PART II • SECTION 07A • DERMATOGLYPHIC ANATOMY & MORPHOGENESIS",
    "p7_title": "Epidermal Friction Ridge Anatomy & Prenatal Formation Science",
    "p7_lead": (
        "Dermatoglyphics is the anatomical study of epidermal friction ridge skin on the fingertips and palms. "
        "These ridges form between weeks 13 and 19 of prenatal development and remain physically unchanged throughout life."
    ),
    "p7_sub1": "1. Cross-Sectional Anatomy & Prenatal Weeks 13–19 Formation Timeline",
    "p7_sub2": "2. Structural Layers of Friction Ridge Skin (Cummins & Midlo, 1943)",
    "p7_sub3": "3. Anatomical Permanence vs. Educational Plasticity (Why Biology Is Not Destiny)",

    # Page 8: Pattern Classification
    "p8_tag": "PART II • SECTION 07B • PATTERN TAXONOMY & REVIEW PROTOCOL",
    "p8_title": "Primary Pattern Archetypes, Landmarks & Five-State Review Protocol",
    "p8_lead": (
        "Morphological classification examines three structural landmarks on each fingertip impression: the central "
        "Core turnaround, the triangular Delta Triradius convergence points, and continuous ridge flow symmetry."
    ),
    "p8_sub1": "1. The Three Primary Pattern Families: Arch (Delta = 0), Loop (Delta = 1) & Whorl (Delta >= 2)",
    "p8_sub2": "2. Optical Image Quality Metrics (Laplacian Sharpness & Grayscale Contrast)",
    "p8_sub3": "3. The Five-State Human Review & Verification Protocol",

    # Page 9: Right-Hand Gallery
    "p9_tag": "PART II • SECTION 08A • RIGHT-HAND BIOMETRIC GALLERY (DIGITS R1–R5)",
    "p9_title": "Right-Hand Palmar Orientation & Digit Impressions (R1 to R5)",
    "p9_lead": (
        "Each right-hand impression is organized anatomically from Right Thumb (R1) to Right Little Finger (R5), "
        "displaying its private optical crop, sharpness and contrast scores, and verified human review status."
    ),
    "p9_sub1": "1. Right-Hand Anatomical Digit Orientation (R1 Thumb to R5 Little)",
    "p9_sub2": "2. Right-Hand Ten-Finger Biometric Verification Cards (Digits R1–R5)",
    "p9_sub3": "3. Right-Hand Inspection Ledger & Quality Notes",

    # Page 10: Left-Hand Gallery
    "p10_tag": "PART II • SECTION 08B • LEFT-HAND BIOMETRIC GALLERY (DIGITS L1–L5)",
    "p10_title": "Left-Hand Digit Impressions (L1 to L5) & Verified Pattern Summary",
    "p10_lead": (
        "Each left-hand impression is organized from Left Thumb (L1) to Left Little Finger (L5), followed by the "
        "candidate's complete 10-finger verified pattern distribution tally."
    ),
    "p10_sub1": "1. Left-Hand Anatomical Digit Orientation (L1 Thumb to L5 Little)",
    "p10_sub2": "2. Left-Hand Ten-Finger Biometric Verification Cards (Digits L1–L5)",
    "p10_sub3": "3. Candidate 10-Finger Verified Pattern Distribution & Non-Inference Certification",

    # Canonical Page 16 (SEC-13A): Eight-Domain Interest Overview
    "p16_tag": "PART IV • SECTION 13A • EIGHT ACTIVITY-INTEREST DOMAINS OVERVIEW",
    "p16_title": "Eight Educational Activity-Interest Domains & Polar Radar Profile",
    "p16_lead": (
        "Inspired by Howard Gardner's educational framework, these eight domains reflect the types of school "
        "projects, hobbies, and problem-solving activities the student currently enjoys—never an IQ score, "
        "innate cognitive ceiling, or fingerprint-derived trait."
    ),
    "p16_sub1": "1. Eight-Domain Self-Reported Activity Interest Bars & Polar Radar",
    "p16_sub2": "2. Practical Guide to the Eight Educational Activity Domains",
    "p16_sub3": "3. Scoring Formula, Interpretation Bands & Non-IQ Scientific Boundary",

    # Canonical Page 17 (SEC-13B): Linguistic & Logical-Mathematical
    "p17_tag": "PART IV • SECTION 13B • VERBAL & LOGICAL-MATHEMATICAL PROFILES",
    "p17_title": "Activity Profiles 1 & 2: Linguistic-Verbal & Logical-Mathematical",
    "p17_lead": (
        "Explores how the student engages with reading, storytelling, and verbal expression alongside structured "
        "puzzles, numerical reasoning, coding, and step-by-step scientific inquiry."
    ),

    # Canonical Page 18 (SEC-13C): Visual-Spatial & Bodily-Kinesthetic
    "p18_tag": "PART IV • SECTION 13C • VISUAL-SPATIAL & HANDS-ON MAKER PROFILES",
    "p18_title": "Activity Profiles 3 & 4: Visual-Spatial Design & Hands-On Maker Activities",
    "p18_lead": (
        "Explores spatial visualization, diagrams, sketching, and architecture alongside physical coordination, "
        "robotics assembly, model-building, laboratory craftsmanship, and athletics."
    ),

    # Canonical Page 19 (SEC-13D): Musical & Interpersonal
    "p19_tag": "PART IV • SECTION 13D • MUSICAL-RHYTHMIC & INTERPERSONAL PROFILES",
    "p19_title": "Activity Profiles 5 & 6: Musical-Rhythmic & Interpersonal Collaboration",
    "p19_lead": (
        "Explores rhythm, melody, auditory pattern appreciation, and performing arts alongside teamwork, "
        "peer communication, empathy, and collaborative group leadership."
    ),

    # Canonical Page 20 (SEC-13E): Intrapersonal & Naturalistic
    "p20_tag": "PART IV • SECTION 13E • INTRAPERSONAL & NATURALISTIC PROFILES",
    "p20_title": "Activity Profiles 7 & 8: Intrapersonal Reflection & Naturalistic Inquiry",
    "p20_lead": (
        "Explores independent goal-setting, self-reflection, and quiet inquiry alongside nature observation, "
        "biodiversity, environmental science, botany, and outdoor investigation."
    ),

    # Canonical Page 21 (SEC-14): Extracurricular Exploration
    "p21_tag": "PART IV • SECTION 14 • EXTRACURRICULAR EXPLORATION & ENRICHMENT",
    "p21_title": "Extracurricular Exploration, Student Hobbies & Weekly Activity Matrix",
    "p21_lead": (
        "Connects the student's recorded hobbies and favorite activities with a balanced four-quadrant "
        "co-curricular exploration guide. Clearly separates recorded student responses from general educational ideas."
    ),
    "p21_sub1": "1. Student-Reported Hobbies, Favorite Activities & Co-Curricular Interests (Recorded Evidence)",
    "p21_sub2": "2. Four-Quadrant Extracurricular Exploration Matrix (Educational Examples)",
    "p21_sub3": "3. Suggested Weekly Exploration Routine & Starter Project Ideas (Non-Aptitude Guidance)",

    # Running Footer
    "footer_disclaimer": "TeacherMitra Educational Assessment • Strict Biometric–Psychometric Separation",
}

ACTIVITY_DOMAINS_EN: Dict[str, Dict[str, Any]] = {
    "linguistic": {
        "number": 1,
        "code": "DOM-01",
        "name": "Linguistic & Verbal",
        "short_label": "Verbal",
        "title": "1. Linguistic & Verbal Expression Activities",
        "color": "#1d4ed8",
        "tint": "#eff6ff",
        "short_focus": "Reading, creative writing, storytelling & debates; projects: story anthologies, book podcasts & family reading.",
        "description": (
            "Encompasses enjoyment of reading, storytelling, creative writing, vocabulary exploration, "
            "explaining ideas aloud, and participating in classroom discussions or debates."
        ),
        "enjoyable_activities": "Reading storybooks & biographies, creative writing, word puzzles, debating, recording podcast summaries.",
        "example_projects": "Write and illustrate a short story anthology, host a school book-review podcast, or prepare a structured debate brief.",
        "relevant_subjects": "English, Bengali / Regional Literature, History, Media Studies, Foreign Languages.",
        "skill_development": "Keep a daily 5-sentence vocabulary & reflection journal; summarise textbook chapters in your own spoken words.",
        "guardian_teacher_tips": "Encourage family book discussions and ask the student to teach back a newly read chapter at dinner.",
        "high_interp": "Student self-report indicates strong current enjoyment of reading, writing, and verbal expression activities.",
        "mod_interp": "Student self-report shows comfortable engagement with verbal and reading activities alongside other modalities.",
        "low_interp": "Student self-report indicates lower current preference for text-heavy activities; pair reading with visual comic storyboards.",
        "zero_interp": "Student recorded a 0.0% rating for verbal activities today; introduce low-pressure storytelling games and graphic novels.",
    },
    "logical_mathematical": {
        "number": 2,
        "code": "DOM-02",
        "name": "Logical & Mathematical",
        "short_label": "Logic",
        "title": "2. Logical, Mathematical & Algorithmic Activities",
        "color": "#0f766e",
        "tint": "#f0fdfa",
        "short_focus": "Logic puzzles, numerical patterns & Python/Scratch coding; projects: data charts, calculators & Error-Reflection logs.",
        "description": (
            "Reflects interest in puzzles, patterns, cause-and-effect experiments, numerical problem-solving, "
            "strategy games, and step-by-step computer programming logic."
        ),
        "enjoyable_activities": "Strategy board games (Chess, Sudoku), coding in Scratch/Python, math puzzles, measuring and graphing experiments.",
        "example_projects": "Build a Python calculator or weather data chart, design a budget spreadsheet for a school event, or solve Olympiad puzzles.",
        "relevant_subjects": "Mathematics, Computer Science, Physics, Statistics, Economics.",
        "skill_development": "Practise 5 structured logic problems daily using an Error-Reflection Notebook to understand how each step works.",
        "guardian_teacher_tips": "Play strategy games together and show how math connects to real-world sports stats, shopping, and coding.",
        "high_interp": "Student self-report shows high enthusiasm for logical puzzles, numerical reasoning, and structured problem-solving.",
        "mod_interp": "Student self-report indicates steady interest in logical and step-by-step analytical tasks.",
        "low_interp": "Student self-report shows emerging interest in abstract logic; connect math concepts to hands-on visual models.",
        "zero_interp": "Student recorded a 0.0% rating for logical-mathematical tasks; use tangible games and visual blocks to build confidence.",
    },
    "visual_spatial": {
        "number": 3,
        "code": "DOM-03",
        "name": "Visual & Spatial",
        "short_label": "Spatial",
        "title": "3. Visual, Spatial & Design Activities",
        "color": "#7c3aed",
        "tint": "#faf5ff",
        "short_focus": "Thinking in pictures, diagrams, Mind-Maps & 3D design; projects: colour-coded posters, flowcharts & scale models.",
        "description": (
            "Covers enjoyment of thinking in pictures, drawing diagrams, colour-coding notes, reading maps, "
            "origami, architectural scale models, photography, and visual design."
        ),
        "enjoyable_activities": "Sketching, Mind-Mapping, origami & 3D paper crafts, photography, poster/infographic design, geometry puzzles.",
        "example_projects": "Convert a science chapter into a giant colour-coded Mind-Map poster, or construct a 3D architectural scale model.",
        "relevant_subjects": "Geometry, Fine Arts, Geography, Design Thinking, Engineering Graphics, Biology Diagrams.",
        "skill_development": "Replace plain text notes with flowcharts, spatial timelines, and annotated diagrams for every major school topic.",
        "guardian_teacher_tips": "Provide coloured pens, graph paper, and diagram templates; praise clear visual organization in notebooks.",
        "high_interp": "Student self-report highlights strong enjoyment of visual diagrams, spatial design, and picture-based exploration.",
        "mod_interp": "Student self-report reflects balanced appreciation for diagrams, maps, and visual learning aids.",
        "low_interp": "Student self-report shows lower current use of visual sketching; introduce simple 3-box flowcharts for revision.",
        "zero_interp": "Student recorded a 0.0% rating for visual-spatial tasks; start with pre-drawn graphic organizers during study.",
    },
    "bodily_kinesthetic": {
        "number": 4,
        "code": "DOM-04",
        "name": "Bodily & Kinesthetic",
        "short_label": "Body",
        "title": "4. Bodily, Physical & Hands-On Maker Activities",
        "color": "#b45309",
        "tint": "#fffbeb",
        "short_focus": "Learning by doing, robotics kits, lab experiments & sports; projects: working sensor circuits, clay models & drama.",
        "description": (
            "Reflects enjoyment of learning by doing: building physical models, robotics tinkering, science lab "
            "experiments, crafts, athletics, drama/role-play, and active movement."
        ),
        "enjoyable_activities": "Robotics & electronics kits, hands-on science experiments, model making, team sports, martial arts, theatre.",
        "example_projects": "Assemble a working sensor circuit or pulley machine, build a clay anatomical model, or demonstrate physics through sports.",
        "relevant_subjects": "Experimental Physics & Chemistry Labs, Robotics, Physical Education, Performing Arts, Design & Technology.",
        "skill_development": "Use physical flashcards, walk while reciting key formulas, and build tangible prototypes for abstract concepts.",
        "guardian_teacher_tips": "Include short movement breaks between 45-minute study blocks and encourage maker/lab projects at home.",
        "high_interp": "Student self-report indicates high energy for hands-on building, physical movement, and practical experiments.",
        "mod_interp": "Student self-report shows healthy enjoyment of practical demonstrations, sports, and maker activities.",
        "low_interp": "Student self-report shows lower current preference for physical crafts; try simple tabletop science kits.",
        "zero_interp": "Student recorded a 0.0% rating for hands-on/physical tasks; incorporate light stretch breaks and simple lab demos.",
    },
    "musical": {
        "number": 5,
        "code": "DOM-05",
        "name": "Musical & Rhythmic",
        "short_label": "Music",
        "title": "5. Musical, Rhythmic & Auditory Pattern Activities",
        "color": "#be123c",
        "tint": "#fff1f2",
        "short_focus": "Rhythm, melody, instruments & auditory patterns; projects: rhythmic memory songs, sound-wave labs & poetry meter.",
        "description": (
            "Encompasses sensitivity to rhythm, melody, cadence, singing, playing musical instruments, "
            "audio composition, and using rhythmic mnemonics to remember sequences."
        ),
        "enjoyable_activities": "Playing an instrument (keyboard, tabla, guitar), vocal music, rhythm clapping, digital audio creation, poetry meter.",
        "example_projects": "Compose a rhythmic mnemonic song for periodic table elements or historical timelines; explore sound-wave physics.",
        "relevant_subjects": "Music & Performing Arts, Acoustics (Physics of Sound), Poetry & Phonetics, Cultural Studies.",
        "skill_development": "Read poetic and language passages aloud with rhythm; use spoken cadence to memorize formulas and lists.",
        "guardian_teacher_tips": "Support music practice as a joyful creative outlet and use audio recordings for language pronunciation.",
        "high_interp": "Student self-report reflects strong enthusiasm for music, rhythm, and auditory pattern activities.",
        "mod_interp": "Student self-report indicates appreciative engagement with musical and rhythmic activities.",
        "low_interp": "Student self-report shows exploratory interest in music; use spoken rhythm and audio summaries occasionally.",
        "zero_interp": "Student recorded a 0.0% rating for musical activities; keep study environments quiet and free of background audio.",
    },
    "interpersonal": {
        "number": 6,
        "code": "DOM-06",
        "name": "Interpersonal & Social",
        "short_label": "Social",
        "title": "6. Interpersonal, Teamwork & Collaborative Activities",
        "color": "#0284c7",
        "tint": "#f0f9ff",
        "short_focus": "Teamwork, peer tutoring (Feynman technique) & clubs; projects: 3-student quiz circles, group labs & volunteering.",
        "description": (
            "Reflects enjoyment of working with peers, group brainstorming, mentoring classmates, community "
            "volunteering, active listening, and organizing team initiatives."
        ),
        "enjoyable_activities": "Group study pods, peer tutoring (Feynman technique), student clubs, Model UN, team sports, community volunteering.",
        "example_projects": "Organize a 3-student weekly quiz circle, lead a classroom recycling drive, or co-present a group science project.",
        "relevant_subjects": "Social Studies, Civics, Communication Skills, Business/Commerce Projects, Collaborative Lab Work.",
        "skill_development": "Practise the Feynman Method by explaining one difficult lesson each week to a classmate or family member.",
        "guardian_teacher_tips": "Pair independent desk study with structured 30-minute peer discussion or family Q&A review sessions.",
        "high_interp": "Student self-report shows strong enjoyment of teamwork, peer discussion, and collaborative group activities.",
        "mod_interp": "Student self-report indicates comfortable balance between cooperative group work and individual tasks.",
        "low_interp": "Student self-report prefers quieter one-on-one interactions over large groups; start with a 2-person study buddy pair.",
        "zero_interp": "Student recorded a 0.0% rating for group activities; respect solo study comfort while practicing brief 1-on-1 sharing.",
    },
    "intrapersonal": {
        "number": 7,
        "code": "DOM-07",
        "name": "Intrapersonal & Reflective",
        "short_label": "Reflective",
        "title": "7. Intrapersonal, Reflective & Goal-Planning Activities",
        "color": "#4f46e5",
        "tint": "#eef2ff",
        "short_focus": "Self-awareness, personal goal tracking & quiet inquiry; projects: 30-day study-habit journals & solo portfolios.",
        "description": (
            "Covers self-awareness, independent study discipline, personal goal tracking, reflective journaling, "
            "and understanding one's own study habits and emotional focus."
        ),
        "enjoyable_activities": "Personal goal tracking, quiet independent reading, reflective journaling, self-paced research projects, mindfulness.",
        "example_projects": "Maintain a 30-day Study Habit & Error-Reflection Journal, or complete an independent deep-dive research portfolio.",
        "relevant_subjects": "Philosophy & Ethics, Literature Reflection, Independent Research Projects, Self-Paced Coding/Math.",
        "skill_development": "Spend 5 minutes every Sunday reviewing what study methods worked best during the week and setting next week's goal.",
        "guardian_teacher_tips": "Provide a quiet personal study corner and invite the student to set their own weekly 30/90-day targets.",
        "high_interp": "Student self-report highlights strong comfort with independent reflection, self-paced study, and personal goal setting.",
        "mod_interp": "Student self-report shows steady engagement with personal reflection and independent task ownership.",
        "low_interp": "Student self-report indicates developing self-reflection habits; use a simple 3-checkbox daily study tracker.",
        "zero_interp": "Student recorded a 0.0% rating for solo reflective tasks; guide reflection gently through short conversational check-ins.",
    },
    "naturalistic": {
        "number": 8,
        "code": "DOM-08",
        "name": "Naturalistic & Ecological",
        "short_label": "Nature",
        "title": "8. Naturalistic, Ecological & Environmental Activities",
        "color": "#15803d",
        "tint": "#f0fdf4",
        "short_focus": "Plants, animals, ecosystems, weather & outdoor observation; projects: biodiversity herbarium logs & weather trackers.",
        "description": (
            "Reflects curiosity about the living world, plants, animals, ecosystems, weather patterns, geology, "
            "sustainability, and classifying natural phenomena."
        ),
        "enjoyable_activities": "Gardening & botany logs, bird/wildlife observation, nature photography, environmental clubs, astronomy & weather tracking.",
        "example_projects": "Create a local plant biodiversity herbarium log, build a rainwater/weather monitor, or map neighborhood ecosystems.",
        "relevant_subjects": "Biology, Environmental Science, Geography, Earth Sciences, Chemistry, Agricultural Sciences.",
        "skill_development": "Keep a field observation notebook recording patterns in plants, weather, or biological classification tables.",
        "guardian_teacher_tips": "Connect science lessons to outdoor walks, botanical gardens, science museums, and kitchen biology experiments.",
        "high_interp": "Student self-report shows high curiosity for nature, living systems, biodiversity, and environmental observation.",
        "mod_interp": "Student self-report reflects positive interest in biological, environmental, and outdoor science topics.",
        "low_interp": "Student self-report shows emerging exposure to outdoor/nature projects; try a simple windowsill plant-growth log.",
        "zero_interp": "Student recorded a 0.0% rating for nature activities today; connect ecological systems to interactive digital simulations.",
    },
}


FINGER_LABELS_EN: Dict[str, Tuple] = {
    "R_THUMB": ("R1", "Right Thumb", "R1 • Right Thumb"),
    "R_INDEX": ("R2", "Right Index", "R2 • Right Index"),
    "R_MIDDLE": ("R3", "Right Middle", "R3 • Right Middle"),
    "R_RING": ("R4", "Right Ring", "R4 • Right Ring"),
    "R_LITTLE": ("R5", "Right Little", "R5 • Right Little"),
    "L_THUMB": ("L1", "Left Thumb", "L1 • Left Thumb"),
    "L_INDEX": ("L2", "Left Index", "L2 • Left Index"),
    "L_MIDDLE": ("L3", "Left Middle", "L3 • Left Middle"),
    "L_RING": ("L4", "Left Ring", "L4 • Left Ring"),
    "L_LITTLE": ("L5", "Left Little", "L5 • Left Little"),
}

PATTERN_LABELS_EN: Dict[str, str] = {
    "ARCH": "Arch",
    "LOOP": "Loop",
    "WHORL": "Whorl",
    "UNCLEAR": "Unclassifiable",
    "NOT_CAPTURED": "Not Captured",
}

REVIEW_STATE_LABELS_EN: Dict[str, str] = {
    "CLASSIFIED": "CLASSIFIED",
    "AWAITING_REVIEW": "AWAITING REVIEW",
    "CONFIRMED_UNCLASSIFIABLE": "UNCLASSIFIABLE",
    "REJECTED_QUALITY": "REJECTED QUALITY",
    "NOT_CAPTURED": "NOT CAPTURED",
}

QUALITY_LABELS_EN: Dict[str, str] = {
    "CLEAR": "Clear",
    "LOW_CONTRAST": "Low Contrast",
    "BLURRED": "Blurred",
    "SMUDGED": "Smudged",
    "PARTIAL": "Partial",
    "MISSING": "Missing",
}

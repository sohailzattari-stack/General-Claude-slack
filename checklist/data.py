"""
Structured QA/QC checklist for Wellfield Drawings review.
Each section maps to a drawing type or review category.
"""

GLOBAL_CHECKS = [
    "Detect typos, spelling mistakes, grammatical errors",
    "Detect missing arrows, leaders, north arrows, scale bars",
    "Detect missing initials, dates, revision tags, logos",
    "Detect inconsistent fonts, text sizes, multileader styles",
    "Detect overlapping text or unreadable annotations",
    "Detect unintended changes not referenced in redline markups",
    "Detect incorrect lineweights or linetypes",
    "Detect missing or incorrect references to details/sheets",
    "Verify revision clouds correspond to actual changes",
    "Verify drawing revisions match revision block information",
    "Verify no accidental deletions occurred",
    "Verify all redline comments were fully implemented",
    "Verify title consistency across all sheets",
    "Verify legends match actual symbols used",
    "Verify viewport alignment and clipping",
    "Verify all dimensions and labels remain readable",
    "Verify all symbols are consistent and match standards",
    "Verify no hidden/frozen layers accidentally affect output",
    "Verify all drafting complies with Comcor and Client CAD standards",
]

SHEET_CHECKLISTS = {
    "cover_page": {
        "label": "Cover Page",
        "sheet_codes": ["cover", "c001", "c000"],
        "review_items": [
            "Comcor IGRS & client latest logo, correct drawing name, site name, key plan (if applicable), correct issue title and date",
            "Issue title and date match revision block",
            "Drawing name and number in index match drawing set",
        ],
        "additional_checks": [
            "Verify sheet index matches actual sheet order",
            "Verify all referenced sheets exist",
            "Verify project title consistency",
            "Verify issue date formatting consistency",
            "Verify no outdated logos remain",
            "Verify key plan orientation correctness",
        ],
    },
    "title_block": {
        "label": "Title Block (All Sheets)",
        "sheet_codes": [],  # applies to all sheets
        "review_items": [
            "Latest Comcor standard title block or client standard title block",
            "Title block centered on sheet",
            "Revision block: name, issue number, date, initials",
            "Latest Comcor or IGRS and client logo",
            "Correct site name",
            "Correct drawing name and number",
            "All text aligned and per Comcor/Client CAD standards",
            "File name and path per Comcor/Client CAD standards",
        ],
        "additional_checks": [
            "Verify revision sequence consistency",
            "Verify revision descriptions match actual changes",
            "Verify initials are present and correct",
            "Verify title block scaling consistency",
            "Verify sheet numbering consistency",
            "Verify no clipped title block elements",
            "Verify all mandatory metadata fields populated",
        ],
    },
    "w1001": {
        "label": "W1001 – Pre-Construction / Existing Conditions Sheet",
        "sheet_codes": ["w1001"],
        "review_items": [
            "Ensure legend accurately represents existing conditions (include proposed conditions if on separate sheet)",
            "Verify viewport is at correct layer, scale, centered, and squared",
            "Include scale bar and North Arrow pointing correctly",
            "Standard W1001 notes and correct surface references under notes",
            "Confirm all existing features visible, styled correctly, and on dark line weights",
            "Pre-construction surface visible and surface label visible with correct style",
            "Maintain consistent text style, size, orientation, and multileader formatting with no overlaps",
            "Hide/freeze COGO points and proposed components",
            "Correct and consistent symbols; symbol sizes match legend",
            "Property lines, nearby streets, access road labeled, map/keyplan (if applicable)",
            "Correct linetype scale (CA, FM, SL…)",
        ],
        "additional_checks": [
            "Verify all existing utilities visible",
            "Verify grayscale consistency for existing conditions",
            "Verify contours display properly",
            "Verify no missing labels on existing infrastructure",
            "Verify all existing elevations readable",
            "Verify annotation density remains readable",
            "Verify no accidental proposed elements visible",
        ],
    },
    "w1002": {
        "label": "W1002 – Proposed System Layout Sheet",
        "sheet_codes": ["w1002"],
        "review_items": [
            "Ensure legend accurately represents proposed conditions (include existing conditions if on separate sheet)",
            "Verify viewport is at correct layer, scale, centered, and squared",
            "Include scale bar and North Arrow pointing correctly",
            "Standard and drawing-specific W1002 notes, and correct surface references under notes",
            "Well schedule visible, aligned, and latest issue",
            "Confirm all relevant existing features are grayscale",
            "Proposed and relevant surfaces visible with correct labels/styles",
            "Consistent text style, size, orientation, and no text overlap",
            "Consistent multileader style and size",
            "Future components and COGO points hidden/frozen",
            "Correct and consistent symbols; symbol sizes match legend",
            "Property lines, nearby streets, access road labeled, map/keyplan (if applicable)",
            "Correct linetype scale (CA, FM, SL…)",
        ],
        "additional_checks": [
            "Verify proposed infrastructure connectivity",
            "Verify flow directions correct",
            "Verify proposed labels readable",
            "Verify no duplicate labels",
            "Verify schedule values match plan labels",
            "Verify all proposed components correctly identified",
            "Verify alignment consistency between plan elements and schedules",
        ],
    },
    "w1101": {
        "label": "W1101–W110x – Plan & Profile Sheets",
        "sheet_codes": ["w110", "w111", "w112", "w113", "w114", "w115"],
        "review_items": [
            "Legend (if applicable) matches size and layer",
            "Plan & Profile viewport at correct layer, scale, centered, and squared",
            "Plan & Profile title, scale bar, and north arrow",
            "Label and align proposed headers, sub-headers, laterals, wells, PDT/GDT, FCs, COs etc.; flow arrows in correct direction",
            "Surfaces use correct style in plan view and correct labels in profile view",
            "Station/chainage direction in plan view from right to left and matches direction in profile view",
            "Labels referring to details match W13 series drawings",
            "Wells, FCs, COs, PDT/GDT, COGO points etc. visible, labeled, and not overlapped",
            "Consistent text style, size, orientation, and no overlap",
        ],
        "additional_checks": [
            "Verify pipe slopes consistency",
            "Verify profile elevations consistency",
            "Verify invert elevations accuracy",
            "Verify stationing continuity",
            "Verify profile grid readability",
            "Verify profile scales consistent",
            "Verify vertical exaggeration noted if applicable",
            "Verify flow arrows consistent with grading",
            "Verify utility crossings coordinated",
            "Verify no broken profile linework",
            "Verify callouts correctly reference details",
            "Verify no mismatched labels between plan and profile",
        ],
    },
    "w1301": {
        "label": "W1301–W130x – Detail Sheets",
        "sheet_codes": ["w130", "w131", "w132", "w133", "w134"],
        "review_items": [
            "Latest Comcor/Client standard details used",
            "Correct fittings and sizes",
            "All components labeled with correct text style, multileader style, and dimension style",
            "Scaled to 1:20 or each detail zoomed uniformly if not to scale",
            "Standard and drawing-specific W1300 notes and detail notes",
            "Correct detail numbering and sequence placement",
        ],
        "additional_checks": [
            "Verify dimensions readable",
            "Verify detail references correct",
            "Verify fittings orientation correct",
            "Verify section/detail match callouts",
            "Verify all detail components visible",
            "Verify no overlapping annotations",
            "Verify symbols match legend standards",
            "Verify detail scales consistent",
            "Verify no outdated standard details used",
        ],
    },
}

REDLINE_REVIEW = {
    "label": "Redline Implementation Review",
    "steps": [
        "Read all redline markups carefully",
        "Determine intended revisions",
        "Verify each requested revision was implemented",
        "Detect partial implementations",
        "Detect incorrect implementations",
        "Detect unintended modifications outside markup scope",
        "Detect deleted or altered annotations not referenced in redlines",
        "Detect accidental geometry or text shifts",
    ],
    "classification": [
        "Correctly Implemented",
        "Partially Implemented",
        "Not Implemented",
        "Unclear / Requires Manual Review",
    ],
}

UNINTENDED_CHANGE_TYPES = [
    "moved text",
    "deleted labels",
    "altered dimensions",
    "changed elevations",
    "modified schedules",
    "shifted geometry",
    "changed linetypes",
    "hidden objects",
    "viewport changes",
    "altered scales",
    "missing symbols",
    "broken references",
    "changed title block information",
    "altered revision information",
    "modified legends",
    "annotation formatting changes",
]

FINAL_REVIEW_STEPS = [
    "Create a complete inventory of detected drawing differences",
    "Classify each difference as Intended, Unintended, or Uncertain",
    "Prioritize safety-critical issues",
    "Prioritize grading/drainage inconsistencies",
    "Prioritize utility conflicts",
    "Clearly identify low-confidence findings",
    "Explain ambiguous markup interpretations",
    "Produce structured review report",
]


def get_checklist_text(sheet_type: str) -> str:
    """Return formatted checklist text for a given sheet type, used in prompts."""
    lines = ["=== GLOBAL REVIEW REQUIREMENTS (apply to ALL drawings) ===\n"]
    for item in GLOBAL_CHECKS:
        lines.append(f"- {item}")

    if sheet_type in SHEET_CHECKLISTS:
        section = SHEET_CHECKLISTS[sheet_type]
        lines.append(f"\n=== {section['label'].upper()} – REVIEW ITEMS ===\n")
        for i, item in enumerate(section["review_items"], 1):
            lines.append(f"{i}. {item}")
        lines.append(f"\n=== {section['label'].upper()} – ADDITIONAL CHECKS ===\n")
        for item in section["additional_checks"]:
            lines.append(f"- {item}")

    lines.append("\n=== TITLE BLOCK (applies to all sheets) ===\n")
    tb = SHEET_CHECKLISTS["title_block"]
    for i, item in enumerate(tb["review_items"], 1):
        lines.append(f"{i}. {item}")
    for item in tb["additional_checks"]:
        lines.append(f"- {item}")

    return "\n".join(lines)


def classify_sheet_type(filename: str) -> str:
    """Attempt to infer sheet type from filename (lower-cased)."""
    name = filename.lower().replace(" ", "").replace("_", "").replace("-", "")
    for sheet_key, meta in SHEET_CHECKLISTS.items():
        for code in meta.get("sheet_codes", []):
            if code in name:
                return sheet_key
    if "cover" in name:
        return "cover_page"
    return "unknown"

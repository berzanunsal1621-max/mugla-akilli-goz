"""Claude Vision road condition assessment."""

import base64
import json
import random
import re
import time


VISION_PROMPT = """You are an urban infrastructure and road condition assessment expert analysing dashcam footage from Mugla, Turkey.

Analyse this road image comprehensively. Assess road surface condition, traffic infrastructure, urban compliance, and human activity. Respond ONLY with valid JSON, no markdown, no backticks, no explanation:

{"surface_type":"paved_asphalt or paved_concrete or cobblestone or gravel or earth or mixed or under_construction",
"condition_class":"good or fair or poor or bad",
"iri_estimate":4.5,
"distress_types":["list","of","visible","issues"],
"distress_severity":"none or low or moderate or high or severe",
"roadside_environment":"urban or peri_urban or rural or coastal",
"notes":"One sentence observation max 25 words",

"lane_markings":{"center_line":"visible or faded or missing","edge_line":"visible or faded or missing","crosswalk":"visible or faded or missing or not_applicable","lane_count":2,"marking_condition":"good or fair or poor or none"},

"traffic_signs":{"signs_visible":["list_of_signs_seen"],"signs_condition":"good or damaged or missing","traffic_light":"working or damaged or none","speed_limit_posted":0},

"sidewalk_analysis":{"sidewalk_exists":true,"sidewalk_condition":"good or fair or poor or none","sidewalk_width":"adequate or narrow or none","sidewalk_encroachment":"none or partial or severe","encroachment_type":["parked_vehicles","vendor_stalls","construction_debris","vegetation","none"],"curb_ramp_accessible":false},

"bicycle_infrastructure":{"bike_lane":"dedicated or shared or none","bike_lane_condition":"good or fair or poor or none","cyclists_observed":"many or some or few or none","bike_parking":"visible or none"},

"lighting_and_safety":{"street_lights":"present or few or none","light_condition":"working or damaged or off","guardrails":"present or none","reflectors":"present or faded or none"},

"activity_profile":{"land_use":"commercial or residential or agricultural or institutional or industrial or mixed or tourism or open","activity_level":"high or moderate or low or none","people_observed":{"pedestrians":"many or some or few or none","school_children":false,"vendors_roadside":false,"elderly_or_disabled":false},"vehicles_observed":{"motorcycles":"many or some or few or none","bicycles":"many or some or few or none","minibus":"many or some or few or none","cars":"many or some or few or none","trucks":"many or some or few or none","tourist_vehicles":"few or none"},"facilities_visible":["shops","school","mosque","hospital","fuel_station","hotel","restaurant","none"],"nmt_infrastructure":{"footpath":"good or poor or none","shoulder_usable":false,"pedestrians_on_carriageway":false}}}

Valid distress_types: pothole, cracking, rutting, edge_break, patching, raveling, corrugation, erosion, manhole_damage, drainage_issue, surface_water, none
IRI ranges: good paved 2-4, fair paved 4-6, poor paved 6-10, good gravel 6-8, fair gravel 8-12, poor gravel 12-16, bad any 16+

Infrastructure assessment guidance:
- lane_markings: Are road lane markings (center line, edge lines, crosswalks) clearly painted and visible, or faded/missing? How many lanes does the road have?
- traffic_signs: List specific signs you see (stop, yield, speed_limit, no_parking, school_zone, direction, warning). Are they in good condition or damaged/fallen?
- sidewalk_analysis: Does a sidewalk/pavement exist for pedestrians? Is it blocked by parked cars, vendor stalls, construction materials, or overgrown plants? Is there a curb ramp for wheelchair/stroller access?
- bicycle_infrastructure: Is there a dedicated bike lane, shared lane markings, or no cycling infrastructure? Are any cyclists visible?
- lighting_and_safety: Are there street lights along the road? Are guardrails or reflective markers present where needed?
- activity_profile: What is the dominant land use? In Mugla/Turkey context, look for tourism areas, coastal zones, university districts. Note vehicles typical for Turkey (motorcycles instead of boda-bodas)."""

DEFAULT_ASSESSMENT = {
    "surface_type": "unknown",
    "condition_class": "fair",
    "iri_estimate": 8.0,
    "distress_types": ["unknown"],
    "distress_severity": "moderate",
    "roadside_environment": "peri_urban",
    "notes": "Assessment could not be completed",
    "lane_markings": {"center_line": "unknown", "edge_line": "unknown", "crosswalk": "unknown", "lane_count": 2, "marking_condition": "unknown"},
    "traffic_signs": {"signs_visible": ["none"], "signs_condition": "unknown", "traffic_light": "none", "speed_limit_posted": 0},
    "sidewalk_analysis": {"sidewalk_exists": False, "sidewalk_condition": "none", "sidewalk_width": "none", "sidewalk_encroachment": "none", "encroachment_type": ["none"], "curb_ramp_accessible": False},
    "bicycle_infrastructure": {"bike_lane": "none", "bike_lane_condition": "none", "cyclists_observed": "none", "bike_parking": "none"},
    "lighting_and_safety": {"street_lights": "none", "light_condition": "unknown", "guardrails": "none", "reflectors": "none"},
    "activity_profile": {
        "land_use": "unknown",
        "activity_level": "unknown",
        "people_observed": {"pedestrians": "none", "school_children": False, "vendors_roadside": False, "elderly_or_disabled": False},
        "vehicles_observed": {"motorcycles": "none", "bicycles": "none", "minibus": "none", "cars": "none", "trucks": "none", "tourist_vehicles": "none"},
        "facilities_visible": ["none"],
        "nmt_infrastructure": {"footpath": "none", "shoulder_usable": False, "pedestrians_on_carriageway": False},
    },
}


def assess_frame(image_base64: str, anthropic_client=None, model: str = "gemini-flash-latest") -> dict:
    """Send one frame to Google Gemini Vision, get condition assessment."""
    import google.generativeai as genai
    import os
    
    # Try to configure API if not already done
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
        
    for attempt in range(2):
        try:
            gemini_model = genai.GenerativeModel(model)
            
            # Prepare image for Gemini
            image_bytes = base64.b64decode(image_base64)
            image_parts = [
                {"mime_type": "image/jpeg", "data": image_bytes}
            ]
            
            response = gemini_model.generate_content([VISION_PROMPT, image_parts[0]])
            text = response.text.strip()
            
            # Strip markdown code blocks if present
            text = re.sub(r'^```(?:json)?\s*', '', text)
            text = re.sub(r'\s*```$', '', text)
            result = json.loads(text)
            
            # Ensure activity_profile has safe defaults
            result.setdefault("activity_profile", DEFAULT_ASSESSMENT["activity_profile"])
            return result
        except json.JSONDecodeError:
            if attempt == 0:
                continue
            return dict(DEFAULT_ASSESSMENT)
        except Exception as e:
            if attempt == 0:
                continue
            print(f"  Vision API error: {e}")
            return dict(DEFAULT_ASSESSMENT)


_MOCK_COUNTER = 0

# Deterministic cycling sequences for reproducible testing
_MOCK_CONDITIONS = ["good", "good", "fair", "fair", "poor", "good", "good", "fair", "poor", "bad"]
_MOCK_IRI_RANGES = {"good": (3, 5), "fair": (6, 9), "poor": (10, 14), "bad": (15, 20)}
_MOCK_SURFACES = ["paved_asphalt", "paved_asphalt", "gravel", "earth"]
_MOCK_NOTES = [
    "Tarmac in fair condition with edge erosion",
    "Paved surface with patching and minor cracks",
    "Gravel road with corrugation visible",
    "Laterite surface with moderate potholing",
    "Road under active construction with earthworks",
    "Earth road with deep ruts after rain",
]


def assess_frame_mock(image_base64: str) -> dict:
    """Return deterministic cycling assessment for testing without API."""
    global _MOCK_COUNTER
    idx = _MOCK_COUNTER
    _MOCK_COUNTER += 1

    condition = _MOCK_CONDITIONS[idx % len(_MOCK_CONDITIONS)]
    surface = _MOCK_SURFACES[idx % len(_MOCK_SURFACES)]
    lo, hi = _MOCK_IRI_RANGES[condition]
    # Deterministic IRI within range
    iri = round(lo + (hi - lo) * ((idx % 7) / 6), 1)

    distress_pool = ["pothole", "cracking", "rutting", "edge_break", "patching", "raveling", "corrugation", "erosion"]
    n_distress = idx % 3
    distress = distress_pool[idx % len(distress_pool): idx % len(distress_pool) + n_distress] or ["none"]

    severity_cycle = ["none", "low", "moderate", "high", "severe"]
    env_cycle = ["urban", "peri_urban", "rural"]

    # Mock activity profile — cycling through realistic Mugla scenarios
    land_use_cycle = ["trading_centre", "residential", "agricultural", "mixed", "residential", "trading_centre"]
    activity_cycle = ["high", "moderate", "low", "moderate", "high", "low"]
    ped_cycle = ["many", "some", "few", "none", "some", "many"]
    boda_cycle = ["many", "some", "few", "many", "some", "few"]
    footpath_cycle = ["none", "poor", "none", "good", "poor", "none"]
    facilities_cycle = [
        ["shops", "market_stalls"],
        ["none"],
        ["none"],
        ["school", "church"],
        ["shops"],
        ["health_facility", "shops"],
    ]

    activity_profile = {
        "land_use": land_use_cycle[idx % len(land_use_cycle)],
        "activity_level": activity_cycle[idx % len(activity_cycle)],
        "people_observed": {
            "pedestrians": ped_cycle[idx % len(ped_cycle)],
            "school_children": idx % 5 == 3,
            "vendors_roadside": idx % 3 == 0,
            "people_carrying_loads": idx % 4 == 1,
        },
        "vehicles_observed": {
            "boda_bodas": boda_cycle[idx % len(boda_cycle)],
            "bicycles": ped_cycle[(idx + 2) % len(ped_cycle)],
            "minibus_taxi": "some" if idx % 3 == 0 else "few",
            "cars": "some" if idx % 2 == 0 else "few",
            "trucks": "few" if idx % 4 != 0 else "some",
        },
        "facilities_visible": facilities_cycle[idx % len(facilities_cycle)],
        "nmt_infrastructure": {
            "footpath": footpath_cycle[idx % len(footpath_cycle)],
            "shoulder_usable": idx % 3 == 2,
            "pedestrians_on_carriageway": footpath_cycle[idx % len(footpath_cycle)] == "none",
        },
    }

    return {
        "surface_type": surface,
        "condition_class": condition,
        "iri_estimate": iri,
        "distress_types": distress,
        "distress_severity": severity_cycle[idx % len(severity_cycle)],
        "roadside_environment": env_cycle[idx % len(env_cycle)],
        "notes": _MOCK_NOTES[idx % len(_MOCK_NOTES)],
        "activity_profile": activity_profile,
    }


def assess_road(
    frames_with_gps: list[dict],
    anthropic_client=None,
    max_frames: int = None,
    delay: float = 1.0,
    use_mock: bool = False,
    model: str = "gemini-flash-latest",
) -> dict:
    """Assess all (or sampled) frames. Returns results dict with frames and summary."""
    frames = list(frames_with_gps)

    # Sample evenly if max_frames is set
    if max_frames and len(frames) > max_frames:
        step = len(frames) / max_frames
        indices = [int(i * step) for i in range(max_frames)]
        frames = [frames[i] for i in indices]

    total = len(frames)
    for i, frame in enumerate(frames):
        if use_mock:
            assessment = assess_frame_mock(frame["image_base64"])
        else:
            assessment = assess_frame(frame["image_base64"], anthropic_client, model=model)
            if i < total - 1:
                time.sleep(delay)

        frame["assessment"] = assessment
        cond = assessment["condition_class"]
        iri = assessment["iri_estimate"]
        print(f"    Assessing frame {i + 1}/{total}... [{cond}, IRI ~{iri}]")

    # Build summary
    conditions = [f["assessment"]["condition_class"] for f in frames]
    iris = [f["assessment"]["iri_estimate"] for f in frames]
    surfaces = [f["assessment"]["surface_type"] for f in frames]
    all_distress = set()
    for f in frames:
        for d in f["assessment"]["distress_types"]:
            if d != "none":
                all_distress.add(d)

    from collections import Counter
    condition_counts = dict(Counter(conditions))
    surface_counts = Counter(surfaces)

    summary = {
        "total_frames_assessed": total,
        "condition_distribution": condition_counts,
        "average_iri": round(sum(iris) / len(iris), 1) if iris else 0,
        "dominant_surface": surface_counts.most_common(1)[0][0] if surface_counts else "unknown",
        "dominant_condition": Counter(conditions).most_common(1)[0][0] if conditions else "unknown",
        "distress_types_found": sorted(all_distress),
    }

    return {"frames": frames, "summary": summary}

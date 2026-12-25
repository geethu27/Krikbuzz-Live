"""Cricket match rosters, scoring rules, and realistic delivery generator for all 8 Indian T20 teams."""

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

DEMO_MATCH_ID = "demo"
TEAM_A = "Mumbai Strikers"
TEAM_B = "Bengaluru Royals"
MAX_OVERS = 20

TOURNAMENT_MATCHUPS: List[Tuple[str, str]] = [
    ("Mumbai Strikers", "Bengaluru Royals"),
    ("Chennai Kings", "Kolkata Knights"),
    ("Hyderabad Sunrisers", "Rajasthan Royals"),
    ("Delhi Capitals", "Gujarat Titans"),
    ("Mumbai Strikers", "Chennai Kings"),
    ("Bengaluru Royals", "Kolkata Knights"),
    ("Hyderabad Sunrisers", "Delhi Capitals"),
    ("Rajasthan Royals", "Gujarat Titans"),
]

TEAM_NAME_TO_ID: Dict[str, str] = {
    "Mumbai Strikers": "mumbai-strikers",
    "Bengaluru Royals": "bengaluru-royals",
    "Chennai Kings": "chennai-kings",
    "Kolkata Knights": "kolkata-knights",
    "Hyderabad Sunrisers": "hyderabad-sunrisers",
    "Rajasthan Royals": "rajasthan-royals",
    "Delhi Capitals": "delhi-capitals",
    "Gujarat Titans": "gujarat-titans",
}

TEAM_ROSTERS: Dict[str, Dict[str, List[str]]] = {
    "Mumbai Strikers": {
        "batters": [
            "Rohit Sharma", "Ishan Kishan", "Suryakumar Yadav", "Tilak Varma",
            "Hardik Pandya", "Tim David", "Nehal Wadhera", "Gerald Coetzee",
            "Piyush Chawla", "Jasprit Bumrah", "Akash Madhwal",
        ],
        "bowlers": ["Jasprit Bumrah", "Hardik Pandya", "Gerald Coetzee", "Piyush Chawla", "Akash Madhwal"],
    },
    "Bengaluru Royals": {
        "batters": [
            "Virat Kohli", "Devdutt Padikkal", "Rajat Patidar", "Phil Salt",
            "Jitesh Sharma", "Krunal Pandya", "Tim Southee", "Bhuvneshwar Kumar",
            "Yash Dayal", "Mohammed Siraj", "Suyash Sharma",
        ],
        "bowlers": ["Mohammed Siraj", "Bhuvneshwar Kumar", "Krunal Pandya", "Yash Dayal", "Suyash Sharma"],
    },
    "Chennai Kings": {
        "batters": [
            "Ruturaj Gaikwad", "Devon Conway", "Ajinkya Rahane", "Shivam Dube",
            "Ravindra Jadeja", "MS Dhoni", "Sam Curran", "Shardul Thakur",
            "Deepak Chahar", "Maheesh Theekshana", "Matheesha Pathirana",
        ],
        "bowlers": ["Deepak Chahar", "Matheesha Pathirana", "Ravindra Jadeja", "Maheesh Theekshana", "Shardul Thakur"],
    },
    "Kolkata Knights": {
        "batters": [
            "Sunil Narine", "Rahmanullah Gurbaz", "Venkatesh Iyer", "Shreyas Iyer",
            "Rinku Singh", "Andre Russell", "Ramandeep Singh", "Harshit Rana",
            "Varun Chakravarthy", "Vaibhav Arora", "Chetan Sakariya",
        ],
        "bowlers": ["Sunil Narine", "Varun Chakravarthy", "Andre Russell", "Harshit Rana", "Vaibhav Arora"],
    },
    "Hyderabad Sunrisers": {
        "batters": [
            "Travis Head", "Abhishek Sharma", "Ishan Kishan", "Nitish Kumar Reddy",
            "Heinrich Klaasen", "Abdul Samad", "Pat Cummins", "Harshal Patel",
            "Rahul Chahar", "Mohammed Shami", "T Natarajan",
        ],
        "bowlers": ["Pat Cummins", "T Natarajan", "Harshal Patel", "Abhishek Sharma", "Rahul Chahar"],
    },
    "Rajasthan Royals": {
        "batters": [
            "Yashasvi Jaiswal", "Sanju Samson", "Riyan Parag", "Nitish Rana",
            "Shimron Hetmyer", "Dhruv Jurel", "Ravichandran Ashwin", "Jofra Archer",
            "Trent Boult", "Sandeep Sharma", "Yuzvendra Chahal",
        ],
        "bowlers": ["Trent Boult", "Jofra Archer", "Yuzvendra Chahal", "Ravichandran Ashwin", "Sandeep Sharma"],
    },
    "Delhi Capitals": {
        "batters": [
            "KL Rahul", "Jake Fraser-McGurk", "Abishek Porel", "Rishabh Pant",
            "Tristan Stubbs", "Axar Patel", "Ashutosh Sharma", "Mitchell Starc",
            "Kuldeep Yadav", "Mukesh Kumar", "Khaleel Ahmed",
        ],
        "bowlers": ["Mitchell Starc", "Kuldeep Yadav", "Axar Patel", "Mukesh Kumar", "Khaleel Ahmed"],
    },
    "Gujarat Titans": {
        "batters": [
            "Shubman Gill", "Sai Sudharsan", "Jos Buttler", "Sherfane Rutherford",
            "Shahrukh Khan", "Rahul Tewatia", "Rashid Khan", "Washington Sundar",
            "Kagiso Rabada", "Mohammed Shami", "Prasidh Krishna",
        ],
        "bowlers": ["Rashid Khan", "Mohammed Shami", "Kagiso Rabada", "Prasidh Krishna", "Washington Sundar"],
    },
}

# Backwards-compatible aliases
TEAM_A_BATTERS: List[str] = TEAM_ROSTERS[TEAM_A]["batters"]
TEAM_B_BATTERS: List[str] = TEAM_ROSTERS[TEAM_B]["batters"]
TEAM_A_BOWLERS: List[str] = TEAM_ROSTERS[TEAM_A]["bowlers"]
TEAM_B_BOWLERS: List[str] = TEAM_ROSTERS[TEAM_B]["bowlers"]


@dataclass
class DeliveryOutcome:
    """Outcome of a single simulated cricket delivery."""

    batter_runs: int
    extras: int
    extra_type: Optional[str]
    total_runs: int
    is_wicket: bool
    is_legal: bool


def generate_realistic_delivery(rng: Optional[random.Random] = None) -> DeliveryOutcome:
    """Sample a realistic T20 cricket delivery outcome."""
    r = rng or random
    outcomes: List[Tuple[str, float]] = [
        ("dot", 0.32),
        ("single", 0.31),
        ("double", 0.10),
        ("triple", 0.02),
        ("four", 0.10),
        ("six", 0.05),
        ("wide", 0.04),
        ("noball", 0.02),
        ("wicket", 0.04),
    ]
    labels = [o[0] for o in outcomes]
    weights = [o[1] for o in outcomes]
    choice = r.choices(labels, weights=weights, k=1)[0]

    if choice == "dot":
        return DeliveryOutcome(0, 0, None, 0, False, True)
    if choice == "single":
        return DeliveryOutcome(1, 0, None, 1, False, True)
    if choice == "double":
        return DeliveryOutcome(2, 0, None, 2, False, True)
    if choice == "triple":
        return DeliveryOutcome(3, 0, None, 3, False, True)
    if choice == "four":
        return DeliveryOutcome(4, 0, None, 4, False, True)
    if choice == "six":
        return DeliveryOutcome(6, 0, None, 6, False, True)
    if choice == "wide":
        return DeliveryOutcome(0, 1, "wide", 1, False, False)
    if choice == "noball":
        batter_runs = r.choices([0, 1, 2, 4, 6], weights=[0.35, 0.30, 0.10, 0.15, 0.10], k=1)[0]
        return DeliveryOutcome(batter_runs, 1, "noball", 1 + batter_runs, False, False)
    # wicket
    return DeliveryOutcome(0, 0, None, 0, True, True)

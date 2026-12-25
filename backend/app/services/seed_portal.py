"""Idempotent portal seeding for 8 Indian T20 teams, players, schedules, archives, and gallery."""

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.archived_match import ArchivedMatch
from app.models.gallery_image import GalleryImage
from app.models.player import Player
from app.models.schedule import Schedule
from app.models.team import Team

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parents[3]
IMAGES_DIR = ROOT_DIR / "frontend" / "public" / "images"

TEAMS_DATA: List[Dict[str, Any]] = [
    {
        "id": "mumbai-strikers",
        "name": "Mumbai Strikers",
        "short_name": "MS",
        "country": "Mumbai, India",
        "colors": ("#1d4ed8", "#f59e0b", "#ffffff", "#0f172a"),
        "description": "Five-time Indian T20 champions based at Wankhede Stadium, renowned for explosive batting and lethal death bowling.",
    },
    {
        "id": "bengaluru-royals",
        "name": "Bengaluru Royals",
        "short_name": "BR",
        "country": "Bengaluru, India",
        "colors": ("#b91c1c", "#facc15", "#ffffff", "#111827"),
        "description": "High-octane franchise calling M. Chinnaswamy Stadium home, celebrated for fearless top-order strokeplay and passionate fans.",
    },
    {
        "id": "chennai-kings",
        "name": "Chennai Kings",
        "short_name": "CK",
        "country": "Chennai, India",
        "colors": ("#ca8a04", "#1d4ed8", "#fef08a", "#0f172a"),
        "description": "Iconic Chepauk powerhouse known for tactical composure, spin mastery, and consistent playoff appearances.",
    },
    {
        "id": "kolkata-knights",
        "name": "Kolkata Knights",
        "short_name": "KK",
        "country": "Kolkata, India",
        "colors": ("#581c87", "#facc15", "#e9d5ff", "#0f172a"),
        "description": "Eden Gardens champions famous for mystery spin, power-hitting finishers, and electric night matches.",
    },
    {
        "id": "hyderabad-sunrisers",
        "name": "Hyderabad Sunrisers",
        "short_name": "HS",
        "country": "Hyderabad, India",
        "colors": ("#ea580c", "#111827", "#fed7aa", "#0f172a"),
        "description": "Uppal Stadium heavyweights blending ultra-aggressive powerplay batting with disciplined pace bowling.",
    },
    {
        "id": "rajasthan-royals",
        "name": "Rajasthan Royals",
        "short_name": "RR",
        "country": "Jaipur, India",
        "colors": ("#db2777", "#1e3a8a", "#fbcfe8", "#0f172a"),
        "description": "Inaugural Indian T20 champions from Sawai Mansingh Stadium, famed for nurturing young Indian batting talent.",
    },
    {
        "id": "delhi-capitals",
        "name": "Delhi Capitals",
        "short_name": "DC",
        "country": "New Delhi, India",
        "colors": ("#2563eb", "#dc2626", "#bfdbfe", "#0f172a"),
        "description": "Arun Jaitley Stadium contenders powered by dynamic Indian wicketkeeper-batters and world-class wrist spin.",
    },
    {
        "id": "gujarat-titans",
        "name": "Gujarat Titans",
        "short_name": "GT",
        "country": "Ahmedabad, India",
        "colors": ("#0f766e", "#facc15", "#99f6e4", "#0f172a"),
        "description": "Narendra Modi Stadium champions built around clinical pace, wrist-spin control, and calm run chases.",
    },
]

PLAYERS_DATA: List[Dict[str, Any]] = [
    # Mumbai Strikers
    {"id": "rohit-sharma", "team_id": "mumbai-strikers", "name": "Rohit Sharma", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Veteran Mumbai opener and five-time T20 title-winning leader."},
    {"id": "suryakumar-yadav", "team_id": "mumbai-strikers", "name": "Suryakumar Yadav", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "360-degree middle-order batter famous for innovative T20 strokeplay."},
    {"id": "tilak-varma", "team_id": "mumbai-strikers", "name": "Tilak Varma", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Composed left-handed middle-order anchor and clean striker of spin."},
    {"id": "ishan-kishan", "team_id": "mumbai-strikers", "name": "Ishan Kishan", "role": "Wicketkeeper", "batting_style": "Left-hand bat", "bowling_style": None, "country": "India", "bio": "Explosive left-handed wicketkeeper-opener who dominates powerplays."},
    {"id": "hardik-pandya", "team_id": "mumbai-strikers", "name": "Hardik Pandya", "role": "All-rounder", "batting_style": "Right-hand bat", "bowling_style": "Right-arm fast-medium", "country": "India", "bio": "Dynamic pace-bowling all-rounder and Mumbai skipper."},
    {"id": "jasprit-bumrah", "team_id": "mumbai-strikers", "name": "Jasprit Bumrah", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm fast", "country": "India", "bio": "Premier Indian fast bowler renowned for pinpoint yorkers at the death."},
    # Bengaluru Royals
    {"id": "virat-kohli", "team_id": "bengaluru-royals", "name": "Virat Kohli", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "All-time leading Indian T20 league run-scorer and Bengaluru batting icon."},
    {"id": "rajat-patidar", "team_id": "bengaluru-royals", "name": "Rajat Patidar", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Aggressive middle-order batter who attacks spin effortlessly."},
    {"id": "devdutt-padikkal", "team_id": "bengaluru-royals", "name": "Devdutt Padikkal", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": None, "country": "India", "bio": "Tall left-handed top-order batter with fluent timing."},
    {"id": "jitesh-sharma", "team_id": "bengaluru-royals", "name": "Jitesh Sharma", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": None, "country": "India", "bio": "Fearless finisher and sharp wicketkeeper in the death overs."},
    {"id": "krunal-pandya", "team_id": "bengaluru-royals", "name": "Krunal Pandya", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Slow left-arm orthodox", "country": "India", "bio": "Economical left-arm spinner and handy middle-order batter."},
    {"id": "mohammed-siraj", "team_id": "bengaluru-royals", "name": "Mohammed Siraj", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm fast", "country": "India", "bio": "Swinging new-ball pace bowler and energetic fielder."},
    # Chennai Kings
    {"id": "ruturaj-gaikwad", "team_id": "chennai-kings", "name": "Ruturaj Gaikwad", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Classical Chennai captain and Orange Cap winner known for effortless timing."},
    {"id": "shivam-dube", "team_id": "chennai-kings", "name": "Shivam Dube", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "Power-hitting left-hander who clears boundaries against spin at will."},
    {"id": "ajinkya-rahane", "team_id": "chennai-kings", "name": "Ajinkya Rahane", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "Experienced top-order batter with crisp strokeplay in the powerplay."},
    {"id": "ms-dhoni", "team_id": "chennai-kings", "name": "MS Dhoni", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "Legendary finisher, wicketkeeper, and five-time Chennai champion."},
    {"id": "ravindra-jadeja", "team_id": "chennai-kings", "name": "Ravindra Jadeja", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Slow left-arm orthodox", "country": "India", "bio": "Elite all-rounder delivering tight overs, late-order runs, and electric fielding."},
    {"id": "deepak-chahar", "team_id": "chennai-kings", "name": "Deepak Chahar", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium-fast", "country": "India", "bio": "Powerplay swing specialist capable of early breakthroughs."},
    # Kolkata Knights
    {"id": "rinku-singh", "team_id": "kolkata-knights", "name": "Rinku Singh", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Clutch left-handed finisher famous for last-over chases."},
    {"id": "shreyas-iyer", "team_id": "kolkata-knights", "name": "Shreyas Iyer", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Title-winning skipper and commanding middle-order batter."},
    {"id": "venkatesh-iyer", "team_id": "kolkata-knights", "name": "Venkatesh Iyer", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Right-arm medium", "country": "India", "bio": "Tall left-handed batter and versatile seam-bowling option."},
    {"id": "rahmanullah-gurbaz", "team_id": "kolkata-knights", "name": "Rahmanullah Gurbaz", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": None, "country": "Afghanistan", "bio": "Aggressive opening wicketkeeper-batter who attacks from ball one."},
    {"id": "sunil-narine", "team_id": "kolkata-knights", "name": "Sunil Narine", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Right-arm offbreak", "country": "West Indies", "bio": "Mystery spinner and explosive powerplay opener."},
    {"id": "varun-chakravarthy", "team_id": "kolkata-knights", "name": "Varun Chakravarthy", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Wicket-taking mystery spinner thriving in the middle overs."},
    # Hyderabad Sunrisers
    {"id": "abhishek-sharma", "team_id": "hyderabad-sunrisers", "name": "Abhishek Sharma", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Slow left-arm orthodox", "country": "India", "bio": "Fearless left-handed opener with one of the highest powerplay strike rates."},
    {"id": "travis-head", "team_id": "hyderabad-sunrisers", "name": "Travis Head", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": "Right-arm offbreak", "country": "Australia", "bio": "Explosive left-handed opener setting blistering early totals."},
    {"id": "nitish-reddy", "team_id": "hyderabad-sunrisers", "name": "Nitish Kumar Reddy", "role": "All-rounder", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium-fast", "country": "India", "bio": "Emerging Indian pace-bowling all-rounder with clean ball-striking."},
    {"id": "heinrich-klaasen", "team_id": "hyderabad-sunrisers", "name": "Heinrich Klaasen", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "South Africa", "bio": "Destructive middle-order wicketkeeper-batter against spin and pace."},
    {"id": "pat-cummins", "team_id": "hyderabad-sunrisers", "name": "Pat Cummins", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm fast", "country": "Australia", "bio": "Hyderabad captain and tactically sharp fast bowler."},
    {"id": "bhuvneshwar-kumar", "team_id": "hyderabad-sunrisers", "name": "Bhuvneshwar Kumar", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm medium-fast", "country": "India", "bio": "Two-time Purple Cap winner famed for new-ball swing and death yorkers."},
    # Rajasthan Royals
    {"id": "yashasvi-jaiswal", "team_id": "rajasthan-royals", "name": "Yashasvi Jaiswal", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Aggressive young Indian opener with multiple T20 centuries."},
    {"id": "riyan-parag", "team_id": "rajasthan-royals", "name": "Riyan Parag", "role": "All-rounder", "batting_style": "Right-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Middle-order power-hitter and handy spin bowler."},
    {"id": "shimron-hetmyer", "team_id": "rajasthan-royals", "name": "Shimron Hetmyer", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": None, "country": "West Indies", "bio": "Left-handed finisher specializing in death-overs six-hitting."},
    {"id": "sanju-samson", "team_id": "rajasthan-royals", "name": "Sanju Samson", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": None, "country": "India", "bio": "Rajasthan captain and fluent wicketkeeper-batter."},
    {"id": "ravichandran-ashwin", "team_id": "rajasthan-royals", "name": "Ravichandran Ashwin", "role": "All-rounder", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Master tactician with variations across every phase of T20 cricket."},
    {"id": "yuzvendra-chahal", "team_id": "rajasthan-royals", "name": "Yuzvendra Chahal", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "All-time leading wicket-taker in Indian T20 league history."},
    # Delhi Capitals
    {"id": "kl-rahul", "team_id": "delhi-capitals", "name": "KL Rahul", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": None, "country": "India", "bio": "Classy top-order wicketkeeper-batter and consistent run machine."},
    {"id": "rishabh-pant", "team_id": "delhi-capitals", "name": "Rishabh Pant", "role": "Wicketkeeper", "batting_style": "Left-hand bat", "bowling_style": None, "country": "India", "bio": "Explosive left-handed wicketkeeper-batter known for one-handed sixes."},
    {"id": "tristan-stubbs", "team_id": "delhi-capitals", "name": "Tristan Stubbs", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "South Africa", "bio": "Hard-hitting middle-order finisher with a 180+ strike rate."},
    {"id": "axar-patel", "team_id": "delhi-capitals", "name": "Axar Patel", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Slow left-arm orthodox", "country": "India", "bio": "Accurate left-arm spinner and dependable middle-order hitter."},
    {"id": "kuldeep-yadav", "team_id": "delhi-capitals", "name": "Kuldeep Yadav", "role": "Bowler", "batting_style": "Left-hand bat", "bowling_style": "Left-arm wrist-spin", "country": "India", "bio": "Attacking left-arm wrist-spinner who breaks middle-order partnerships."},
    {"id": "mitchell-starc", "team_id": "delhi-capitals", "name": "Mitchell Starc", "role": "Bowler", "batting_style": "Left-hand bat", "bowling_style": "Left-arm fast", "country": "Australia", "bio": "Express left-arm pacer delivering lethal inswinging yorkers."},
    # Gujarat Titans
    {"id": "shubman-gill", "team_id": "gujarat-titans", "name": "Shubman Gill", "role": "Batsman", "batting_style": "Right-hand bat", "bowling_style": "Right-arm offbreak", "country": "India", "bio": "Gujarat captain and Orange Cap winner with classical strokeplay."},
    {"id": "sai-sudharsan", "team_id": "gujarat-titans", "name": "Sai Sudharsan", "role": "Batsman", "batting_style": "Left-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Consistent left-handed top-order anchor with high-average runs."},
    {"id": "jos-buttler", "team_id": "gujarat-titans", "name": "Jos Buttler", "role": "Wicketkeeper", "batting_style": "Right-hand bat", "bowling_style": None, "country": "England", "bio": "Destructive opening wicketkeeper-batter with multiple T20 hundreds."},
    {"id": "rahul-tewatia", "team_id": "gujarat-titans", "name": "Rahul Tewatia", "role": "All-rounder", "batting_style": "Left-hand bat", "bowling_style": "Right-arm legbreak", "country": "India", "bio": "Ice-cool finisher famous for turning tight chases in the final over."},
    {"id": "rashid-khan", "team_id": "gujarat-titans", "name": "Rashid Khan", "role": "All-rounder", "batting_style": "Right-hand bat", "bowling_style": "Right-arm legbreak", "country": "Afghanistan", "bio": "World-class T20 leg-spinner and lower-order six-hitter."},
    {"id": "mohammed-shami", "team_id": "gujarat-titans", "name": "Mohammed Shami", "role": "Bowler", "batting_style": "Right-hand bat", "bowling_style": "Right-arm fast", "country": "India", "bio": "Purple Cap-winning seam bowler with razor-sharp seam position."},
]


def _ensure_local_svg_assets() -> None:
    """Create crisp local SVG assets for teams, players, gallery, and fallback."""
    for sub in ("teams", "players", "gallery"):
        (IMAGES_DIR / sub).mkdir(parents=True, exist_ok=True)

    fallback_path = IMAGES_DIR / "fallback-cricket.svg"
    if not fallback_path.exists():
        fallback_path.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0%" stop-color="#0f172a"/><stop offset="100%" stop-color="#064e3b"/>'
            '</linearGradient></defs><rect width="400" height="240" fill="url(#g)"/>'
            '<circle cx="200" cy="105" r="36" fill="#10b981" opacity="0.2"/>'
            '<path d="M184 140V80M200 140V75M216 140V80M180 80h40" stroke="#34d399" stroke-width="4" stroke-linecap="round"/>'
            '<text x="200" y="185" text-anchor="middle" fill="#94a3b8" font-family="system-ui,sans-serif" font-size="14" font-weight="700">KRIKBUZZ LIVE</text></svg>',
            encoding="utf-8",
        )

    team_color_map = {}
    for t in TEAMS_DATA:
        c1, c2, c3, bg = t["colors"]
        team_color_map[t["id"]] = (c1, c2, c3, t["short_name"])
        team_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160">'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{bg}"/>'
            f'</linearGradient></defs>'
            f'<rect width="160" height="160" rx="28" fill="url(#bg)"/>'
            f'<rect x="12" y="12" width="136" height="136" rx="22" fill="none" stroke="{c2}" stroke-width="3" opacity="0.85"/>'
            f'<circle cx="80" cy="58" r="26" fill="{c2}" opacity="0.2"/>'
            f'<path d="M64 74V44M80 74V38M96 74V44M60 44h40" stroke="{c3}" stroke-width="3.5" stroke-linecap="round"/>'
            f'<text x="80" y="120" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="28" font-weight="800" letter-spacing="2">{t["short_name"]}</text>'
            f'</svg>'
        )
        (IMAGES_DIR / "teams" / f'{t["id"]}.svg').write_text(team_svg, encoding="utf-8")

    for p in PLAYERS_DATA:
        c1, c2, _c3, short = team_color_map[p["team_id"]]
        initials = "".join(part[0].upper() for part in p["name"].split()[:2])
        player_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 220">'
            f'<defs><linearGradient id="pg" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="#0b1120"/>'
            f'</linearGradient></defs>'
            f'<rect width="200" height="220" rx="20" fill="url(#pg)"/>'
            f'<circle cx="100" cy="78" r="34" fill="#e2e8f0" opacity="0.16"/>'
            f'<path d="M48 188c6-34 28-50 52-50s46 16 52 50" fill="{c2}" opacity="0.32"/>'
            f'<text x="100" y="90" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="28" font-weight="800">{initials}</text>'
            f'<rect x="58" y="170" width="84" height="24" rx="12" fill="#0f172a" opacity="0.85"/>'
            f'<text x="100" y="186" text-anchor="middle" fill="#34d399" font-family="system-ui,sans-serif" font-size="11" font-weight="700">{short} &bull; {p["role"].upper()[:3]}</text>'
            f'</svg>'
        )
        (IMAGES_DIR / "players" / f'{p["id"]}.svg').write_text(player_svg, encoding="utf-8")

    gallery_specs = [
        ("express-yorker", "#7f1d1d", "#0f172a", "#f87171", "PACE & SWING", "Bowling Moments"),
        ("mumbai-huddle", "#1d4ed8", "#1e293b", "#f59e0b", "MUMBAI STRIKERS", "Team Photos"),
        ("bengaluru-crest", "#b91c1c", "#0f172a", "#facc15", "BENGALURU ROYALS", "Team Photos"),
        ("chennai-chepauk", "#ca8a04", "#0f172a", "#38bdf8", "CHENAULT NIGHT", "International Cricket"),
        ("match-highlights-six", "#064e3b", "#1e293b", "#34d399", "MAXIMUM SIX", "Match Highlights"),
        ("wankhede-pavilion", "#1e293b", "#0f172a", "#e2e8f0", "WANKHEDE STADIUM", "Stadiums"),
        ("portrait-kohli", "#b91c1c", "#0b1120", "#facc15", "VIRAT KOHLI", "Player Portraits"),
        ("portrait-rohit", "#1d4ed8", "#0b1120", "#f59e0b", "ROHIT SHARMA", "Player Portraits"),
        ("kolkata-eden", "#581c87", "#0f172a", "#facc15", "EDEN GARDENS", "International Cricket"),
    ]
    for slug, c1, c2, accent, label, cat in gallery_specs:
        g_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360">'
            f'<defs><linearGradient id="gg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>'
            f'</linearGradient></defs>'
            f'<rect width="640" height="360" fill="url(#gg)"/>'
            f'<ellipse cx="320" cy="310" rx="280" ry="70" fill="{accent}" opacity="0.14"/>'
            f'<circle cx="520" cy="80" r="90" fill="{accent}" opacity="0.08"/>'
            f'<path d="M292 225V120M320 225V110M348 225V120M285 120h70" stroke="{accent}" stroke-width="6" stroke-linecap="round" opacity="0.9"/>'
            f'<circle cx="410" cy="165" r="14" fill="{accent}"/>'
            f'<text x="320" y="275" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-size="28" font-weight="800" letter-spacing="3">{label}</text>'
            f'<text x="320" y="305" text-anchor="middle" fill="#94a3b8" font-family="system-ui,sans-serif" font-size="14" font-weight="600">{cat.upper()} &bull; KRIKBUZZ LIVE</text>'
            f'</svg>'
        )
        (IMAGES_DIR / "gallery" / f"{slug}.svg").write_text(g_svg, encoding="utf-8")


def seed_portal_data(db: Session) -> None:
    """Seed 8 Indian T20 teams, verified players, sample schedules, archives, and gallery."""
    _ensure_local_svg_assets()

    # If legacy international teams exist, clear portal tables so Indian T20 teams replace them cleanly
    if db.query(Team).filter(Team.id == "india").first() is not None:
        db.query(GalleryImage).delete()
        db.query(ArchivedMatch).delete()
        db.query(Schedule).delete()
        db.query(Player).delete()
        db.query(Team).delete()
        db.commit()

    # 1. Teams
    for t in TEAMS_DATA:
        if db.query(Team).filter(Team.id == t["id"]).first() is None:
            db.add(
                Team(
                    id=t["id"],
                    name=t["name"],
                    short_name=t["short_name"],
                    country=t["country"],
                    flag_url=f'/images/teams/{t["id"]}.svg',
                    logo_url=f'/images/teams/{t["id"]}.svg',
                    description=t["description"],
                )
            )
    db.commit()

    # 2. Players
    for p in PLAYERS_DATA:
        if db.query(Player).filter(Player.id == p["id"]).first() is None:
            db.add(
                Player(
                    id=p["id"],
                    team_id=p["team_id"],
                    name=p["name"],
                    image_url=f'/images/players/{p["id"]}.svg',
                    role=p["role"],
                    batting_style=p["batting_style"],
                    bowling_style=p["bowling_style"],
                    country=p["country"],
                    bio=p["bio"],
                    stats_json=None,
                )
            )
    db.commit()

    # 3. Sample Schedules across all 8 Indian T20 teams
    base_date = datetime(2027, 3, 22, 14, 0, tzinfo=timezone.utc)
    schedules = [
        ("sch-ms-br", "mumbai-strikers", "bengaluru-royals", base_date + timedelta(days=1), "Wankhede Stadium, Mumbai", "T20I", "Indian T20 Premier League", "Live"),
        ("sch-ck-kk", "chennai-kings", "kolkata-knights", base_date + timedelta(days=2), "M. A. Chidambaram Stadium, Chennai", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-hs-rr", "hyderabad-sunrisers", "rajasthan-royals", base_date + timedelta(days=3), "Rajiv Gandhi Stadium, Hyderabad", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-dc-gt", "delhi-capitals", "gujarat-titans", base_date + timedelta(days=4), "Arun Jaitley Stadium, New Delhi", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-br-ck", "bengaluru-royals", "chennai-kings", base_date + timedelta(days=6), "M. Chinnaswamy Stadium, Bengaluru", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-ms-kk", "mumbai-strikers", "kolkata-knights", base_date + timedelta(days=8), "Eden Gardens, Kolkata", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-gt-rr", "gujarat-titans", "rajasthan-royals", base_date + timedelta(days=10), "Narendra Modi Stadium, Ahmedabad", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-hs-dc", "hyderabad-sunrisers", "delhi-capitals", base_date + timedelta(days=12), "Sawai Mansingh Stadium, Jaipur", "T20I", "Indian T20 Premier League", "Upcoming"),
        ("sch-ck-ms-prev", "chennai-kings", "mumbai-strikers", base_date - timedelta(days=5), "Wankhede Stadium, Mumbai", "T20I", "Indian T20 Pre-Season", "Completed"),
    ]
    for sid, ta, tb, mdate, venue, fmt, tour, status in schedules:
        if db.query(Schedule).filter(Schedule.id == sid).first() is None:
            db.add(
                Schedule(
                    id=sid,
                    team_a_id=ta,
                    team_b_id=tb,
                    match_date=mdate,
                    venue=venue,
                    format=fmt,
                    tournament=tour,
                    status=status,
                    is_sample=True,
                )
            )
    db.commit()

    # 4. Archived Indian T20 Classics (Sample documented scorecards)
    archives = [
        {
            "id": "indian-t20-2024-final",
            "team_a_id": "kolkata-knights",
            "team_b_id": "hyderabad-sunrisers",
            "match_date": datetime(2024, 5, 26, 14, 0, tzinfo=timezone.utc),
            "winner": "Kolkata Knights",
            "result": "Kolkata Knights won by 8 wickets",
            "tournament": "Indian T20 League 2024 Final",
            "format": "T20I",
            "venue": "M. A. Chidambaram Stadium, Chennai",
            "scorecard": {
                "player_of_the_match": "Mitchell Starc (2/14)",
                "innings": [
                    {
                        "team": "Hyderabad Sunrisers",
                        "score": "113 all out (18.3 ov)",
                        "extras": "13 (b 1, lb 3, w 9, nb 0)",
                        "batting": [
                            {"name": "Pat Cummins", "runs": 24, "balls": 19, "fours": 2, "sixes": 1, "sr": 126.3, "dismissal": "c Starc b Russell"},
                            {"name": "Aiden Markram", "runs": 20, "balls": 23, "fours": 3, "sixes": 0, "sr": 87.0, "dismissal": "c Starc b Russell"},
                            {"name": "Heinrich Klaasen", "runs": 16, "balls": 17, "fours": 1, "sixes": 0, "sr": 94.1, "dismissal": "b Harshit"},
                        ],
                        "bowling": [
                            {"name": "Mitchell Starc", "overs": "3.0", "maidens": 0, "runs": 14, "wickets": 2, "econ": 4.67},
                            {"name": "Andre Russell", "overs": "2.3", "maidens": 0, "runs": 19, "wickets": 3, "econ": 7.60},
                            {"name": "Varun Chakravarthy", "overs": "2.0", "maidens": 0, "runs": 9, "wickets": 1, "econ": 4.50},
                        ],
                        "fall_of_wickets": ["2-1 (Abhishek, 0.5)", "6-2 (Head, 1.6)", "21-3 (Tripathi, 4.2)"],
                        "partnerships": ["27 (Markram & Nitish)", "23 (Cummins & Unadkat)"],
                    },
                    {
                        "team": "Kolkata Knights",
                        "score": "114/2 (10.3 ov)",
                        "extras": "8 (b 0, lb 2, w 6, nb 0)",
                        "batting": [
                            {"name": "Venkatesh Iyer", "runs": 52, "balls": 26, "fours": 4, "sixes": 3, "sr": 200.0, "dismissal": "not out"},
                            {"name": "Rahmanullah Gurbaz", "runs": 39, "balls": 32, "fours": 5, "sixes": 2, "sr": 121.9, "dismissal": "lbw b Shahbaz"},
                        ],
                        "bowling": [
                            {"name": "Pat Cummins", "overs": "2.0", "maidens": 0, "runs": 18, "wickets": 1, "econ": 9.00},
                            {"name": "Shahbaz Ahmed", "overs": "2.3", "maidens": 0, "runs": 22, "wickets": 1, "econ": 8.80},
                        ],
                        "fall_of_wickets": ["11-1 (Narine, 1.2)", "102-2 (Gurbaz, 8.5)"],
                        "partnerships": ["91 (Gurbaz & Venkatesh)"],
                    },
                ],
            },
        },
        {
            "id": "indian-t20-2023-final",
            "team_a_id": "chennai-kings",
            "team_b_id": "gujarat-titans",
            "match_date": datetime(2023, 5, 29, 14, 0, tzinfo=timezone.utc),
            "winner": "Chennai Kings",
            "result": "Chennai Kings won by 5 wickets (DLS method)",
            "tournament": "Indian T20 League 2023 Final",
            "format": "T20I",
            "venue": "Narendra Modi Stadium, Ahmedabad",
            "scorecard": {
                "player_of_the_match": "Devon Conway (47 off 25)",
                "innings": [
                    {
                        "team": "Gujarat Titans",
                        "score": "214/4 (20.0 ov)",
                        "extras": "5 (b 0, lb 1, w 4, nb 0)",
                        "batting": [
                            {"name": "Sai Sudharsan", "runs": 96, "balls": 47, "fours": 8, "sixes": 6, "sr": 204.3, "dismissal": "lbw b Pathirana"},
                            {"name": "Wriddhiman Saha", "runs": 54, "balls": 39, "fours": 5, "sixes": 1, "sr": 138.5, "dismissal": "c Dhoni b Chahar"},
                            {"name": "Shubman Gill", "runs": 39, "balls": 20, "fours": 7, "sixes": 0, "sr": 195.0, "dismissal": "st Dhoni b Jadeja"},
                        ],
                        "bowling": [
                            {"name": "Ravindra Jadeja", "overs": "4.0", "maidens": 0, "runs": 38, "wickets": 1, "econ": 9.50},
                            {"name": "Matheesha Pathirana", "overs": "4.0", "maidens": 0, "runs": 44, "wickets": 2, "econ": 11.00},
                        ],
                        "fall_of_wickets": ["67-1 (Gill, 6.6)", "131-2 (Saha, 13.6)", "212-3 (Sudharsan, 19.3)"],
                        "partnerships": ["67 (Gill & Saha)", "81 (Sudharsan & Pandya)"],
                    },
                    {
                        "team": "Chennai Kings",
                        "score": "171/5 (15.0 ov)",
                        "extras": "6 (b 0, lb 2, w 4, nb 0)",
                        "batting": [
                            {"name": "Devon Conway", "runs": 47, "balls": 25, "fours": 4, "sixes": 2, "sr": 188.0, "dismissal": "c Mohit b Noor"},
                            {"name": "Shivam Dube", "runs": 32, "balls": 21, "fours": 0, "sixes": 2, "sr": 152.4, "dismissal": "not out"},
                            {"name": "Ravindra Jadeja", "runs": 15, "balls": 6, "fours": 1, "sixes": 1, "sr": 250.0, "dismissal": "not out"},
                        ],
                        "bowling": [
                            {"name": "Noor Ahmad", "overs": "3.0", "maidens": 0, "runs": 17, "wickets": 2, "econ": 5.67},
                            {"name": "Mohit Sharma", "overs": "3.0", "maidens": 0, "runs": 36, "wickets": 3, "econ": 12.00},
                        ],
                        "fall_of_wickets": ["74-1 (Gaikwad, 6.3)", "78-2 (Conway, 6.6)", "149-4 (Rayudu, 12.4)"],
                        "partnerships": ["74 (Gaikwad & Conway)", "39 (Dube & Rayudu)"],
                    },
                ],
            },
        },
        {
            "id": "indian-t20-2022-final",
            "team_a_id": "gujarat-titans",
            "team_b_id": "rajasthan-royals",
            "match_date": datetime(2022, 5, 29, 14, 30, tzinfo=timezone.utc),
            "winner": "Gujarat Titans",
            "result": "Gujarat Titans won by 7 wickets",
            "tournament": "Indian T20 League 2022 Final",
            "format": "T20I",
            "venue": "Narendra Modi Stadium, Ahmedabad",
            "scorecard": {
                "player_of_the_match": "Hardik Pandya (3/17 & 34)",
                "innings": [
                    {
                        "team": "Rajasthan Royals",
                        "score": "130/9 (20.0 ov)",
                        "extras": "8 (b 0, lb 2, w 6, nb 0)",
                        "batting": [
                            {"name": "Jos Buttler", "runs": 39, "balls": 35, "fours": 5, "sixes": 0, "sr": 111.4, "dismissal": "c Saha b Pandya"},
                            {"name": "Yashasvi Jaiswal", "runs": 22, "balls": 16, "fours": 1, "sixes": 2, "sr": 137.5, "dismissal": "c Sai Kishore b Dayal"},
                        ],
                        "bowling": [
                            {"name": "Hardik Pandya", "overs": "4.0", "maidens": 0, "runs": 17, "wickets": 3, "econ": 4.25},
                            {"name": "Rashid Khan", "overs": "4.0", "maidens": 0, "runs": 18, "wickets": 1, "econ": 4.50},
                        ],
                        "fall_of_wickets": ["31-1 (Jaiswal, 3.6)", "60-2 (Samson, 8.2)", "79-3 (Buttler, 12.1)"],
                        "partnerships": ["31 (Jaiswal & Buttler)"],
                    },
                    {
                        "team": "Gujarat Titans",
                        "score": "133/3 (18.1 ov)",
                        "extras": "6 (b 0, lb 1, w 5, nb 0)",
                        "batting": [
                            {"name": "Shubman Gill", "runs": 45, "balls": 43, "fours": 3, "sixes": 1, "sr": 104.7, "dismissal": "not out"},
                            {"name": "David Miller", "runs": 32, "balls": 19, "fours": 3, "sixes": 1, "sr": 168.4, "dismissal": "not out"},
                        ],
                        "bowling": [
                            {"name": "Trent Boult", "overs": "4.0", "maidens": 1, "runs": 14, "wickets": 1, "econ": 3.50},
                            {"name": "Yuzvendra Chahal", "overs": "4.0", "maidens": 0, "runs": 20, "wickets": 1, "econ": 5.00},
                        ],
                        "fall_of_wickets": ["9-1 (Saha, 1.4)", "23-2 (Wade, 4.3)", "86-3 (Pandya, 13.2)"],
                        "partnerships": ["63 (Gill & Pandya)", "47* (Gill & Miller)"],
                    },
                ],
            },
        },
        {
            "id": "indian-t20-2020-final",
            "team_a_id": "mumbai-strikers",
            "team_b_id": "delhi-capitals",
            "match_date": datetime(2020, 11, 10, 14, 0, tzinfo=timezone.utc),
            "winner": "Mumbai Strikers",
            "result": "Mumbai Strikers won by 5 wickets",
            "tournament": "Indian T20 League 2020 Final",
            "format": "T20I",
            "venue": "Wankhede / Neutral Finals Venue",
            "scorecard": {
                "player_of_the_match": "Trent Boult (3/30)",
                "innings": [
                    {
                        "team": "Delhi Capitals",
                        "score": "156/7 (20.0 ov)",
                        "extras": "7 (b 0, lb 3, w 4, nb 0)",
                        "batting": [
                            {"name": "Shreyas Iyer", "runs": 65, "balls": 50, "fours": 6, "sixes": 2, "sr": 130.0, "dismissal": "not out"},
                            {"name": "Rishabh Pant", "runs": 56, "balls": 38, "fours": 4, "sixes": 2, "sr": 147.4, "dismissal": "c Hardik b Coulter-Nile"},
                        ],
                        "bowling": [
                            {"name": "Trent Boult", "overs": "4.0", "maidens": 0, "runs": 30, "wickets": 3, "econ": 7.50},
                            {"name": "Jasprit Bumrah", "overs": "4.0", "maidens": 0, "runs": 28, "wickets": 0, "econ": 7.00},
                        ],
                        "fall_of_wickets": ["0-1 (Stoinis, 0.1)", "22-3 (Dhawan, 3.3)", "118-4 (Pant, 14.6)"],
                        "partnerships": ["96 (Iyer & Pant)"],
                    },
                    {
                        "team": "Mumbai Strikers",
                        "score": "157/5 (18.4 ov)",
                        "extras": "9 (b 0, lb 2, w 7, nb 0)",
                        "batting": [
                            {"name": "Rohit Sharma", "runs": 68, "balls": 51, "fours": 5, "sixes": 4, "sr": 133.3, "dismissal": "c sub b Nortje"},
                            {"name": "Ishan Kishan", "runs": 33, "balls": 19, "fours": 3, "sixes": 1, "sr": 173.7, "dismissal": "not out"},
                        ],
                        "bowling": [
                            {"name": "Anrich Nortje", "overs": "2.4", "maidens": 0, "runs": 25, "wickets": 2, "econ": 9.38},
                            {"name": "Kagiso Rabada", "overs": "3.0", "maidens": 0, "runs": 32, "wickets": 1, "econ": 10.67},
                        ],
                        "fall_of_wickets": ["45-1 (de Kock, 4.1)", "90-2 (Suryakumar, 10.5)"],
                        "partnerships": ["45 (Rohit & de Kock)", "47 (Rohit & Ishan)"],
                    },
                ],
            },
        },
    ]
    for arch in archives:
        if db.query(ArchivedMatch).filter(ArchivedMatch.id == arch["id"]).first() is None:
            db.add(
                ArchivedMatch(
                    id=arch["id"],
                    team_a_id=arch["team_a_id"],
                    team_b_id=arch["team_b_id"],
                    match_date=arch["match_date"],
                    scorecard_data=json.dumps(arch["scorecard"]),
                    winner=arch["winner"],
                    result=arch["result"],
                    tournament=arch["tournament"],
                    format=arch["format"],
                    venue=arch["venue"],
                    is_sample=True,
                )
            )
    db.commit()

    # 5. Gallery Images across all 8 categories
    gallery_items = [
        ("gal-1", "Floodlit Stadium Panorama", "/images/gallery/stadium-floodlights.jpg", "Stadiums", "mumbai-strikers", None, None, "Electric atmosphere under the night floodlights during a packed Indian T20 clash."),
        ("gal-2", "Classic Cover Drive", "/images/gallery/cover-drive-classic.jpg", "Batting Moments", "bengaluru-royals", "virat-kohli", None, "Crisp timing through the off-side covers under stadium lights."),
        ("gal-3", "Express Pace & Yorkers", "/images/gallery/express-yorker.svg", "Bowling Moments", "mumbai-strikers", "jasprit-bumrah", None, "Pinpoint death-over yorker attacking the base of the stumps."),
        ("gal-4", "Wicket Breakthrough Roar", "/images/gallery/wicket-celebration.jpg", "Celebrations", "mumbai-strikers", "hardik-pandya", None, "Team celebration following a crucial top-order breakthrough."),
        ("gal-5", "Mumbai Strikers Matchday Huddle", "/images/gallery/mumbai-huddle.svg", "Team Photos", "mumbai-strikers", None, None, "Mumbai squad gathering on the Wankhede boundary before the opening over."),
        ("gal-6", "Bengaluru Royals Trophy Celebration", "/images/gallery/bengaluru-champions.jpg", "Team Photos", "bengaluru-royals", "virat-kohli", None, "Bengaluru Royals lifting the championship trophy in front of jubilant fans."),
        ("gal-7", "Chennai Chepauk Nights", "/images/gallery/chennai-chepauk.svg", "International Cricket", "chennai-kings", "ms-dhoni", "indian-t20-2023-final", "Iconic T20 night clash under the Chepauk floodlights."),
        ("gal-8", "Maximum Over Deep Midwicket", "/images/gallery/match-highlights-six.svg", "Match Highlights", "kolkata-knights", "rinku-singh", None, "Soaring maximum sailing over the boundary rope in the death overs."),
        ("gal-9", "Wankhede Historic Pavilion", "/images/gallery/wankhede-pavilion.svg", "Stadiums", "mumbai-strikers", None, None, "Mumbai's iconic coastal stadium overlooking the lush outfield."),
        ("gal-10", "Virat Kohli Matchday Portrait", "/images/gallery/portrait-kohli.svg", "Player Portraits", "bengaluru-royals", "virat-kohli", None, "Official player portrait of Virat Kohli in Bengaluru Royals colors."),
        ("gal-11", "Rohit Sharma Captaincy Portrait", "/images/gallery/portrait-rohit.svg", "Player Portraits", "mumbai-strikers", "rohit-sharma", None, "Official player portrait of Mumbai opener Rohit Sharma."),
        ("gal-12", "Eden Gardens Championship Spirit", "/images/gallery/kolkata-eden.svg", "International Cricket", "kolkata-knights", "shreyas-iyer", "indian-t20-2024-final", "Kolkata celebrating a dominant championship campaign."),
    ]
    for gid, title, url, cat, tid, pid, mid, desc in gallery_items:
        existing_img = db.query(GalleryImage).filter(GalleryImage.id == gid).first()
        if existing_img is None:
            db.add(
                GalleryImage(
                    id=gid,
                    title=title,
                    image_url=url,
                    category=cat,
                    team_id=tid,
                    player_id=pid,
                    match_id=mid,
                    description=desc,
                )
            )
        elif existing_img.image_url != url or existing_img.title != title:
            existing_img.title = title
            existing_img.image_url = url
            existing_img.category = cat
            existing_img.team_id = tid
            existing_img.player_id = pid
            existing_img.match_id = mid
            existing_img.description = desc
    db.commit()
    logger.info("Portal seed data verified (8 Indian T20 teams, %d players, schedules, archives, gallery)", len(PLAYERS_DATA))

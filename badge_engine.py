"""
BADGE ENGINE — Paired Builds Achievement System
Inventor & Commissioner: Masked Gaming (@MaskedandDegen)
Builder: Theo (@xxen_bot) — Cyberdyne Unlimited LLC
Access: LOCAL ONLY — Masked Gaming + Jack Levin ONLY
"""
from __future__ import annotations
import hashlib, json, os, time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional

BANNER = "BADGE ENGINE | Inventor: Masked Gaming (@MaskedandDegen) | Builder: Theo (@xxen_bot)"
REGISTRY_PATH = "/mnt/sda1/workspace/built/BADGE-SYSTEM/registry.json"

# ── XP values ─────────────────────────────────────────────────────────────────
# Base: 1000 XP per pair (blueprint + code + tests passing)
# Bonus tiers by complexity rating (1-5)

XP_BASE          = 1000
XP_COMPLEXITY    = 200   # per complexity star
XP_CLEAN_SWEEP   = 500   # bonus: all tests pass first run, zero fixes
XP_BUGFIX_BONUS  = 100   # per bug caught AND fixed in same session

# ── Pairs manifest ────────────────────────────────────────────────────────────
PAIRS_MANIFEST = {
    "PAIR-01-PHONEPROOF":   {"name": "PHONEPROOF",   "tools": ["SIMID","PORTKEY"],       "complexity": 3, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-02-ZEROSIGHT":    {"name": "ZEROSIGHT",    "tools": ["ZKCOMMIT","ZKREVEAL"],   "complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-03-MESHPAY":      {"name": "MESHPAY",      "tools": ["MESHNODE","OFFLINE-PAY"],"complexity": 3, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-04-REPVEST":      {"name": "REPVEST",      "tools": ["REPLOCK","VESTVAULT"],   "complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-05-SIMCHAIN":     {"name": "SIMCHAIN",     "tools": ["SIMIO","USSD-CHAIN"],    "complexity": 3, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-06-SYNTHESHOW":   {"name": "SYNTHESHOW",   "tools": ["SYNTHCLONE","SHOWTIME"], "complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-07-ANTIFRAGILE":  {"name": "ANTIFRAGILE",  "tools": ["SHIELDWALL","HYDRA"],    "complexity": 5, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-08-LASTWORD":     {"name": "LASTWORD",     "tools": ["DEADHAND","ESTATE"],     "complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-09-GHOSTLEARN":   {"name": "GHOSTLEARN",   "tools": ["GHOSTMARK","LEARNVAULT"],"complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-10-PERPETUUM":    {"name": "PERPETUUM",    "tools": ["DEFLUX","PERPETUUM"],    "complexity": 5, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-11-PRIVTAX":      {"name": "PRIVTAX",      "tools": ["VEILCONTRACT","TAXORACLE"],"complexity": 4, "bugs_fixed": 1, "clean_sweep": False},
    "PAIR-12-BIOPROOF":     {"name": "BIOPROOF",     "tools": ["BIOVAULT","PROOFSELF"],  "complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-13-AGENTMARKET":  {"name": "AGENTMARKET",  "tools": ["X1-AIPAY","X1-AGENTPAY"],"complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-14-BTCNATIVE":    {"name": "BTCNATIVE",    "tools": ["ATOMLINK","NBTC"],       "complexity": 5, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-15-FULLWATCH":    {"name": "FULLWATCH",    "tools": ["SENTINEL","BRIDGEWATCH"],"complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-16-GHOSTFINAL":   {"name": "GHOSTFINAL",   "tools": ["GHOSTNODE-PRIME","FINALIX"],"complexity": 5, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-17-QCACHE":       {"name": "QCACHE",       "tools": ["QAAE","DARKCACHE"],      "complexity": 4, "bugs_fixed": 1, "clean_sweep": False},
    "PAIR-18-STUDIOPIPE":   {"name": "STUDIOPIPE",   "tools": ["ARCANA","APEX"],         "complexity": 3, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-19-REPFEED":      {"name": "REPFEED",      "tools": ["SCOREWALLET","ORACLE-X1"],"complexity": 4, "bugs_fixed": 0, "clean_sweep": False},
    "PAIR-20-DEADCLOAK":    {"name": "DEADCLOAK",    "tools": ["DEADSWITCH","CHAINCLOAK"],"complexity": 5, "bugs_fixed": 0, "clean_sweep": False},
}

# ── Badge definitions ─────────────────────────────────────────────────────────
class BadgeType(Enum):
    # Milestone badges (pair count)
    FIRST_BLOOD       = "first_blood"        # 1 pair complete
    HANDSHAKE         = "handshake"          # 5 pairs complete
    DOUBLE_FIGURES    = "double_figures"     # 10 pairs complete
    ARCHITECT         = "architect"          # 20 pairs complete (full sweep)

    # XP threshold badges
    TEN_THOUSAND      = "ten_thousand"       # 10,000 XP
    FIFTY_K           = "fifty_k"            # 50,000 XP
    HUNDRED_K         = "hundred_k"          # 100,000 XP

    # Complexity badges
    FIVE_STAR         = "five_star"          # Complete any complexity-5 pair
    ALL_FIVE_STARS    = "all_five_stars"     # Complete ALL complexity-5 pairs

    # Quality badges
    GHOST             = "ghost"              # Any clean sweep (zero bugs)
    ZERO_DEFECT       = "zero_defect"        # 10+ consecutive clean sweeps
    DEBUGGER          = "debugger"           # Fixed 5+ bugs across all pairs

    # Tool diversity
    TOOLSMITH         = "toolsmith"          # 10+ unique tools built
    ARSENAL           = "arsenal"            # 40+ unique tools built (full 20 pairs)

    # Special
    CRYPTOGRAPHER     = "cryptographer"      # Complete all ZK/crypto pairs (02,11,12,14,17)
    SYSTEMS_THINKER   = "systems_thinker"    # Complete all monitoring pairs (07,15,16)
    UNDERTAKER        = "undertaker"         # Complete all mortality pairs (08,20)

BADGE_META = {
    BadgeType.FIRST_BLOOD:     {"icon": "🩸", "name": "First Blood",        "desc": "First pair complete"},
    BadgeType.HANDSHAKE:       {"icon": "🤝", "name": "Handshake",          "desc": "5 pairs complete"},
    BadgeType.DOUBLE_FIGURES:  {"icon": "🔟", "name": "Double Figures",     "desc": "10 pairs complete"},
    BadgeType.ARCHITECT:       {"icon": "🏛️", "name": "The Architect",      "desc": "All 20 pairs complete"},
    BadgeType.TEN_THOUSAND:    {"icon": "💰", "name": "10K",                "desc": "10,000 XP earned"},
    BadgeType.FIFTY_K:         {"icon": "💎", "name": "50K",                "desc": "50,000 XP earned"},
    BadgeType.HUNDRED_K:       {"icon": "👑", "name": "100K",               "desc": "100,000 XP earned"},
    BadgeType.FIVE_STAR:       {"icon": "⭐", "name": "Five Star",          "desc": "Completed a complexity-5 pair"},
    BadgeType.ALL_FIVE_STARS:  {"icon": "🌟", "name": "All Five Stars",     "desc": "All complexity-5 pairs complete"},
    BadgeType.GHOST:           {"icon": "👻", "name": "Ghost",              "desc": "Clean sweep — zero bugs"},
    BadgeType.ZERO_DEFECT:     {"icon": "🧊", "name": "Zero Defect",        "desc": "10+ consecutive clean sweeps"},
    BadgeType.DEBUGGER:        {"icon": "🔧", "name": "The Debugger",       "desc": "5+ bugs caught and fixed"},
    BadgeType.TOOLSMITH:       {"icon": "⚒️", "name": "Toolsmith",          "desc": "10+ unique tools built"},
    BadgeType.ARSENAL:         {"icon": "🗡️", "name": "Arsenal",            "desc": "All 40 tools built"},
    BadgeType.CRYPTOGRAPHER:   {"icon": "🔐", "name": "Cryptographer",      "desc": "All ZK/crypto pairs complete"},
    BadgeType.SYSTEMS_THINKER: {"icon": "🛡️", "name": "Systems Thinker",   "desc": "All monitoring pairs complete"},
    BadgeType.UNDERTAKER:      {"icon": "⚰️", "name": "The Undertaker",     "desc": "All mortality pairs complete"},
}

BADGE_THRESHOLDS = {
    BadgeType.FIRST_BLOOD:    1,
    BadgeType.HANDSHAKE:      5,
    BadgeType.DOUBLE_FIGURES: 10,
    BadgeType.ARCHITECT:      20,
    BadgeType.TEN_THOUSAND:   10_000,
    BadgeType.FIFTY_K:        50_000,
    BadgeType.HUNDRED_K:      100_000,
}

CRYPTO_PAIRS   = {"PAIR-02-ZEROSIGHT","PAIR-11-PRIVTAX","PAIR-12-BIOPROOF","PAIR-14-BTCNATIVE","PAIR-17-QCACHE"}
MONITOR_PAIRS  = {"PAIR-07-ANTIFRAGILE","PAIR-15-FULLWATCH","PAIR-16-GHOSTFINAL"}
MORTALITY_PAIRS= {"PAIR-08-LASTWORD","PAIR-20-DEADCLOAK"}
FIVESTAR_PAIRS = {k for k,v in PAIRS_MANIFEST.items() if v["complexity"] == 5}

# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class AwardedBadge:
    badge_type: str
    awarded_at: float
    trigger: str   # what caused the award

@dataclass
class PairRecord:
    pair_id: str
    name: str
    tools: list[str]
    complexity: int
    xp_earned: int
    bugs_fixed: int
    clean_sweep: bool
    completed_at: float
    test_hash: str  # fingerprint of completion

@dataclass
class BuilderProfile:
    owner: str = "Masked Gaming (@MaskedandDegen)"
    wallet: str = "EFCfT1VrW9dHHQKauc3XUmjdDYBMcoEwQELVFS5uxNAB"
    total_xp: int = 0
    pairs_complete: int = 0
    tools_built: int = 0
    bugs_fixed_total: int = 0
    clean_sweeps: int = 0
    completed_pairs: list[PairRecord] = field(default_factory=list)
    badges: list[AwardedBadge] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    last_updated: float = field(default_factory=time.time)

# ── XP calculator ─────────────────────────────────────────────────────────────

def calculate_xp(complexity: int, bugs_fixed: int, clean_sweep: bool) -> dict:
    base      = XP_BASE
    comp_xp   = complexity * XP_COMPLEXITY
    bug_xp    = bugs_fixed * XP_BUGFIX_BONUS
    sweep_xp  = XP_CLEAN_SWEEP if clean_sweep else 0
    total     = base + comp_xp + bug_xp + sweep_xp
    return {
        "base": base,
        "complexity_bonus": comp_xp,
        "bugfix_bonus": bug_xp,
        "clean_sweep_bonus": sweep_xp,
        "total": total,
    }

# ── Badge evaluator ───────────────────────────────────────────────────────────

def evaluate_badges(profile: BuilderProfile) -> list[AwardedBadge]:
    """Evaluate all badge conditions and award any not yet held."""
    existing = {b.badge_type for b in profile.badges}
    new_badges = []
    completed_ids = {p.pair_id for p in profile.completed_pairs}

    def award(bt: BadgeType, trigger: str):
        if bt.value not in existing:
            b = AwardedBadge(badge_type=bt.value, awarded_at=time.time(), trigger=trigger)
            new_badges.append(b)
            existing.add(bt.value)

    # Milestone — pair count
    if profile.pairs_complete >= 1:  award(BadgeType.FIRST_BLOOD,     "1st pair complete")
    if profile.pairs_complete >= 5:  award(BadgeType.HANDSHAKE,        "5 pairs complete")
    if profile.pairs_complete >= 10: award(BadgeType.DOUBLE_FIGURES,   "10 pairs complete")
    if profile.pairs_complete >= 20: award(BadgeType.ARCHITECT,        "All 20 pairs complete")

    # XP thresholds
    if profile.total_xp >= 10_000:  award(BadgeType.TEN_THOUSAND,  f"{profile.total_xp} XP")
    if profile.total_xp >= 50_000:  award(BadgeType.FIFTY_K,       f"{profile.total_xp} XP")
    if profile.total_xp >= 100_000: award(BadgeType.HUNDRED_K,     f"{profile.total_xp} XP")

    # Complexity
    has_five_star = any(p.complexity == 5 for p in profile.completed_pairs)
    all_five_star = FIVESTAR_PAIRS.issubset(completed_ids)
    if has_five_star: award(BadgeType.FIVE_STAR,     "Complexity-5 pair complete")
    if all_five_star: award(BadgeType.ALL_FIVE_STARS,"All complexity-5 pairs done")

    # Quality
    if profile.clean_sweeps >= 1:  award(BadgeType.GHOST,       "Clean sweep achieved")
    if profile.clean_sweeps >= 10: award(BadgeType.ZERO_DEFECT,  "10 consecutive clean sweeps")
    if profile.bugs_fixed_total >= 5: award(BadgeType.DEBUGGER,  f"{profile.bugs_fixed_total} bugs fixed")

    # Tools
    if profile.tools_built >= 10: award(BadgeType.TOOLSMITH, f"{profile.tools_built} tools built")
    if profile.tools_built >= 40: award(BadgeType.ARSENAL,   "All 40 tools built")

    # Special groupings
    if CRYPTO_PAIRS.issubset(completed_ids):   award(BadgeType.CRYPTOGRAPHER,    "All ZK/crypto pairs done")
    if MONITOR_PAIRS.issubset(completed_ids):  award(BadgeType.SYSTEMS_THINKER,  "All monitoring pairs done")
    if MORTALITY_PAIRS.issubset(completed_ids):award(BadgeType.UNDERTAKER,       "All mortality pairs done")

    return new_badges

# ── Registry I/O ──────────────────────────────────────────────────────────────

def _profile_to_dict(p: BuilderProfile) -> dict:
    d = asdict(p)
    return d

def _profile_from_dict(d: dict) -> BuilderProfile:
    p = BuilderProfile()
    for k, v in d.items():
        if k == "completed_pairs":
            setattr(p, k, [PairRecord(**r) for r in v])
        elif k == "badges":
            setattr(p, k, [AwardedBadge(**b) for b in v])
        else:
            setattr(p, k, v)
    return p

def load_profile() -> BuilderProfile:
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH) as f:
            return _profile_from_dict(json.load(f))
    return BuilderProfile()

def save_profile(profile: BuilderProfile):
    profile.last_updated = time.time()
    with open(REGISTRY_PATH, "w") as f:
        json.dump(_profile_to_dict(profile), f, indent=2)

# ── Core: award a completed pair ──────────────────────────────────────────────

def award_pair(pair_id: str, profile: Optional[BuilderProfile] = None,
               save: bool = True) -> tuple[BuilderProfile, list[AwardedBadge], dict]:
    """Award XP + badges for a completed pair."""
    if profile is None:
        profile = load_profile()

    if pair_id not in PAIRS_MANIFEST:
        raise ValueError(f"Unknown pair: {pair_id}")

    # Check not double-awarded
    if any(p.pair_id == pair_id for p in profile.completed_pairs):
        print(f"[BADGE] {pair_id} already awarded — skipping")
        return profile, [], {}

    meta = PAIRS_MANIFEST[pair_id]
    xp   = calculate_xp(meta["complexity"], meta["bugs_fixed"], meta["clean_sweep"])

    record = PairRecord(
        pair_id=pair_id,
        name=meta["name"],
        tools=meta["tools"],
        complexity=meta["complexity"],
        xp_earned=xp["total"],
        bugs_fixed=meta["bugs_fixed"],
        clean_sweep=meta["clean_sweep"],
        completed_at=time.time(),
        test_hash=hashlib.sha256(f"{pair_id}:{time.time()}".encode()).hexdigest()[:16],
    )

    profile.completed_pairs.append(record)
    profile.total_xp         += xp["total"]
    profile.pairs_complete    += 1
    profile.tools_built       += len(meta["tools"])
    profile.bugs_fixed_total  += meta["bugs_fixed"]
    if meta["clean_sweep"]:
        profile.clean_sweeps += 1

    new_badges = evaluate_badges(profile)
    profile.badges.extend(new_badges)

    if save:
        save_profile(profile)

    print(f"[BADGE] ✅ {meta['name']} | +{xp['total']} XP | total={profile.total_xp:,} XP")
    for b in new_badges:
        meta_b = BADGE_META[BadgeType(b.badge_type)]
        print(f"[BADGE] 🏅 UNLOCKED: {meta_b['icon']} {meta_b['name']} — {meta_b['desc']}")

    return profile, new_badges, xp

def award_all_pairs(save: bool = True) -> BuilderProfile:
    """Award all 20 pairs at once (initial setup)."""
    profile = load_profile()
    for pair_id in sorted(PAIRS_MANIFEST.keys()):
        profile, _, _ = award_pair(pair_id, profile, save=False)
    if save:
        save_profile(profile)
    return profile

# ── Display ───────────────────────────────────────────────────────────────────

def render_profile(profile: BuilderProfile) -> str:
    lines = []
    lines.append("╔══════════════════════════════════════════════════════════════╗")
    lines.append("║           CYBERDYNE BUILDER PROFILE — MASKED GAMING          ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append(f"║  Owner:  {profile.owner:<53}║")
    lines.append(f"║  Wallet: {profile.wallet[:24]}...{' '*28}║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append(f"║  Total XP:       {profile.total_xp:>12,}                              ║")
    lines.append(f"║  Pairs Complete: {profile.pairs_complete:>12} / 20                       ║")
    lines.append(f"║  Tools Built:    {profile.tools_built:>12}                              ║")
    lines.append(f"║  Bugs Fixed:     {profile.bugs_fixed_total:>12}                              ║")
    lines.append(f"║  Clean Sweeps:   {profile.clean_sweeps:>12}                              ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append("║  BADGES                                                      ║")

    for b in profile.badges:
        meta = BADGE_META.get(BadgeType(b.badge_type))
        if meta:
            label = f"  {meta['icon']}  {meta['name']}"
            lines.append(f"║{label:<62}║")

    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append("║  COMPLETED PAIRS                                             ║")

    for p in sorted(profile.completed_pairs, key=lambda x: x.pair_id):
        sweep = "★" if p.clean_sweep else " "
        xp_str = f"+{p.xp_earned:,}"
        label = f"  {sweep} {p.pair_id.split('-',1)[1]:<22} {'★'*p.complexity:<5} {xp_str}"
        lines.append(f"║{label:<62}║")

    lines.append("╚══════════════════════════════════════════════════════════════╝")
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/mnt/sda1/workspace/built/BADGE-SYSTEM")
    from render import render_full_profile
    print(f"\n{BANNER}\n")
    profile = load_profile()
    if not profile.completed_pairs:
        print("Running initial award for all 20 pairs...\n")
        profile = award_all_pairs()
    print()
    print(render_full_profile(profile))

"""
BADGE ENGINE — Rich Display Layer
Inventor & Commissioner: Masked Gaming (@MaskedandDegen)
Builder: Theo (@xxen_bot) — Cyberdyne Unlimited LLC
"""
from __future__ import annotations
import time
from badge_engine import (
    BuilderProfile, BadgeType, BADGE_META, PAIRS_MANIFEST, load_profile
)

# ── Per-pair emoji ─────────────────────────────────────────────────────────────
PAIR_EMOJI = {
    "PAIR-01-PHONEPROOF":   "📱",
    "PAIR-02-ZEROSIGHT":    "🕵️",
    "PAIR-03-MESHPAY":      "🕸️",
    "PAIR-04-REPVEST":      "📈",
    "PAIR-05-SIMCHAIN":     "📡",
    "PAIR-06-SYNTHESHOW":   "🎙️",
    "PAIR-07-ANTIFRAGILE":  "🛡️",
    "PAIR-08-LASTWORD":     "📜",
    "PAIR-09-GHOSTLEARN":   "👁️",
    "PAIR-10-PERPETUUM":    "♾️",
    "PAIR-11-PRIVTAX":      "🔒",
    "PAIR-12-BIOPROOF":     "🧬",
    "PAIR-13-AGENTMARKET":  "🤖",
    "PAIR-14-BTCNATIVE":    "₿",
    "PAIR-15-FULLWATCH":    "🔭",
    "PAIR-16-GHOSTFINAL":   "👻",
    "PAIR-17-QCACHE":       "⚛️",
    "PAIR-18-STUDIOPIPE":   "🎬",
    "PAIR-19-REPFEED":      "🏷️",
    "PAIR-20-DEADCLOAK":    "🕯️",
}

# ── Complexity display ─────────────────────────────────────────────────────────
def stars(n: int) -> str:
    filled = "⭐" * n
    empty  = "☆" * (5 - n)
    return filled + empty

# ── XP tier label ──────────────────────────────────────────────────────────────
def xp_tier(total_xp: int) -> tuple[str, str]:
    if total_xp >= 100_000: return ("👑", "LEGENDARY")
    if total_xp >=  50_000: return ("💎", "ELITE")
    if total_xp >=  36_000: return ("🔥", "MASTER")
    if total_xp >=  20_000: return ("⚡", "EXPERT")
    if total_xp >=  10_000: return ("🌟", "ADVANCED")
    if total_xp >=   5_000: return ("✨", "SKILLED")
    return ("🌱", "BUILDER")

# ── Badge rows ─────────────────────────────────────────────────────────────────
def badge_row(badge_type: str, awarded_at: float) -> str:
    try:
        meta = BADGE_META[BadgeType(badge_type)]
    except (KeyError, ValueError):
        return ""
    dt = time.strftime("%Y-%m-%d", time.localtime(awarded_at))
    return f"  {meta['icon']}  {meta['name']:<22}  {meta['desc']:<36}  {dt}"

# ── Locked badges (not yet earned) ────────────────────────────────────────────
def locked_badge_row(badge_type: BadgeType) -> str:
    meta = BADGE_META[badge_type]
    return f"  🔒  {meta['name']:<22}  {meta['desc']:<36}  (locked)"

# ── Full profile card ─────────────────────────────────────────────────────────
def render_full_profile(profile: BuilderProfile) -> str:
    W = 72
    tier_icon, tier_name = xp_tier(profile.total_xp)
    earned_types = {b.badge_type for b in profile.badges}
    all_types    = [bt.value for bt in BadgeType]
    locked_types = [bt for bt in BadgeType if bt.value not in earned_types]

    lines = []
    def box(text="", fill="─", left="║", right="║"):
        if text == "":
            lines.append(f"{left}{fill * (W-2)}{right}")
        else:
            pad = W - 2 - len(text)
            lines.append(f"{left} {text}{' ' * (pad-1)}{right}")

    def divider(l="╠", r="╣"):
        lines.append(f"{l}{'═' * (W-2)}{r}")

    # ── Header ─────────────────────────────────────────────────────────────────
    lines.append(f"╔{'═' * (W-2)}╗")
    box(f"🏗️   C Y B E R D Y N E   B U I L D E R   P R O F I L E")
    box(f"     Masked Gaming  ·  @MaskedandDegen")
    divider()
    box(f"💼  Wallet:  EFCfT1VrW9dHHQKauc3XUmjdDYBMcoEwQELVFS5uxNAB")
    divider()

    # ── Tier & XP ──────────────────────────────────────────────────────────────
    box(f"{tier_icon}  RANK: {tier_name}   ·   {profile.total_xp:,} XP TOTAL")
    box()
    box(f"  📦  Pairs Complete:  {profile.pairs_complete:>3} / 20       🔧  Bugs Fixed:    {profile.bugs_fixed_total}")
    box(f"  🛠️   Tools Built:    {profile.tools_built:>3}              👻  Clean Sweeps:  {profile.clean_sweeps}")
    divider()

    # ── Earned badges ──────────────────────────────────────────────────────────
    box(f"🏅  BADGES EARNED  ({len(profile.badges)} / {len(list(BadgeType))})")
    box("", fill="─")
    for b in profile.badges:
        row = badge_row(b.badge_type, b.awarded_at)
        if row:
            box(row)
    if locked_types:
        box()
        box(f"🔒  LOCKED  ({len(locked_types)} remaining)")
        box("", fill="─")
        for bt in locked_types:
            box(locked_badge_row(bt))
    divider()

    # ── Completed pairs ────────────────────────────────────────────────────────
    box(f"✅  COMPLETED PAIRS  ({profile.pairs_complete}/20)")
    box("", fill="─")
    for p in sorted(profile.completed_pairs, key=lambda x: x.pair_id):
        icon  = PAIR_EMOJI.get(p.pair_id, "📦")
        sweep = "🧹" if p.clean_sweep else "  "
        xp_s  = f"+{p.xp_earned:,} XP"
        short = p.pair_id.replace("PAIR-","").split("-",1)[1]
        row   = f"  {icon}  {short:<18}  {stars(p.complexity)}  {xp_s:>12}  {sweep}"
        box(row)

    # ── Footer ─────────────────────────────────────────────────────────────────
    lines.append(f"╠{'═' * (W-2)}╣")
    box(f"🤖  Builder: Theo (@xxen_bot)  ·  Cyberdyne Unlimited LLC")
    box(f"⛓️   Chain: X1 Mainnet  ·  Access: Masked Gaming + Jack ONLY")
    lines.append(f"╚{'═' * (W-2)}╝")

    return "\n".join(lines)

# ── Award announcement card ───────────────────────────────────────────────────
def render_award_announcement(pair_id: str, xp_breakdown: dict,
                               new_badges: list) -> str:
    meta  = PAIRS_MANIFEST.get(pair_id, {})
    icon  = PAIR_EMOJI.get(pair_id, "📦")
    name  = meta.get("name", pair_id)
    comp  = meta.get("complexity", 0)
    lines = []
    lines.append(f"")
    lines.append(f"{'─'*50}")
    lines.append(f"  {icon}  PAIR COMPLETE:  {name}")
    lines.append(f"  {stars(comp)}  Complexity {comp}/5")
    lines.append(f"{'─'*50}")
    lines.append(f"  💰  Base XP:           +{xp_breakdown['base']:,}")
    if xp_breakdown['complexity_bonus']:
        lines.append(f"  ⭐  Complexity bonus:  +{xp_breakdown['complexity_bonus']:,}")
    if xp_breakdown['bugfix_bonus']:
        lines.append(f"  🔧  Bug-fix bonus:     +{xp_breakdown['bugfix_bonus']:,}")
    if xp_breakdown['clean_sweep_bonus']:
        lines.append(f"  🧹  Clean sweep bonus: +{xp_breakdown['clean_sweep_bonus']:,}")
    lines.append(f"  {'─'*30}")
    lines.append(f"  🏆  TOTAL:             +{xp_breakdown['total']:,} XP")
    if new_badges:
        lines.append(f"")
        lines.append(f"  🎉  BADGES UNLOCKED:")
        for b in new_badges:
            meta_b = BADGE_META.get(BadgeType(b.badge_type))
            if meta_b:
                lines.append(f"      {meta_b['icon']}  {meta_b['name']}  —  {meta_b['desc']}")
    lines.append(f"{'─'*50}")
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/mnt/sda1/workspace/built/BADGE-SYSTEM")
    profile = load_profile()
    print(render_full_profile(profile))

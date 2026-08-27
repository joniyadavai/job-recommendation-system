"""
components/animations.py
CSS Keyframe Animations, Progress Transitions, and Interactive Micro-effects.
"""

ANIMATION_CSS = """
<style>
/* ── Keyframe Definitions ──────────────────────────────────────── */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}

@keyframes heroScaleIn {
    0%   { opacity: 0; transform: scale(0.96) translateY(14px); }
    100% { opacity: 1; transform: scale(1)    translateY(0); }
}

@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 0 rgba(56, 189, 248, 0); }
    50%       { box-shadow: 0 0 18px rgba(56, 189, 248, 0.45); }
}

@keyframes badgePop {
    0%   { transform: scale(0.85); opacity: 0; }
    60%  { transform: scale(1.07); }
    100% { transform: scale(1);    opacity: 1; }
}

@keyframes progressFill {
    from { width: 0%; }
}

@keyframes shimmer {
    0%   { background-position: -200% 0; }
    100% { background-position:  200% 0; }
}

/* ── Entrance Animations ────────────────────────────────────────── */
.top-match-hero {
    animation: heroScaleIn 0.5s cubic-bezier(0.16, 1, 0.3, 1) both;
}

.job-card {
    animation: fadeInUp 0.4s ease-out both;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.job-card:hover {
    transform: translateY(-5px);
    border-color: rgba(56, 189, 248, 0.55) !important;
    box-shadow: 0 14px 32px -4px rgba(0, 0, 0, 0.28), 0 0 18px rgba(56, 189, 248, 0.15);
}

/* ── Skill Chip Interactions ─────────────────────────────────────── */
.skill-chip {
    display: inline-flex;
    align-items: center;
    cursor: default;
    transition: transform 0.2s ease, filter 0.2s ease, box-shadow 0.2s ease;
}

.skill-chip:hover {
    transform: scale(1.08) translateY(-1px);
    filter: brightness(1.2);
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

/* ── Animated Score Bar ──────────────────────────────────────────── */
.match-bar-fill {
    animation: progressFill 0.9s cubic-bezier(0.4, 0, 0.2, 1) both;
}

/* ── Top Match Badge Glow ────────────────────────────────────────── */
.top-match-badge {
    animation: badgePop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1) both, pulseGlow 3s 0.5s infinite ease-in-out;
}

/* ── Section Box Entrance ────────────────────────────────────────── */
.section-box {
    animation: fadeInUp 0.35s ease-out both;
}

/* ── Hero Header Subtle Shimmer Accent ───────────────────────────── */
.hero-header::after {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 50%;
    height: 200%;
    background: linear-gradient(135deg, transparent 0%, rgba(56,189,248,0.04) 50%, transparent 100%);
    pointer-events: none;
}

/* ── Responsive / Mobile Narrow Layout ──────────────────────────── */
@media (max-width: 768px) {
    .hero-header {
        padding: 18px 20px !important;
    }
    .hero-header h1 {
        font-size: 1.6rem !important;
    }
    .top-match-hero {
        padding: 20px !important;
    }
    .top-match-score {
        font-size: 2.2rem !important;
    }
    .job-card {
        padding: 16px !important;
    }
    .main .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
}
</style>
"""

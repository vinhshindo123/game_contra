"""
Effects module for CONTRA: HỒNG THỦY KÝ SINH.
Horror visual effects: glitch, hallucination, jumpscare, blood, parasites.
"""

from backend.effects.screen_glitch import ScreenGlitch
from backend.effects.blood_splatter import BloodSplatter
from backend.effects.hallucination import HallucinationSpawner
from backend.effects.jumpscare import JumpScareManager
from backend.effects.parasite_overlay import ParasiteBugOverlay
from backend.effects.death_effect import DeathEffect

__all__ = [
    "ScreenGlitch",
    "BloodSplatter",
    "HallucinationSpawner",
    "JumpScareManager",
    "ParasiteBugOverlay",
    "DeathEffect",
]
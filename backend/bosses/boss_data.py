"""
Boss Data for CONTRA: HỒNG THỦY KÝ SINH.
Centralized boss stats and configurations.
"""

from dataclasses import dataclass
from typing import Dict, List

from backend.config import StageID


@dataclass
class BossData:
    """Configuration data for a boss."""
    boss_id: int
    name: str
    stage_id: int
    hp: int
    total_phases: int
    score: int
    width: int
    height: int
    animation_frames: int
    animation_fps: float
    phase_thresholds: List[float]  # HP percentages for phase changes
    guaranteed_drops: List[str]
    random_drops: Dict[str, float]
    jump_scare_phase: int  # Phase when jump-scare triggers
    description: str
    intro_text: str  # Text shown when boss appears


class BossDatabase:
    """Central database of all boss configurations."""
    
    _bosses: Dict[int, BossData] = {
        1: BossData(
            boss_id=1,
            name="Trực Thăng Nhiễm Nấm",
            stage_id=1,
            hp=50,
            total_phases=2,
            score=1000,
            width=256,
            height=128,
            animation_frames=3,
            animation_fps=4.0,
            phase_thresholds=[0.5],
            guaranteed_drops=["M"],
            random_drops={"S": 0.5, "B": 0.3},
            jump_scare_phase=0,  # Jump-scare after boss death (in stage)
            description="Trực thăng quân sự bị nấm Miasma xâm chiếm. Cánh quạt biến thành xúc tu thịt.",
            intro_text="CẢNH BÁO: Trực thăng nhiễm nấm đang tiến đến!",
        ),
        2: BossData(
            boss_id=2,
            name="Xe Tăng Nhện",
            stage_id=2,
            hp=80,
            total_phases=3,
            score=2000,
            width=256,
            height=128,
            animation_frames=3,
            animation_fps=4.0,
            phase_thresholds=[0.66, 0.33],
            guaranteed_drops=["F"],
            random_drops={"L": 0.5, "B": 0.4},
            jump_scare_phase=2,
            description="Xe tăng 4 chân với khuôn mặt người trên thân. Máu chảy từ các khớp nối.",
            intro_text="XE TĂNG NHỆN đã thức tỉnh! Những khuôn mặt đang kêu cứu...",
        ),
        3: BossData(
            boss_id=3,
            name="Khối Thịt Ký Sinh",
            stage_id=3,
            hp=100,
            total_phases=2,
            score=3000,
            width=256,
            height=128,
            animation_frames=3,
            animation_fps=3.0,
            phase_thresholds=[0.4],
            guaranteed_drops=["R"],
            random_drops={"C": 0.15, "B": 0.3},
            jump_scare_phase=1,
            description="Khối thịt khổng lồ ghép từ xác lính. Liên tục sinh ra bọ ký sinh.",
            intro_text="KHỐI THỊT đang trỗi dậy từ đầm lầy. Đừng để bọ bám vào mặt!",
        ),
        4: BossData(
            boss_id=4,
            name="Tay Đập Đôi",
            stage_id=4,
            hp=120,
            total_phases=2,
            score=4000,
            width=256,
            height=128,
            animation_frames=3,
            animation_fps=6.0,
            phase_thresholds=[0.5],
            guaranteed_drops=["S"],
            random_drops={"X": 0.2, "R": 0.5, "B": 0.3},
            jump_scare_phase=0,  # Jump-scare before boss room
            description="Hai cánh tay robot khổng lồ dính đầy máu. Đập tan mọi thứ.",
            intro_text="TAY ĐẬP ĐÔI đang vận hành! Né những cú đập chết người!",
        ),
        5: BossData(
            boss_id=5,
            name="Tim Tổ Ong",
            stage_id=5,
            hp=200,
            total_phases=3,
            score=10000,
            width=256,
            height=128,
            animation_frames=3,
            animation_fps=2.0,
            phase_thresholds=[0.66, 0.33],
            guaranteed_drops=["X", "C"],
            random_drops={"C": 0.3},
            jump_scare_phase=3,
            description="Trái tim khổng lồ của Red Talon. Có thể sao chép cử chỉ của bạn.",
            intro_text="TIM TỔ ONG... Nó đang nhìn bạn. ĐỪNG CỬ ĐỘNG!",
        ),
    }
    
    @classmethod
    def get_boss_data(cls, stage_id: int) -> BossData:
        """
        Get boss configuration for a stage.
        
        Args:
            stage_id: Stage number (1-5)
            
        Returns:
            BossData for that stage's boss
        """
        return cls._bosses.get(stage_id, cls._bosses[1])
    
    @classmethod
    def get_all_bosses(cls) -> Dict[int, BossData]:
        """Get all boss configurations."""
        return cls._bosses.copy()
    
    @classmethod
    def get_boss_names(cls) -> Dict[int, str]:
        """Get boss names by stage."""
        return {stage_id: data.name for stage_id, data in cls._bosses.items()}
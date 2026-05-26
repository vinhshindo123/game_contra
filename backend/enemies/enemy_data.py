"""
Enemy Data for CONTRA: HỒNG THỦY KÝ SINH.
Centralized enemy stats, drop tables, and configuration.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from backend.config import EnemyType


@dataclass
class EnemyData:
    """Configuration data for an enemy type."""
    enemy_type: EnemyType
    name: str
    hp: int
    speed: float
    damage: int
    score: int
    width: int
    height: int
    aggro_range: float
    attack_range: float
    attack_cooldown: float
    animation_frames: int
    animation_fps: float
    drop_table: Dict[str, float]
    description: str
    stages: List[int]  # Which stages this enemy appears in


class EnemyDatabase:
    """Central database of all enemy configurations."""
    
    _enemies: Dict[EnemyType, EnemyData] = {
        EnemyType.SOLDIER: EnemyData(
            enemy_type=EnemyType.SOLDIER,
            name="Lính Red Talon",
            hp=2,
            speed=2.0,
            damage=1,
            score=100,
            width=48,
            height=48,
            aggro_range=350.0,
            attack_range=200.0,
            attack_cooldown=1.5,
            animation_frames=3,
            animation_fps=6.0,
            drop_table={"M": 0.15, "S": 0.05, "C": 0.005},
            description="Lính cơ bản của Red Talon, đã bị nấm Miasma ăn mòn một phần.",
            stages=[1, 2, 4, 5],
        ),
        EnemyType.SPIDER_BOT: EnemyData(
            enemy_type=EnemyType.SPIDER_BOT,
            name="Robot Nhện",
            hp=3,
            speed=3.0,
            damage=1,
            score=200,
            width=48,
            height=48,
            aggro_range=400.0,
            attack_range=150.0,
            attack_cooldown=2.0,
            animation_frames=4,
            animation_fps=8.0,
            drop_table={"L": 0.05, "F": 0.05, "B": 0.03},
            description="Robot 6 chân với khuôn mặt người gắn trên lưng.",
            stages=[2, 4],
        ),
        EnemyType.WHISPERER: EnemyData(
            enemy_type=EnemyType.WHISPERER,
            name="Người Thì Thầm",
            hp=5,
            speed=1.0,
            damage=0,  # Indirect damage via infection
            score=300,
            width=64,
            height=64,
            aggro_range=300.0,
            attack_range=250.0,
            attack_cooldown=3.0,
            animation_frames=3,
            animation_fps=4.0,
            drop_table={"C": 0.03, "B": 0.05},
            description="Sinh vật không mặt, chỉ có miệng. Sóng âm gây nhiễu và tăng nhiễm khuẩn.",
            stages=[2],
        ),
        EnemyType.ZOMBIE: EnemyData(
            enemy_type=EnemyType.ZOMBIE,
            name="Xác Sống",
            hp=1,
            speed=1.5,
            damage=1,
            score=50,
            width=48,
            height=48,
            aggro_range=200.0,
            attack_range=40.0,
            attack_cooldown=2.0,
            animation_frames=3,
            animation_fps=4.0,
            drop_table={"M": 0.10, "C": 0.005},
            description="Xác chết bị nấm điều khiển. Phun độc khi đến gần.",
            stages=[1, 3],
        ),
        EnemyType.PARASITE_BUG: EnemyData(
            enemy_type=EnemyType.PARASITE_BUG,
            name="Bọ Ký Sinh",
            hp=1,
            speed=5.0,
            damage=0,  # Attaches to player's face
            score=25,
            width=32,
            height=32,
            aggro_range=500.0,
            attack_range=30.0,
            attack_cooldown=1.0,
            animation_frames=2,
            animation_fps=12.0,
            drop_table={},  # No drops
            description="Bọ ký sinh bay vào mặt. Phải vẩy tay để hất ra!",
            stages=[3, 5],
        ),
        EnemyType.TURRET: EnemyData(
            enemy_type=EnemyType.TURRET,
            name="Tháp Súng",
            hp=4,
            speed=0.0,  # Stationary
            damage=2,
            score=150,
            width=32,
            height=32,
            aggro_range=400.0,
            attack_range=400.0,
            attack_cooldown=1.0,
            animation_frames=2,
            animation_fps=4.0,
            drop_table={"M": 0.20, "R": 0.08},
            description="Tháp súng tự động. Đứng yên, bắn liên tục.",
            stages=[1, 2, 4, 5],
        ),
        EnemyType.STITCHED_WORKER: EnemyData(
            enemy_type=EnemyType.STITCHED_WORKER,
            name="Công Nhân Khâu Miệng",
            hp=3,
            speed=2.5,
            damage=2,
            score=200,
            width=48,
            height=48,
            aggro_range=300.0,
            attack_range=50.0,
            attack_cooldown=1.5,
            animation_frames=3,
            animation_fps=5.0,
            drop_table={"S": 0.08, "F": 0.05, "B": 0.03},
            description="Công nhân bị khâu miệng. Lao vào cận chiến với vũ khí hàn.",
            stages=[4],
        ),
    }
    
    @classmethod
    def get_enemy_data(cls, enemy_type: EnemyType) -> EnemyData:
        """Get configuration data for an enemy type."""
        return cls._enemies.get(enemy_type, cls._enemies[EnemyType.SOLDIER])
    
    @classmethod
    def get_all_enemies(cls) -> Dict[EnemyType, EnemyData]:
        """Get all enemy configurations."""
        return cls._enemies.copy()
    
    @classmethod
    def get_enemies_for_stage(cls, stage_id: int) -> List[EnemyType]:
        """Get enemy types that appear in a specific stage."""
        return [
            etype for etype, data in cls._enemies.items()
            if stage_id in data.stages
        ]
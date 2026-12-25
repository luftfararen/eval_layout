import sys
import os
import re
import collections
import math
import itertools
from typing import NamedTuple, Optional, List, Tuple, Dict, Any

# --- 定義データ ---
BASE_CHARS = "qwertyuiopasdfghjkl;zxcvbnm,./"

QWERTY_KEYS = [
    "tab",
    "q",
    "w",
    "e",
    "r",
    "t",
    "y",
    "u",
    "i",
    "o",
    "p",
    "bs",
    "caps",
    "a",
    "s",
    "d",
    "f",
    "g",
    "h",
    "j",
    "k",
    "l",
    ";",
    "enter",
    "lshift",
    "z",
    "x",
    "c",
    "v",
    "b",
    "n",
    "m",
    ",",
    ".",
    "/",
    "rshift",
]

# 0: right hand, 1: left hand
LEFT_HAND_MAP = [
    1,
    1,
    1,
    1,
    1,
    1,
    0,
    0,
    0,
    0,
    0,
    0,
    1,
    1,
    1,
    1,
    1,
    1,
    0,
    0,
    0,
    0,
    0,
    0,
    1,
    1,
    1,
    1,
    1,
    1,
    0,
    0,
    0,
    0,
    0,
    0,
]

# 0: pinky, 1: ring, 2: middle, 3: index, 4: thumb
FINGERS_MAP = [
    0,
    0,
    1,
    2,
    3,
    3,
    3,
    3,
    2,
    1,
    0,
    0,
    0,
    0,
    1,
    2,
    3,
    3,
    3,
    3,
    2,
    1,
    0,
    0,
    0,
    0,
    1,
    2,
    3,
    3,
    3,
    3,
    2,
    1,
    0,
    0,
]

ROW_MAP = {
    "q": 0,
    "w": 0,
    "e": 0,
    "r": 0,
    "t": 0,
    "y": 0,
    "u": 0,
    "i": 0,
    "o": 0,
    "p": 0,
    "a": 1,
    "s": 1,
    "d": 1,
    "f": 1,
    "g": 1,
    "h": 1,
    "j": 1,
    "k": 1,
    "l": 1,
    ";": 1,
    "z": 2,
    "x": 2,
    "c": 2,
    "v": 2,
    "b": 2,
    "n": 2,
    "m": 2,
    ",": 2,
    ".": 2,
    "/": 2,
}

# 物理キーボードの相対座標 (X, Y) ※計算モード用
# 行のズレ(Stagger)を考慮しています
KEY_COORDS = {
    "q": (0, 0),
    "w": (1, 0),
    "e": (2, 0),
    "r": (3, 0),
    "t": (4, 0),
    "y": (5, 0),
    "u": (6, 0),
    "i": (7, 0),
    "o": (8, 0),
    "p": (9, 0),
    "a": (0.25, 1),
    "s": (1.25, 1),
    "d": (2.25, 1),
    "f": (3.25, 1),
    "g": (4.25, 1),
    "h": (5.25, 1),
    "j": (6.25, 1),
    "k": (7.25, 1),
    "l": (8.25, 1),
    ";": (9.25, 1),
    "z": (0.75, 2),
    "x": (1.75, 2),
    "c": (2.75, 2),
    "v": (3.75, 2),
    "b": (4.75, 2),
    "n": (5.75, 2),
    "m": (6.75, 2),
    ",": (7.75, 2),
    ".": (8.75, 2),
    "/": (9.75, 2),
    # 特殊キーはホームポジションから遠い位置として仮置
    "tab": (-1, 0),
    "caps": (-1, 1),
    "lshift": (-1, 2),
    "bs": (10, 0),
    "enter": (10, 1),
    "rshift": (10, 2),
}

# --- デフォルトのCOST_MATRIX (変更なし) ---
DEFAULT_COST_MATRIX = {
    "q": [40, 20, 25, 15, 20, 30, 50, 50, 40, 25, 15, 30, 90, 70, 50, 50, 30, 40],
    "p": [25, 30, 15, 25, 20, 40, 35, 15, 25, 40, 50, 45, 40, 50, 50, 50, 70, 90],
    "w": [30, 50, 15, 15, 10, 25, 40, 50, 40, 25, 10, 25, 60, 70, 60, 50, 20, 40],
    "o": [30, 25, 15, 20, 50, 20, 25, 10, 25, 40, 50, 40, 40, 50, 50, 60, 70, 85],
    "e": [40, 30, 20, 10, 20, 30, 40, 35, 40, 20, 10, 25, 60, 60, 40, 40, 20, 40],
    "i": [30, 25, 10, 20, 40, 40, 20, 10, 20, 40, 35, 40, 30, 50, 40, 50, 60, 85],
    "r": [40, 35, 20, 20, 10, 30, 40, 30, 35, 20, 20, 30, 55, 50, 40, 40, 40, 60],
    "u": [35, 20, 10, 30, 40, 40, 30, 20, 30, 40, 30, 40, 40, 50, 50, 60, 60, 80],
    "t": [30, 35, 25, 25, 25, 30, 40, 35, 40, 30, 40, 35, 50, 50, 60, 60, 50, 50],
    "y": [30, 20, 25, 25, 25, 25, 50, 45, 40, 40, 35, 45, 70, 60, 60, 60, 60, 90],
    "a": [50, 50, 50, 15, 20, 40, 30, 10, 20, 10, 10, 30, 50, 40, 30, 30, 20, 40],
    ";": [50, 30, 15, 50, 50, 60, 20, 10, 10, 20, 10, 30, 25, 25, 30, 40, 40, 70],
    "s": [50, 55, 40, 30, 20, 40, 35, 20, 15, 10, 10, 20, 35, 50, 40, 35, 20, 40],
    "l": [50, 40, 30, 40, 55, 50, 20, 10, 10, 15, 20, 40, 15, 20, 30, 40, 60, 70],
    "d": [60, 55, 35, 20, 30, 45, 40, 25, 20, 10, 10, 15, 35, 45, 30, 20, 20, 30],
    "k": [50, 30, 20, 35, 55, 60, 15, 10, 10, 20, 25, 40, 20, 25, 25, 40, 45, 70],
    "f": [50, 50, 30, 10, 35, 45, 40, 20, 20, 12, 10, 30, 35, 40, 40, 25, 25, 30],
    "j": [50, 30, 10, 30, 50, 50, 30, 10, 12, 20, 20, 40, 25, 25, 30, 40, 50, 60],
    "g": [50, 50, 40, 20, 35, 30, 50, 25, 30, 20, 30, 10, 60, 50, 45, 40, 30, 25],
    "h": [30, 20, 15, 30, 55, 50, 10, 30, 18, 30, 25, 45, 25, 30, 30, 40, 60, 70],
    "z": [70, 80, 50, 25, 35, 50, 30, 20, 20, 20, 10, 20, 40, 40, 30, 20, 20, 40],
    "/": [60, 50, 25, 60, 80, 70, 40, 15, 15, 50, 40, 50, 20, 10, 15, 20, 20, 50],
    "x": [60, 70, 60, 45, 55, 60, 40, 45, 40, 30, 30, 25, 40, 20, 20, 10, 10, 20],
    ".": [60, 50, 40, 50, 80, 60, 25, 20, 30, 30, 45, 60, 20, 10, 10, 20, 30, 50],
    "c": [65, 70, 45, 50, 40, 60, 45, 45, 30, 30, 35, 25, 40, 15, 15, 15, 15, 20],
    ",": [60, 50, 45, 50, 80, 60, 40, 25, 30, 35, 45, 60, 20, 15, 15, 20, 30, 70],
    "v": [60, 55, 40, 30, 45, 50, 40, 25, 25, 15, 20, 25, 40, 25, 20, 15, 10, 30],
    "m": [50, 40, 40, 50, 70, 60, 30, 20, 20, 25, 30, 35, 30, 10, 10, 30, 25, 50],
    "b": [70, 65, 50, 35, 70, 60, 60, 30, 30, 15, 35, 30, 50, 25, 30, 25, 30, 10],
    "n": [55, 45, 20, 40, 70, 70, 30, 30, 10, 30, 30, 60, 10, 30, 25, 30, 25, 60],
    "lshift": [60, 50, 40, 30, 35, 40, 50, 40, 20, 15, 10, 25, 20, 20, 30, 20, 15, 25],
    "rshift": [70, 60, 70, 80, 90, 90, 60, 50, 60, 70, 70, 70, 50, 40, 50, 40, 50, 20],
    "tab": [60, 50, 50, 60, 60, 60, 40, 30, 30, 50, 40, 60, 30, 20, 20, 10, 0, 30],
    "caps": [60, 50, 50, 60, 60, 60, 40, 30, 30, 50, 40, 60, 30, 20, 20, 10, 0, 30],
    "bs": [60, 50, 50, 60, 60, 60, 40, 30, 30, 50, 40, 60, 30, 20, 20, 10, 0, 30],
    "enter": [60, 50, 50, 60, 60, 60, 40, 30, 30, 50, 40, 60, 30, 20, 20, 10, 0, 30],
}

COL_MAP = {
    "q": 0,
    "w": 1,
    "e": 2,
    "r": 3,
    "t": 4,
    "y": 5,
    "u": 6,
    "i": 7,
    "o": 8,
    "p": 9,
    "a": 0,
    "s": 1,
    "d": 2,
    "f": 3,
    "g": 4,
    "h": 5,
    "j": 6,
    "k": 7,
    "l": 8,
    ";": 9,
    "z": 0,
    "x": 1,
    "c": 2,
    "v": 3,
    "b": 4,
    "n": 5,
    "m": 6,
    ",": 7,
    ".": 8,
    "/": 9,
}


class DpState(NamedTuple):
    finger_pos: Tuple[Optional[str], ...]
    last_hand: Optional[int]
    last_finger: Optional[int]
    last_last_finger: Optional[int]
    last_base_key: Optional[str]
    same_hand_count: int


class PathNode:
    __slots__ = [
        "cost",
        "count",
        "comps",
        "logs",
        "prev",
        "history",
        "coms",
        "hand_history",
    ]

    def __init__(
        self,
        cost: float,
        count: int,
        comps: Tuple[float, ...],
        logs: List[str],
        prev: Optional["PathNode"],
        history: Tuple[Tuple[int, int, str], ...] = (),
        coms: Optional[Dict[int, Tuple[float, float]]] = None,
        hand_history: Optional[Dict[int, List[Tuple[float, float]]]] = None,
    ):
        self.cost = cost
        self.count = count
        self.comps = comps
        self.logs = logs
        self.prev = prev
        self.history = history
        self.coms = coms if coms is not None else {1: (1.5, 1.0), 0: (7.5, 1.0)}
        self.hand_history = hand_history if hand_history is not None else {1: [], 0: []}


from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass
class CalibrationProfile:
    finger_dynamic_weights: Dict[int, Dict[int, float]] = field(
        default_factory=lambda: {
            1: {0: 1.9, 1: 1.6, 2: 1.2, 3: 1.0, 4: 1.0},  # Left hand
            0: {0: 2.2, 1: 1.8, 2: 1.2, 3: 1.0, 4: 1.0},  # Right hand
        }
    )
    # 静的コスト用ウェイトテーブル (上段・中段・下段 × 各指/列)
    # 仕様書第3章: 上段(Row 0), 中段(Row 1), 下段(Row 2)
    # col 0: 左小, 1: 左薬, 2: 左中, 3: 左人外, 4: 左人内, 5: 右人内, 6: 右人外, 7: 右中, 8: 右薬, 9: 右小
    static_weights: List[List[float]] = field(
        default_factory=lambda: [
            [2.0, 1.8, 1.3, 1.4, 2.0, 2.0, 1.4, 1.3, 1.8, 2.0],  # 上段 (Row 0)
            [1.5, 1.4, 1.2, 1.1, 1.5, 1.5, 1.1, 1.2, 1.4, 1.6],  # 中段 (Row 1)
            [2.2, 2.0, 1.5, 1.3, 1.6, 1.6, 1.3, 1.5, 2.0, 2.2],  # 下段 (Row 2)
        ]
    )
    base_cost_multiplier: float = 20.0  # (Static寄与率半減: 元40.0)
    base_overhead: float = 2.5  # (仕様書3章 BaseOverhead = 2.5)
    ligature_penalty_factor: float = 0
    tendon_threshold: float = 0.5
    flexion_penalty: float = 8.0
    hand_split_multiplier: float = 4.0  # (HandSplit寄与率2倍: 元2.0)
    sfb_base_penalty: float = 30.0  # 元30.0
    sfb_dist_multiplier: float = 100.0  # (SFB寄与度2倍: 元50.0)
    sfs_multiplier: float = 0.35  # (SFS寄与度: 現在の0.7から50%へ半減 = 0.35)
    scissor_penalty: float = 24.0  # 12.0 * 2
    row_jump_penalty: float = 30.0  # 15.0 * 2
    redirect_multiplier: float = 0.1
    redirect_max_clamp: float = 15.0
    roll_inward_base: float = 10.0
    roll_outward_base: float = 7.0
    roll_dist_decay: float = 2.0
    roll_pair_weights: Dict[Tuple[int, int], float] = field(
        default_factory=lambda: {
            (2, 3): 1.4,  # 中指・人差し指 (最も容易・滑らか)
            (1, 3): 1.1,  # 薬指・人差し指 (飛びロール)
            (1, 2): 1.0,  # 薬指・中指 (標準)
            (0, 3): 0.9,  # 小指・人差し指 (2本飛びロール)
            (0, 2): 0.8,  # 小指・中指 (1本飛びロール)
            (0, 1): 0.7,  # 小指・薬指 (腱干渉により器用さが低い)
        }
    )
    # --- v0.92 追加: 36種アルペジオ分類・生体特性パラメータ ---
    # 薬指(1)を先に接地・固定して内側(2,3)へ振り出すアンカー効果のボーナス乗数
    ring_anchor_inward_mult: float = 1.15
    # 内側(2,3)から薬指(1)へ着地する際の腱結合ブレーキ（ロール軽減率の減衰）
    ring_landing_outward_mult: float = 0.80
    # 異段・非隣接ロール（小指・薬指起点）の共収縮ペナルティ（Tendon へ計上）
    skip_roll_co_contraction_penalty: float = 3.0
    # 同段・非隣接（指飛ばし: sf, lj, ;j, af 等）の連動抑制コスト割増係数（割引抑制）
    skip_same_row_coupling_mult: float = 1.15
    # 34種アルペジオ基準テーブル（右手19種・左手15種、4分類準拠）
    arpeggio_34_pairs: Dict[int, set] = field(
        default_factory=lambda: {
            0: {  # 右手 (19種)
                ("j", "k"), ("k", "j"), ("l", "k"), ("o", "i"), ("i", "o"), ("u", "i"), ("i", "u"),
                ("i", "j"), ("j", "i"), ("k", "m"), ("m", "k"), ("k", "n"), ("n", "k"),
                ("o", "j"), ("l", "m"), (";", "m"), (";", "i"),
                ("l", "j"), (";", "j"),
            },
            1: {  # 左手 (15種)
                ("f", "d"), ("d", "f"), ("s", "d"), ("r", "e"), ("e", "r"), ("w", "e"), ("e", "w"),
                ("e", "f"), ("f", "e"), ("d", "v"), ("v", "d"),
                ("w", "f"), ("a", "e"),
                ("s", "f"), ("a", "f"),
            },
        }
    )
    fatigue_curve: List[float] = field(
        default_factory=lambda: [1.0, 1.01, 1.025, 1.05, 1.09]
    )
    ema_alpha_fast: float = 0.55
    ema_alpha_slow: float = 0.25
    ema_dist_threshold: float = 1.5
    hold_penalty: float = 2.0
    thumb_interference_penalty: float = 5.0


def get_profile(name: str) -> CalibrationProfile:
    name = name.lower()
    profile = CalibrationProfile()
    if name == "gaming":
        pass  # Add overrides in future
    return profile


def calculate_move_cost(
    prev_state: Tuple[float, float, int, int],
    curr_state: Tuple[float, float, int, int],
    phys_coords_prev: Optional[Tuple[float, float]] = None,
    phys_coords_curr: Optional[Tuple[float, float]] = None,
    cmc_coords: Optional[Tuple[float, float]] = None,
) -> Tuple[float, dict]:
    """
    生体力学的な関節角度ベースの Move（移動コスト）モデル計算関数。

    入力:
        prev_state: (X_grid_prev, Y_grid_prev, Finger_prev, Hand_prev)
        curr_state: (X_grid_curr, Y_grid_curr, Finger_curr, Hand_curr)
        phys_coords_prev: オプション (x, y) 物理座標（親指極座標用）
        phys_coords_curr: オプション (x, y) 物理座標（親指極座標用）
        cmc_coords: オプション (x, y) CMC関節座標（親指極座標用）

    出力:
        (C_move, C_angle_breakdown)
        C_angle_breakdown = {
            'flex': float,
            'extend': float,
            'abduction': float,
            'adduction': float,
            'vertical': float,
        }
    """
    x_grid_prev, y_grid_prev, finger_prev, hand_prev = prev_state
    x_grid_curr, y_grid_curr, finger_curr, hand_curr = curr_state

    empty_breakdown = {
        "flex": 0.0,
        "extend": 0.0,
        "abduction": 0.0,
        "adduction": 0.0,
        "vertical": 0.0,
    }

    # 同一キー連続打鍵（かつ同指・同手）の場合
    if (
        x_grid_prev == x_grid_curr
        and y_grid_prev == y_grid_curr
        and finger_prev == finger_curr
        and hand_prev == hand_curr
    ):
        return 0.0, empty_breakdown

    # 親指 (Finger 4) のフォールバック
    if finger_curr == 4:
        if (
            phys_coords_prev is not None
            and phys_coords_curr is not None
            and cmc_coords is not None
        ):
            x1, y1 = phys_coords_prev
            x2, y2 = phys_coords_curr
            cmc_x, cmc_y = cmc_coords
            r1 = math.sqrt((x1 - cmc_x) ** 2 + (y1 - cmc_y) ** 2)
            th1 = math.atan2(y1 - cmc_y, x1 - cmc_x)
            r2 = math.sqrt((x2 - cmc_x) ** 2 + (y2 - cmc_y) ** 2)
            th2 = math.atan2(y2 - cmc_y, x2 - cmc_x)
            dr = abs(r2 - r1)
            dth = abs(th2 - th1)
            c_thumb = (30.0 * dr + 10.0 * dth) * 40.0
        else:
            dx = x_grid_curr - x_grid_prev
            dy = y_grid_curr - y_grid_prev
            dr = math.sqrt(dx**2 + dy**2)
            c_thumb = (30.0 * dr) * 40.0
        return c_thumb, empty_breakdown

    # 指ごとのニュートラル位置 Y_neutral
    y_neutral = {0: 0.85, 1: 1.10, 2: 1.20, 3: 1.00}

    # 生体力学特性係数
    k_flex = {0: 1.8, 1: 1.4, 2: 1.3, 3: 1.0}
    k_extend = {0: 1.8, 1: 1.0, 2: 1.0, 3: 1.4}
    k_abduction = {0: 2.0, 1: 1.8, 2: 1.4, 3: 1.0}
    k_adduction = {0: 1.2, 1: 1.0, 2: 0.9, 3: 0.8}
    k_vertical = {0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0}

    # 筋力ウェイト (1: 左手, 0: 右手)
    w_strength = {
        1: {0: 1.90, 1: 1.60, 2: 1.20, 3: 1.10},  # 左手
        0: {0: 2.20, 1: 1.80, 2: 1.20, 3: 1.10},  # 右手
    }

    f = finger_curr if finger_curr in [0, 1, 2, 3] else 3

    # Y方向（屈曲、伸展、垂直）
    dtheta_flex = max(0.0, y_grid_curr - y_neutral[f])
    dtheta_extend = max(0.0, y_neutral[f] - y_grid_curr)
    dtheta_vertical = abs(y_grid_curr - y_grid_prev)

    # X方向（外転、内転）: 左手 (hand_curr == 1) は x_sign = +1, 右手 (hand_curr == 0) は x_sign = -1
    x_sign = 1.0 if hand_curr == 1 else -1.0
    dx = x_grid_curr - x_grid_prev
    dtheta_abduction = max(0.0, x_sign * dx)
    dtheta_adduction = max(0.0, -x_sign * dx)

    breakdown = {
        "flex": k_flex[f] * dtheta_flex,
        "extend": k_extend[f] * dtheta_extend,
        "abduction": k_abduction[f] * dtheta_abduction,
        "adduction": k_adduction[f] * dtheta_adduction,
        "vertical": k_vertical[f] * dtheta_vertical,
    }

    c_angle = sum(breakdown.values())

    # 弱めた距離成分 D_approx
    dy = y_grid_curr - y_grid_prev
    d_approx = math.sqrt((1.3 * dx) ** 2 + dy**2)

    # Move寄与率 計40倍 (alpha: 8.0 -> 16.0, beta: 24.0 -> 48.0)
    alpha = 16.0
    beta = 48.0
    c_move = w_strength.get(hand_curr, w_strength[0])[f] * (
        alpha * d_approx + beta * c_angle
    )

    return c_move, breakdown


class TypingCostCalculator:
    def __init__(
        self,
        layout: str,
        verbose: bool = False,
        cost_mode: str = "default",
        board_mode: str = "row_staggered",
        angle_of_approach: float = 15.0,
        profile_name: str = "biomechanical",
        name: str = "",
        silent: bool = False,
    ):
        self.name = name
        self.profile = get_profile(profile_name)
        self.verbose = verbose
        self.silent = silent
        self.cost_mode = cost_mode
        self.board_mode = board_mode
        self.angle_of_approach = angle_of_approach
        self.layout_map = collections.defaultdict(list)
        self.base_keys_left, self.base_keys_right = [], []

        # 親指 CMC関節座標と極座標ウェイト
        self.cmc_coords = {1: (3.5, 4.5), 0: (6.5, 4.5)}  # 1:Left, 0:Right
        self.thumb_polar_weights = {"r": 30.0, "theta": 10.0}

        # 腱の連動ペナルティパラメータ
        self.tendon_params = {
            (0, 1): {"alpha": 15.0, "beta": 2.0},  # 小指 - 薬指
            (1, 0): {"alpha": 15.0, "beta": 2.0},  # 薬指 - 小指
            (1, 2): {"alpha": 10.0, "beta": 1.0},  # 薬指 - 中指
            (2, 1): {"alpha": 10.0, "beta": 1.0},  # 中指 - 薬指
        }

        # Z軸パラメータ (3D Kinematics)
        self.z_offset = {0: 0.15, 1: 0.00, 2: -0.10}

        # 1. レイアウトパース
        tokens = re.findall(r"\[([^\]]+)\]|(.)", layout)
        parsed_layout = []
        self.shifted_map = {}
        for t in tokens:
            if t[0]:  # [...] ブラケット内の場合のみカンマ区切り (base,shifted) をパース
                content = t[0]
                if "," in content:
                    base, shifted = content.split(",", 1)
                    parsed_layout.append(base)
                    if shifted:
                        self.shifted_map[shifted] = base
                else:
                    parsed_layout.append(content)
            else:  # 単一文字キー (カンマ ',' 自体も含む)
                parsed_layout.append(t[1])

        base_to_layout_map = {
            BASE_CHARS[i]: parsed_layout[i]
            for i in range(min(len(BASE_CHARS), len(parsed_layout)))
        }

        # 2. 指と手のマッピング構築
        self.base_to_hand_map = {}
        self.base_to_finger_map = {}
        for key, hand, finger in zip(QWERTY_KEYS, LEFT_HAND_MAP, FINGERS_MAP):
            self.base_to_hand_map[key] = hand
            self.base_to_finger_map[key] = finger
            layout_char = base_to_layout_map.get(key, key)
            self.layout_map[layout_char].append(
                {"base": key, "hand": hand, "finger": finger}
            )

        self.base_to_hand_map["lthumb"] = 1
        self.base_to_finger_map["lthumb"] = 4
        self.base_to_hand_map["rthumb"] = 0
        self.base_to_finger_map["rthumb"] = 4

        if " " not in self.layout_map:
            self.layout_map[" "].append({"base": "lthumb", "hand": 1, "finger": 4})
            self.layout_map[" "].append({"base": "rthumb", "hand": 0, "finger": 4})

        # 3. 物理座標の生成
        self.key_coords = self._generate_physical_coords(self.board_mode)

        # 3. 左右キーのリスト構築
        for key in QWERTY_KEYS:
            if key in DEFAULT_COST_MATRIX:
                if self.base_to_hand_map[key] == 1:
                    self.base_keys_left.append(key)
                else:
                    self.base_keys_right.append(key)

        self.base_keys_left.append("lthumb")
        self.base_keys_right.append("rthumb")

        self.cost_index_left = {key: i for i, key in enumerate(self.base_keys_left)}
        self.cost_index_right = {key: i for i, key in enumerate(self.base_keys_right)}

        # 4. モードに応じてマトリクスを設定
        if self.cost_mode == "calculated":
            self.cost_matrix = self._generate_calculated_matrix()
            if self.verbose:
                print("[Info] Using Dynamically Calculated Cost Matrix.")
        else:
            self.cost_matrix = DEFAULT_COST_MATRIX
            if self.verbose:
                print("[Info] Using Default Hardcoded Cost Matrix.")

        self.initial_left_base, self.initial_right_base = "f", "j"
        self.initial_left_char = base_to_layout_map.get("f", "f")
        self.initial_right_char = base_to_layout_map.get("j", "j")
        self.left_shift_base, self.right_shift_base = "lshift", "rshift"

        self.neutral_distances = {1: {}, 0: {}}
        left_homes = {0: "a", 1: "s", 2: "d", 3: "f"}
        right_homes = {0: ";", 1: "l", 2: "k", 3: "j"}
        for h, homes in [(1, left_homes), (0, right_homes)]:
            for f1 in [0, 1, 2, 3]:
                self.neutral_distances[h][f1] = {}
                for f2 in [0, 1, 2, 3]:
                    c1 = self.key_coords[homes[f1]]
                    c2 = self.key_coords[homes[f2]]
                    dx = (c1[0] - c2[0]) * 1.5
                    dy = c1[1] - c2[1]
                    dist = (dx * dx + dy * dy) ** 0.5
                    self.neutral_distances[h][f1][f2] = dist

    def _generate_physical_coords(self, board_mode: str) -> dict:
        coords = {}
        grid = {
            "q": (0, 0),
            "w": (1, 0),
            "e": (2, 0),
            "r": (3, 0),
            "t": (4, 0),
            "y": (5, 0),
            "u": (6, 0),
            "i": (7, 0),
            "o": (8, 0),
            "p": (9, 0),
            "a": (0, 1),
            "s": (1, 1),
            "d": (2, 1),
            "f": (3, 1),
            "g": (4, 1),
            "h": (5, 1),
            "j": (6, 1),
            "k": (7, 1),
            "l": (8, 1),
            ";": (9, 1),
            "z": (0, 2),
            "x": (1, 2),
            "c": (2, 2),
            "v": (3, 2),
            "b": (4, 2),
            "n": (5, 2),
            "m": (6, 2),
            ",": (7, 2),
            ".": (8, 2),
            "/": (9, 2),
        }
        for key, (x_g, y_g) in grid.items():
            if board_mode == "row_staggered":
                offset = -0.25 if y_g == 0 else (0.00 if y_g == 1 else 0.50)
                coords[key] = (x_g + offset, y_g)
            elif board_mode == "ortholinear":
                coords[key] = (x_g, y_g)
            elif board_mode == "column_staggered":
                offset_col = [
                    +0.25,
                    +0.10,
                    -0.15,
                    0.00,
                    0.00,
                    0.00,
                    0.00,
                    -0.15,
                    +0.10,
                    +0.25,
                ]
                coords[key] = (x_g, y_g + offset_col[x_g])
            else:
                offset = -0.25 if y_g == 0 else (0.00 if y_g == 1 else 0.50)
                coords[key] = (x_g + offset, y_g)
        coords.update(
            {
                "tab": (-1, 0),
                "caps": (-1, 1),
                "lshift": (-1, 2),
                "bs": (10, 0),
                "enter": (10, 1),
                "rshift": (10, 2),
                "lthumb": (3.5, 3),
                "rthumb": (6.5, 3),
            }
        )

        # Angle of Approach 適用 (回転)
        theta = math.radians(self.angle_of_approach)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)

        rotated_coords = {}
        for key, (x, y) in coords.items():
            if key in self.base_to_hand_map:
                hand = self.base_to_hand_map[key]
            elif key in ["tab", "caps", "lshift", "lthumb"]:
                hand = 1
            elif key in ["bs", "enter", "rshift", "rthumb"]:
                hand = 0
            else:
                hand = 1

            if hand == 1:  # 左手: 時計回り (theta)
                rx = x * cos_t - y * sin_t
                ry = x * sin_t + y * cos_t
            else:  # 右手: 反時計回り (-theta)
                rx = x * cos_t + y * sin_t
                ry = -x * sin_t + y * cos_t
            rotated_coords[key] = (rx, ry)

        return rotated_coords

    def _generate_calculated_matrix(self) -> dict:
        """
        座標(距離)と関節角度に基づく動的マトリクス生成
        """
        calculated_matrix = {}

        # 1. 左右独立の指筋力ウェイト (W_strength[Hand][f])
        # Hand (0: 右手, 1: 左手)
        finger_weights = self.profile.finger_dynamic_weights

        base_cost_multiplier = self.profile.base_cost_multiplier
        base_overhead = self.profile.base_overhead

        for from_key in self.base_keys_left + self.base_keys_right:
            cost_list = []

            for to_key in self.base_keys_left + self.base_keys_right:
                # 座標が不明な特殊キーなどは固定値
                if from_key not in self.key_coords or to_key not in self.key_coords:
                    cost_list.append(50)
                    continue

                target_hand = self.base_to_hand_map[to_key]
                target_finger = self.base_to_finger_map[to_key]

                from_hand = self.base_to_hand_map.get(from_key, target_hand)
                from_finger = self.base_to_finger_map.get(from_key, target_finger)

                x1, y1 = self.key_coords[from_key]
                x2, y2 = self.key_coords[to_key]

                # grid座標の取得
                x_grid = COL_MAP.get(to_key, x2)
                y_grid = ROW_MAP.get(to_key, y2)

                x_grid_from = COL_MAP.get(from_key, x1)
                y_grid_from = ROW_MAP.get(from_key, y1)

                # ==========================================
                # A. 静的コスト (Static Cost)
                # ==========================================
                if to_key in ROW_MAP and to_key in COL_MAP:
                    row = ROW_MAP[to_key]
                    col = COL_MAP[to_key]
                    strength_w = self.profile.static_weights[row][col]
                elif target_finger == 4:
                    strength_w = 1.0  # 親指
                else:
                    strength_w = finger_weights[target_hand].get(target_finger, 1.0)
                static_cost = strength_w * base_cost_multiplier + base_overhead

                # ==========================================
                # B. 移動コスト (C_move: 関節角度モデル)
                # ==========================================
                prev_st = (x_grid_from, y_grid_from, from_finger, from_hand)
                curr_st = (x_grid, y_grid, target_finger, target_hand)

                dynamic_cost, _ = calculate_move_cost(
                    prev_st,
                    curr_st,
                    phys_coords_prev=(x1, y1),
                    phys_coords_curr=(x2, y2),
                    cmc_coords=self.cmc_coords[target_hand],
                )

                # 最終コストは 静的コスト + 動的コスト (tupleで返す)
                cost_list.append((round(static_cost, 2), round(dynamic_cost, 2)))

            calculated_matrix[from_key] = cost_list

        return calculated_matrix

    def _get_cost(self, from_base: str, to_base: str, to_hand: int) -> Tuple[int, int]:
        try:
            if from_base not in self.cost_matrix:
                return 0, 0
            cost_list = self.cost_matrix[from_base]

            if to_hand == 1:
                target_index = self.cost_index_left[to_base]
            else:
                target_index = self.cost_index_right[to_base]
                if self.cost_mode == "calculated":
                    target_index += len(self.base_keys_left)

            val = cost_list[target_index]
            if isinstance(val, tuple):
                return val[0], val[1]
            return val, 0
        except (KeyError, IndexError):
            return 0, 0

    def calculate(
        self,
        text: str,
    ) -> Tuple[float, float, int]:

        initial_finger_pos = ("a", "s", "d", "f", None, ";", "l", "k", "j", None)
        initial_state = DpState(
            initial_finger_pos,
            None,
            None,
            None,
            None,
            0,
        )
        initial_comps = (0.0,) * 17
        dp = collections.defaultdict(dict)
        dp[0] = {initial_state: PathNode(0, 0, initial_comps, [], None, ())}
        processed_text = text.replace("\r\n", "\n").replace("\r", "\n")
        total_len = len(processed_text)
        layout_keys_str = [
            k for k in self.layout_map.keys() if k not in ["enter", "tab"]
        ]

        unhandled_chars = set()
        for i in range(total_len):
            if not dp[i]:
                continue

            matches = []
            char = processed_text[i]
            if char == "\n" and "enter" in self.layout_map:
                matches.append(("enter", 1, False, False, False, "enter"))
            elif char == "\t" and "tab" in self.layout_map:
                matches.append(("tab", 1, False, False, False, "tab"))
            elif char == "-" and "-" not in self.layout_map:
                matches.append(("-", 1, False, True, False, "-"))
            else:
                for key_str in layout_keys_str:
                    match_len = len(key_str)
                    if match_len == 0:
                        continue
                    if (
                        i + match_len <= total_len
                        and processed_text[i : i + match_len].lower() == key_str
                    ):
                        matches.append(
                            (
                                key_str,
                                match_len,
                                processed_text[i : i + match_len][0].isupper(),
                                False,
                                False,
                                processed_text[i : i + match_len],
                            )
                        )
                if hasattr(self, "shifted_map"):
                    for shifted_str, base_str in self.shifted_map.items():
                        match_len = len(shifted_str)
                        if match_len == 0:
                            continue
                        if (
                            i + match_len <= total_len
                            and processed_text[i : i + match_len].lower() == shifted_str.lower()
                        ):
                            target_base = base_str if base_str in self.layout_map else "f"
                            matches.append(
                                (
                                    target_base,
                                    match_len,
                                    False,
                                    False,
                                    True,
                                    processed_text[i : i + match_len],
                                )
                            )

            if not matches:
                unhandled_chars.add(char)
                for state_key, node in dp[i].items():
                    if (
                        state_key not in dp[i + 1]
                        or dp[i + 1][state_key].cost > node.cost
                    ):
                        dp[i + 1][state_key] = PathNode(
                            node.cost,
                            node.count,
                            node.comps,
                            node.logs,
                            node.prev,
                            node.history,
                            node.coms,
                            node.hand_history,
                        )
                del dp[i]
                continue

            for state, node in dp[i].items():
                for (
                    key_str,
                    match_len,
                    is_upper,
                    is_thumb_mod,
                    is_sands,
                    display_char,
                ) in matches:
                    cands = (
                        self.layout_map[key_str]
                        if not is_thumb_mod
                        else [{"base": "f", "hand": 1, "finger": 3}]
                    )
                    for cand in cands:
                        cand_base_key, cand_hand, cand_finger = (
                            cand["base"],
                            cand["hand"],
                            cand["finger"],
                        )
                        step_logs = [] if self.verbose else None
                        step_cost, step_count = 0, 0

                        c_finger_pos = list(state.finger_pos)
                        c_hand, c_finger, c_base = (
                            state.last_hand,
                            state.last_finger,
                            state.last_base_key,
                        )
                        c_last_last_finger = state.last_last_finger

                        c_static = c_move = c_hand_split = c_tendon = c_flexion = (
                            c_sfb
                        ) = c_sfs = c_scissor = c_fss = c_redirect = c_roll = (
                            c_rowjump
                        ) = c_lss = c_hand_fatigue = c_finger_fatigue = 0.0
                        c_base_stroke = 0.0
                        c_hold = c_thumb_coord = 0.0

                        if is_thumb_mod:
                            c_base_stroke += 5.0
                            t_hand = 0 if cand_hand == 1 else 1
                            t_base = "rthumb" if t_hand == 0 else "lthumb"
                            t_idx = 4 if t_hand == 1 else 9
                            last_t_base = c_finger_pos[t_idx]
                            t_static, t_dynamic = (
                                self._get_cost(last_t_base, t_base, t_hand)
                                if last_t_base
                                else (0.0, 0.0)
                            )
                            t_cost = t_static
                            if c_hand == t_hand:
                                t_cost += t_dynamic
                            step_cost += max(0, t_cost)
                            c_move += max(0, t_cost)

                            c_last_last_finger = c_finger if t_hand == c_hand else None
                            c_hand, c_finger, c_base = t_hand, 4, t_base
                            c_finger_pos[t_idx] = t_base
                        if is_upper:
                            c_base_stroke += 5.0
                            s_hand = 0 if cand_hand == 1 else 1
                            s_base = "rthumb" if s_hand == 0 else "lthumb"
                            s_idx = 4 if s_hand == 1 else 9
                            last_s_base = c_finger_pos[s_idx]
                            s_static, s_dynamic = (
                                self._get_cost(last_s_base, s_base, s_hand)
                                if last_s_base
                                else (0.0, 0.0)
                            )
                            s_cost = s_static
                            if c_hand == s_hand:
                                s_cost += s_dynamic
                            step_cost += max(0, s_cost)
                            c_move += max(0, s_cost)

                            c_last_last_finger = c_finger if s_hand == c_hand else None
                            c_hand, c_finger, c_base = s_hand, 4, s_base
                            c_finger_pos[s_idx] = s_base

                        if is_sands:
                            # SandSシフトのコスト半減 (base_stroke: 5.0 -> 2.5, 親指打鍵コスト: x0.5)
                            c_base_stroke += 2.5
                            s_hand = 0 if cand_hand == 1 else 1
                            s_base = "rthumb" if s_hand == 0 else "lthumb"
                            s_idx = 4 if s_hand == 1 else 9

                            last_s_base = c_finger_pos[s_idx]
                            s_static, s_dynamic = (
                                self._get_cost(last_s_base, s_base, s_hand)
                                if last_s_base
                                else (0.0, 0.0)
                            )
                            s_cost = s_static
                            if c_hand == s_hand:
                                s_cost += s_dynamic
                            s_cost *= 0.5
                            step_cost += max(0, s_cost)
                            c_move += max(0, s_cost)

                            c_finger_pos[s_idx] = s_base

                        cand_idx = cand_finger if cand_hand == 1 else cand_finger + 5

                        c_base_stroke += 10.0

                        ligature_mult = (
                            1.0 + self.profile.ligature_penalty_factor * (match_len - 1)
                            if match_len > 1
                            else 1.0
                        )

                        main_static, _ = self._get_cost(
                            cand_base_key, cand_base_key, cand_hand
                        )
                        main_static *= ligature_mult

                        if c_base == cand_base_key:
                            main_cost = main_static
                            c_static += main_static
                            if self.verbose:
                                step_logs.append(f"  -> Double Tap (Move=0)")
                        else:
                            # 指の屈曲限界 (Bottom Row Flexion Limit)
                            if (
                                cand_finger in [1, 2]
                                and ROW_MAP.get(cand_base_key, 1) == 2
                            ):
                                idx_finger_idx = 3 if cand_hand == 1 else 8
                                idx_finger_key = c_finger_pos[idx_finger_idx]
                                if (
                                    idx_finger_key
                                    and ROW_MAP.get(idx_finger_key, 1) == 0
                                ):
                                    c_flexion += self.profile.flexion_penalty
                                    if self.verbose:
                                        step_logs.append(
                                            "  -> Bottom Row Flexion Limit Penalty (+{self.profile.flexion_penalty})"
                                        )

                            c_static += main_static

                            # A. Hold Cost (is_upper, is_thumb_mod, is_sands)
                            if is_upper or is_thumb_mod or is_sands:
                                c_hold += self.profile.hold_penalty
                                if self.verbose:
                                    step_logs.append(
                                        f"  -> Hold Penalty (+{self.profile.hold_penalty})"
                                    )

                            # B. Thumb Interference (Coordination) Penalty
                            thumb_idx = 4 if cand_hand == 1 else 9
                            thumb_key = c_finger_pos[thumb_idx]
                            if (
                                thumb_key
                                and thumb_key in self.key_coords
                                and cand_finger in [1, 2, 3]
                            ):
                                tx, ty = self.key_coords[thumb_key]
                                cx, cy = self.key_coords[cand_base_key]
                                # Check if thumb is tucked "inside"
                                # Left hand: thumb x is smaller than index x (e.g. index on F, thumb under C/V)
                                # Right hand: thumb x is larger than index x
                                tucked = False
                                if cand_hand == 1:
                                    tucked = tx > cx + 0.5
                                else:
                                    tucked = tx < cx - 0.5

                                # If thumb is tucked inside and finger is reaching out (top/home row)
                                if tucked and cy < ty:
                                    dist = ((tx - cx) * 1.5) ** 2 + (ty - cy) ** 2
                                    if dist > 1.0:
                                        c_thumb_coord += (
                                            self.profile.thumb_interference_penalty
                                        )
                                        if self.verbose:
                                            step_logs.append(
                                                f"  -> Thumb Interference Penalty (+{self.profile.thumb_interference_penalty})"
                                            )

                            last_same_finger_base = c_finger_pos[cand_idx]
                            _, move_cost = (
                                self._get_cost(
                                    last_same_finger_base, cand_base_key, cand_hand
                                )
                                if last_same_finger_base
                                else (0.0, 0.0)
                            )
                            move_cost *= ligature_mult
                            c_move += move_cost

                            p_sfb = p_scissor = p_row_jump = p_redirect = p_roll = (
                                p_hand_split
                            ) = 0.0
                            p_sfs = p_lss = p_fss = p_tenodesis = p_tendon = 0.0

                            # 1. hand_split (Floating Anchor Model)
                            if cand_finger in [0, 1, 2, 3] and cand_hand in node.coms:
                                com_x, com_y = node.coms[cand_hand]
                                for other_f in [0, 1, 2, 3]:
                                    if other_f != cand_finger:
                                        other_idx = (
                                            other_f if cand_hand == 1 else other_f + 5
                                        )
                                        other_key = c_finger_pos[other_idx]
                                        if other_key and other_key in self.key_coords:
                                            ox, oy = self.key_coords[other_key]
                                            dx = (ox - com_x) * 1.5
                                            dy = oy - com_y
                                            dist_from_com = (dx * dx + dy * dy) ** 0.5
                                            neutral_dist_from_com = (
                                                2.25 if other_f in [0, 3] else 0.75
                                            )
                                            if (
                                                dist_from_com
                                                > neutral_dist_from_com + 1.2
                                            ):
                                                w_dyn = max(
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][cand_finger],
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][other_f],
                                                )
                                                p_hand_split += (
                                                    (
                                                        dist_from_com
                                                        - neutral_dist_from_com
                                                        - 1.2
                                                    )
                                                    * self.profile.hand_split_multiplier
                                                    * w_dyn
                                                )

                                # 腱の連動ペナルティ (Tendon Coupling Penalty)
                                base_offset = 0 if cand_hand == 1 else 5
                                for f1, f2 in [(0, 1), (1, 2), (2, 3)]:
                                    key1 = c_finger_pos[base_offset + f1]
                                    key2 = c_finger_pos[base_offset + f2]
                                    if (
                                        key1
                                        and key2
                                        and key1 in self.key_coords
                                        and key2 in self.key_coords
                                    ):
                                        y1 = self.key_coords[key1][1]
                                        y2 = self.key_coords[key2][1]
                                        dy = abs(y1 - y2)
                                        if dy > self.profile.tendon_threshold:
                                            if (f1, f2) in self.tendon_params:
                                                params = self.tendon_params[(f1, f2)]
                                                p_tendon += params["alpha"] * (
                                                    (dy - self.profile.tendon_threshold)
                                                    ** params["beta"]
                                                )
                                            elif (f2, f1) in self.tendon_params:
                                                params = self.tendon_params[(f2, f1)]
                                                p_tendon += params["alpha"] * (
                                                    (dy - self.profile.tendon_threshold)
                                                    ** params["beta"]
                                                )

                            # 2. Skipgrams (SFS, LSS, FSS) from node.history
                            for h_idx, (prev_hand, prev_finger, prev_key) in enumerate(
                                node.history
                            ):
                                if prev_hand == cand_hand:
                                    diff = h_idx + 2
                                    decay = 0.5 ** (diff - 1)

                                    # SFS (Same Finger Skipgram)
                                    if prev_finger == cand_finger:
                                        dist_sfs = 0.0
                                        if (
                                            prev_key
                                            and prev_key in self.key_coords
                                            and cand_base_key in self.key_coords
                                        ):
                                            c1 = self.key_coords[prev_key]
                                            c2 = self.key_coords[cand_base_key]
                                            dx = (c1[0] - c2[0]) * 1.5
                                            dy = c1[1] - c2[1]
                                            dist_sfs = (dx * dx + dy * dy) ** 0.5
                                        w_dyn = self.profile.finger_dynamic_weights[
                                            cand_hand
                                        ][cand_finger]
                                        p_sfs_base = (
                                            self.profile.sfb_base_penalty
                                            + self.profile.sfb_dist_multiplier
                                            * (dist_sfs**1.5)
                                        ) * w_dyn
                                        p_sfs += (
                                            p_sfs_base
                                            * decay
                                            * self.profile.sfs_multiplier
                                        )
                                        if self.verbose:
                                            step_logs.append(
                                                f"  -> SFS Penalty (+{p_sfs_base * decay * self.profile.sfs_multiplier}, diff={diff})"
                                            )

                                    # LSS (Lateral Stretch Skipgram)
                                    elif (
                                        prev_finger != cand_finger
                                        and prev_finger != 4
                                        and cand_finger != 4
                                    ):
                                        if (
                                            prev_key
                                            and prev_key in self.key_coords
                                            and cand_base_key in self.key_coords
                                        ):
                                            c1 = self.key_coords[prev_key]
                                            c2 = self.key_coords[cand_base_key]
                                            dx = (c2[0] - c1[0]) * 1.5
                                            dy = c2[1] - c1[1]
                                            dist = (dx * dx + dy * dy) ** 0.5
                                            neutral_dist = self.neutral_distances[
                                                cand_hand
                                            ][cand_finger][prev_finger]
                                            if dist > neutral_dist + 1.2:
                                                w_dyn = max(
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][cand_finger],
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][prev_finger],
                                                )
                                                p_lss_base = (
                                                    (dist - neutral_dist - 1.2)
                                                    * self.profile.hand_split_multiplier
                                                    * w_dyn
                                                )
                                                p_lss += p_lss_base * decay
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> LSS Penalty (+{p_lss_base * decay}, diff={diff})"
                                                    )

                                    # FSS (Full Scissor Skipgram)
                                    if (
                                        prev_finger != cand_finger
                                        and abs(prev_finger - cand_finger) == 1
                                        and prev_finger != 4
                                        and cand_finger != 4
                                    ):
                                        if prev_key:
                                            cand_row = ROW_MAP.get(cand_base_key, 1)
                                            prev_row = ROW_MAP.get(prev_key, 1)
                                            if (prev_row == 0 and cand_row == 2) or (
                                                prev_row == 2 and cand_row == 0
                                            ):
                                                w_dyn = max(
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][cand_finger],
                                                    self.profile.finger_dynamic_weights[
                                                        cand_hand
                                                    ][prev_finger],
                                                )
                                                p_fss += (
                                                    self.profile.scissor_penalty
                                                    * w_dyn
                                                    * decay
                                                )
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> FSS Penalty (+{self.profile.scissor_penalty * w_dyn * decay}, diff={diff})"
                                                    )

                            if c_hand is not None:
                                # 同一手・同一指 (SFB)
                                if c_hand == cand_hand and c_finger == cand_finger:
                                    dist_sfb = 0.0
                                    if (
                                        c_base
                                        and c_base in self.key_coords
                                        and cand_base_key in self.key_coords
                                    ):
                                        c1 = self.key_coords[c_base]
                                        c2 = self.key_coords[cand_base_key]
                                        dx = (c1[0] - c2[0]) * 1.5
                                        dy = c1[1] - c2[1]
                                        z1 = self.z_offset.get(
                                            ROW_MAP.get(c_base, 1), 0.0
                                        )
                                        z2 = self.z_offset.get(
                                            ROW_MAP.get(cand_base_key, 1), 0.0
                                        )
                                        dz = z2 - z1
                                        w_z = 2.5 if dz > 0 else 1.0
                                        dist_sfb = (
                                            dx * dx + dy * dy + (dz * w_z) ** 2
                                        ) ** 0.5

                                    w_dyn = self.profile.finger_dynamic_weights[
                                        cand_hand
                                    ][cand_finger]
                                    p_sfb = (
                                        self.profile.sfb_base_penalty
                                        + self.profile.sfb_dist_multiplier
                                        * (dist_sfb**1.5)
                                    ) * w_dyn
                                    if self.verbose:
                                        step_logs.append(f"  -> SFB Penalty (+{p_sfb})")

                                # 同一手・異なる指 (Scissor, Row Jump, Roll, Redirect, Tenodesis)
                                if (
                                    c_finger is not None
                                    and cand_finger is not None
                                    and c_finger != cand_finger
                                ):
                                    cand_row = ROW_MAP.get(cand_base_key, 1)
                                    cur_row = ROW_MAP.get(c_base, 1)

                                    if (cur_row == 0 and cand_row == 2) or (
                                        cur_row == 2 and cand_row == 0
                                    ):
                                        p_row_jump = self.profile.row_jump_penalty
                                        if self.verbose:
                                            step_logs.append(
                                                f"  -> Row Jump Penalty (+{self.profile.row_jump_penalty})"
                                            )

                                    # Scissors (Bigram)
                                    if (
                                        abs(c_finger - cand_finger) == 1
                                        and c_finger != 4
                                        and cand_finger != 4
                                    ):
                                        if (cur_row == 0 and cand_row == 2) or (
                                            cur_row == 2 and cand_row == 0
                                        ):
                                            w_dyn = max(
                                                self.profile.finger_dynamic_weights[
                                                    c_hand
                                                ][c_finger],
                                                self.profile.finger_dynamic_weights[
                                                    cand_hand
                                                ][cand_finger],
                                            )
                                            p_scissor = (
                                                self.profile.scissor_penalty * w_dyn
                                            )
                                            c_idx = (
                                                c_finger
                                                if c_hand == 1
                                                else c_finger + 5
                                            )
                                            c_finger_pos[c_idx] = initial_finger_pos[
                                                c_idx
                                            ]
                                            if self.verbose:
                                                step_logs.append(
                                                    f"  -> Scissors Penalty (+{p_scissor})"
                                                )

                                    # Rolls (同一手のみ対象)
                                    if (
                                        c_hand == cand_hand
                                        and c_finger != 4
                                        and cand_finger != 4
                                    ):
                                        f_norm_from = c_finger
                                        f_norm_to = cand_finger

                                        roll_dist = 0.0
                                        if (
                                            c_base
                                            and c_base in self.key_coords
                                            and cand_base_key in self.key_coords
                                        ):
                                            c1 = self.key_coords[c_base]
                                            c2 = self.key_coords[cand_base_key]
                                            roll_dist = math.sqrt(
                                                ((c1[0] - c2[0]) * 1.5) ** 2
                                                + (c1[1] - c2[1]) ** 2
                                            )

                                        f_diff = abs(f_norm_to - f_norm_from)
                                        if f_diff in (1, 2, 3):
                                            if f_norm_to > f_norm_from:
                                                p_roll = max(
                                                    0.0,
                                                    self.profile.roll_inward_base
                                                    - self.profile.roll_dist_decay
                                                    * roll_dist,
                                                )
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> Inward Roll Bonus (-{p_roll:.2f})"
                                                    )
                                            else:
                                                p_roll = max(
                                                    0.0,
                                                    self.profile.roll_outward_base
                                                    - self.profile.roll_dist_decay
                                                    * roll_dist,
                                                )
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> Outward Roll Bonus (-{p_roll:.2f})"
                                                    )

                                            # 指ペアごとのロール容易度ウェイト適用 (人差し・中指は軽減量アップ、小指・薬指は控えめ)
                                            pair_key = tuple(
                                                sorted((c_finger, cand_finger))
                                            )
                                            pair_weight = (
                                                self.profile.roll_pair_weights.get(
                                                    pair_key, 1.0
                                                )
                                            )
                                            p_roll *= pair_weight

                                            # --- v0.91 追加: 薬指のアンカー効果と腱結合ブレーキ ---
                                            # 薬指(1)を先に打鍵して固定 → 中指(2)・人差し指(3) は支点から振り出すため通りやすい
                                            if c_finger == 1 and cand_finger in (2, 3):
                                                p_roll *= self.profile.ring_anchor_inward_mult
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> Ring Anchor Inward Bonus (x{self.profile.ring_anchor_inward_mult})"
                                                    )
                                            # 内側(2,3) → 薬指(1) 着地は腱の引き合いがブレーキになり負荷が高い
                                            elif c_finger in (2, 3) and cand_finger == 1:
                                                p_roll *= self.profile.ring_landing_outward_mult
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> Ring Landing Brake (x{self.profile.ring_landing_outward_mult})"
                                                    )
                                        else:
                                            p_roll = 0.0
                                        if abs(cur_row - cand_row) >= 2:
                                            p_roll = 0.0
                                        if (
                                            set([c_finger, cand_finger]) == {0, 1}
                                            and cur_row != cand_row
                                        ):
                                            p_roll = 0.0
                                        if p_hand_split > 0.0 and 3 in (
                                            c_finger,
                                            cand_finger,
                                        ):
                                            p_roll = 0.0

                                        # --- v0.91 追加: 異段・非隣接ロール（小指・薬指起点）の共収縮ペナルティ ---
                                        # 薬指・小指起点の段またぎ指飛ばし(例: ln, sv, ;m, ;n, ;i, ae 等)は
                                        # アルペジオとして成立するが、腱の引き合いによる不要な力み(共収縮)を p_tendon に計上する
                                        if (
                                            p_roll > 0.0
                                            and f_diff >= 2
                                            and cur_row != cand_row
                                            and c_finger in (0, 1)
                                            and cand_finger in (2, 3)
                                        ):
                                            co_pen = self.profile.skip_roll_co_contraction_penalty
                                            p_tendon += co_pen
                                            if self.verbose:
                                                step_logs.append(
                                                    f"  -> Skip-Roll Co-contraction Penalty (+{co_pen})"
                                                )

                                        # --- v0.92 追加: 同段・非隣接（指飛ばし）の連動抑制（割引抑制） ---
                                        if (
                                            p_roll > 0.0
                                            and f_diff >= 2
                                            and cur_row == cand_row
                                        ):
                                            p_roll /= self.profile.skip_same_row_coupling_mult
                                            if self.verbose:
                                                step_logs.append(
                                                    f"  -> Same-Row Skip Coupling Attenuation (/ {self.profile.skip_same_row_coupling_mult})"
                                                )

                                        # Multi-Roll Acceleration (Combo)
                                        if p_roll > 0.0 and len(node.history) >= 2:
                                            roll_combo = 1
                                            current_diff = f_norm_to - f_norm_from
                                            last_f = c_finger
                                            for h_hand, h_finger, _ in node.history[1:]:
                                                if (
                                                    h_hand == cand_hand
                                                    and h_finger != 4
                                                ):
                                                    if (
                                                        last_f - h_finger
                                                    ) == current_diff:
                                                        roll_combo += 1
                                                        last_f = h_finger
                                                    else:
                                                        break
                                                else:
                                                    break
                                            if roll_combo > 1:
                                                p_roll *= 1.2 ** (roll_combo - 1)
                                                if self.verbose:
                                                    step_logs.append(
                                                        f"  -> Multi-Roll Acceleration (Combo x{roll_combo}, p_roll={p_roll:.2f})"
                                                    )
                                        p_roll *= 24.0  # ロールボーナスの寄与率をさらに4倍（24.0倍）に設定

                                    # Tenodesis Effect Bonus
                                    if cand_hand == c_hand:
                                        if cur_row in [0, 1] and cand_row in [0, 1]:
                                            p_tenodesis += 3.0
                                            is_roll_in = False
                                            if cand_hand == 1:
                                                if cand_finger > c_finger:
                                                    is_roll_in = True
                                            else:
                                                if cand_finger < c_finger:
                                                    is_roll_in = True
                                            if is_roll_in:
                                                p_tenodesis += 2.0
                                            if self.verbose:
                                                step_logs.append(
                                                    f"  -> Tenodesis Bonus (-{p_tenodesis})"
                                                )

                                # Inertia Penalty (Redirect Replacement)
                                if (
                                    c_hand == cand_hand
                                    and cand_base_key in self.key_coords
                                ):
                                    cx, cy = self.key_coords[cand_base_key]
                                    if len(node.hand_history[cand_hand]) == 2:
                                        p0x, p0y = node.hand_history[cand_hand][0]
                                        p1x, p1y = node.hand_history[cand_hand][1]
                                        v1x, v1y = (p1x - p0x) * 1.5, p1y - p0y
                                        v2x, v2y = (cx - p1x) * 1.5, cy - p1y

                                        mag1 = math.sqrt(v1x**2 + v1y**2)
                                        mag2 = math.sqrt(v2x**2 + v2y**2)
                                        if mag1 > 0.0 and mag2 > 0.0:
                                            cos_theta = (v1x * v2x + v1y * v2y) / (
                                                mag1 * mag2
                                            )
                                            w_dyn = self.profile.finger_dynamic_weights[
                                                cand_hand
                                            ].get(cand_finger, 1.0)
                                            dist_redirect = mag1 + mag2
                                            p_redirect = min(
                                                (dist_redirect**2)
                                                * (1.0 - cos_theta)
                                                * w_dyn
                                                * self.profile.redirect_multiplier,
                                                self.profile.redirect_max_clamp,
                                            )
                                            if self.verbose:
                                                step_logs.append(
                                                    f"  -> Inertia Penalty (+{p_redirect:.2f})"
                                                )

                                if c_hand != cand_hand:
                                    p_sfb *= 0.75
                                    p_scissor *= 0.75
                                    p_row_jump *= 0.75
                                    p_redirect *= 0.75
                                    p_sfs *= 0.75
                                    p_lss *= 0.75
                                    p_fss *= 0.75
                                    p_tendon *= 0.75
                                    c_move += 0.8
                                    if self.verbose:
                                        step_logs.append(
                                            "  -> Cross-Hand Modifier & Alternation Strain Applied (+0.8)"
                                        )

                            # ロールはボーナスではなく、Moveコストの軽減として扱う（最大でMoveコスト分まで）
                            roll_discount = min(move_cost, p_roll + p_tenodesis)
                            c_roll += -roll_discount

                            c_hand_split += p_hand_split
                            c_tendon += p_tendon
                            c_sfb += p_sfb
                            c_sfs += p_sfs
                            c_scissor += p_scissor
                            c_fss += p_fss
                            c_redirect += p_redirect
                            c_rowjump += p_row_jump
                            c_lss += p_lss

                            main_dynamic_final = (
                                move_cost
                                - roll_discount
                                + p_hand_split
                                + p_tendon
                                + p_sfb
                                + p_scissor
                                + p_row_jump
                                + p_redirect
                                + p_sfs
                                + p_lss
                                + p_fss
                            )
                            main_cost = main_static + main_dynamic_final

                        main_cost = max(0.0, main_cost)
                        step_cost += main_cost

                        c_same_hand_count = state.same_hand_count
                        if c_hand == cand_hand:
                            c_same_hand_count = min(5, c_same_hand_count + 1)
                        else:
                            c_same_hand_count = 1

                        # 反対側の手が打鍵された場合のホーム戻り処理（確率的）
                        c_return = 0.0
                        if c_hand == cand_hand and c_same_hand_count > 1:
                            prob = min(1.0, 0.3 * (c_same_hand_count - 1))
                            opp_hand = 1 - cand_hand
                            for f in range(5):
                                opp_idx = f if opp_hand == 1 else f + 5
                                current_key = c_finger_pos[opp_idx]
                                home_key = initial_finger_pos[opp_idx]
                                if current_key and home_key and current_key != home_key:
                                    _, return_move_cost = self._get_cost(
                                        current_key, home_key, opp_hand
                                    )
                                    c_return += return_move_cost * prob
                                # We don't forcefully reset the pos to keep probabilistic nature, or we can just reset if prob == 1.0
                                if prob >= 1.0:
                                    c_finger_pos[opp_idx] = home_key

                        c_move += c_return
                        step_cost += c_return

                        step_cost += c_base_stroke

                        if c_same_hand_count > 1:
                            fatigue_multiplier = 1.0 + 0.01 * (
                                (c_same_hand_count - 1) ** 1.4
                            )
                        else:
                            fatigue_multiplier = 1.0
                        p_hand_fatigue = step_cost * (fatigue_multiplier - 1.0)
                        c_hand_fatigue += p_hand_fatigue
                        step_cost *= fatigue_multiplier

                        # 指の集中的使用による同指累積疲労 (Finger Overuse Fatigue - 直近5ストローク)
                        same_finger_burst = sum(
                            1
                            for (h, f, _) in node.history[:5]
                            if h == cand_hand and f == cand_finger
                        )
                        if same_finger_burst > 0:
                            w_dyn = self.profile.finger_dynamic_weights[cand_hand][
                                cand_finger
                            ]
                            p_finger_fatigue = (same_finger_burst**1.4) * 5.0 * w_dyn
                            c_finger_fatigue += p_finger_fatigue
                            step_cost += p_finger_fatigue

                        step_count += match_len

                        (
                            n_c_static,
                            n_c_move,
                            n_c_hand_split,
                            n_c_tendon,
                            n_c_flexion,
                            n_c_sfb,
                            n_c_sfs,
                            n_c_scissor,
                            n_c_fss,
                            n_c_redirect,
                            n_c_roll,
                            n_c_rowjump,
                            n_c_lss,
                            n_c_hand_fatigue,
                            n_c_finger_fatigue,
                            n_c_hold,
                            n_c_thumb_coord,
                        ) = node.comps
                        new_comps = (
                            n_c_static + c_static,
                            n_c_move + c_move,
                            n_c_hand_split + c_hand_split,
                            n_c_tendon + c_tendon,
                            n_c_flexion + c_flexion,
                            n_c_sfb + c_sfb,
                            n_c_sfs + c_sfs,
                            n_c_scissor + c_scissor,
                            n_c_fss + c_fss,
                            n_c_redirect + c_redirect,
                            n_c_roll + c_roll,
                            n_c_rowjump + c_rowjump,
                            n_c_lss + c_lss,
                            n_c_hand_fatigue + c_hand_fatigue,
                            n_c_finger_fatigue + c_finger_fatigue,
                            n_c_hold + c_hold,
                            n_c_thumb_coord + c_thumb_coord,
                        )

                        c_finger_pos[cand_idx] = cand_base_key

                        next_last_last_finger = (
                            c_finger if cand_hand == c_hand else None
                        )

                        new_state = DpState(
                            tuple(c_finger_pos),
                            cand_hand,
                            cand_finger,
                            next_last_last_finger,
                            cand_base_key,
                            c_same_hand_count,
                        )
                        target_i = i + match_len
                        step_cost += c_hold + c_thumb_coord
                        new_cost = node.cost + step_cost

                        # history の更新 (直近5文字分)
                        new_history = (
                            (cand_hand, cand_finger, cand_base_key),
                        ) + node.history
                        new_history = new_history[:5]

                        # COM & hand_history 更新
                        new_coms = dict(node.coms)
                        if cand_hand in new_coms and cand_base_key in self.key_coords:
                            old_com_x, old_com_y = new_coms[cand_hand]
                            alpha_com = 0.35
                            if (
                                c_hand == cand_hand
                                and c_base
                                and c_base in self.key_coords
                            ):
                                c1 = self.key_coords[c_base]
                                c2 = self.key_coords[cand_base_key]
                                dist = math.sqrt(
                                    ((c1[0] - c2[0]) * 1.5) ** 2 + (c1[1] - c2[1]) ** 2
                                )
                                if dist < self.profile.ema_dist_threshold:
                                    alpha_com = self.profile.ema_alpha_fast
                                else:
                                    alpha_com = self.profile.ema_alpha_slow
                            cx, cy = self.key_coords[cand_base_key]
                            new_coms[cand_hand] = (
                                alpha_com * cx + (1 - alpha_com) * old_com_x,
                                alpha_com * cy + (1 - alpha_com) * old_com_y,
                            )

                        new_hand_history = {
                            0: list(node.hand_history[0]),
                            1: list(node.hand_history[1]),
                        }
                        if cand_base_key in self.key_coords:
                            cx, cy = self.key_coords[cand_base_key]
                            new_hand_history[cand_hand].append((cx, cy))
                            if len(new_hand_history[cand_hand]) > 2:
                                new_hand_history[cand_hand].pop(0)

                        if c_same_hand_count == 2 and c_hand == cand_hand:
                            inactive_hand = 1 if cand_hand == 0 else 0
                            new_coms[inactive_hand] = (
                                (1.5, 1.0) if inactive_hand == 1 else (7.5, 1.0)
                            )
                            new_hand_history[inactive_hand] = []

                        if (
                            new_state not in dp[target_i]
                            or dp[target_i][new_state].cost > new_cost
                        ):
                            dp[target_i][new_state] = PathNode(
                                new_cost,
                                node.count + step_count,
                                new_comps,
                                step_logs if self.verbose else [],
                                node,
                                new_history,
                                new_coms,
                                new_hand_history,
                            )
            del dp[i]

        if unhandled_chars and not getattr(self, "silent", False):
            name_str = f" '{self.name}'" if hasattr(self, "name") and self.name else ""
            chars_str = ", ".join(f"'{c}'" for c in sorted(list(unhandled_chars)))
            print(
                f"  [ERROR] Layout{name_str} cannot simulate character(s): {chars_str} (missing key definitions)",
                file=sys.stderr,
            )

        states = dp[len(processed_text)]
        if not states:
            return 0, -20, 0, ()

        best_node = min(states.values(), key=lambda n: n.cost)
        return (
            best_node.cost,
            (best_node.cost / best_node.count if best_node.count > 0 else 0),
            best_node.count,
            best_node.comps,
        )


def convert_k_by_vowels(text: str, vowel_map: Dict[str, str]) -> str:
    """日本語ローマ字テキスト中のか行（k/K）の入力文字を、母音ごとにkまたはcに変換する"""

    def repl(m):
        ks = m.group(1)
        rest = m.group(2)
        vowel = m.group(3).lower()
        chosen_k = vowel_map.get(vowel, "k")
        res_ks = "".join(chosen_k.upper() if c.isupper() else chosen_k for c in ks)
        return res_ks + rest + m.group(3)

    pattern = re.compile(r"([kK]+)([ywYW]?)([aiueoAIUEO])")
    return pattern.sub(repl, text)


def evaluate_layout(
    name: str,
    layout: str,
    text_to_check: str,
    cost_mode: str = "default",
    board_mode: str = "row_staggered",
    norm: float = 1.0,
    silent: bool = False,
    c_k: bool = False,
) -> Tuple[float, Any, bool, int, Dict[str, str]]:
    calculator = TypingCostCalculator(
        layout,
        verbose=False,
        cost_mode=cost_mode,
        board_mode=board_mode,
        name=name,
        silent=silent,
    )
    has_j = "j" in calculator.layout_map
    vowels = ["a", "i", "u", "e", "o"]
    vowel_map = {v: "k" for v in vowels}

    if c_k:
        if "c" in calculator.layout_map:
            # 20,000文字超の場合はサブサンプルで32通りの母音組み合わせ探索を高速化
            sample_text = (
                text_to_check[:20000] if len(text_to_check) > 20000 else text_to_check
            )
            best_cost = float("inf")
            best_map = vowel_map

            for combo in itertools.product(["k", "c"], repeat=5):
                vmap = dict(zip(vowels, combo))
                conv = convert_k_by_vowels(sample_text, vmap)
                _, cost, _, _ = calculator.calculate(conv)
                if cost < best_cost:
                    best_cost = cost
                    best_map = vmap
            vowel_map = best_map
        text_to_check = convert_k_by_vowels(text_to_check, vowel_map)

    _, normalized_cost, count, comps = calculator.calculate(text_to_check)
    result = (normalized_cost / norm) * 100 if norm != 1.0 else normalized_cost

    if not silent:
        print(f"[{cost_mode.upper():<10}] Layout: {name:<12} : Score: {result:.4f}")

    return result, comps, has_j, count, vowel_map


def calc(japanese):
    # ⚠️ This path needs to be changed depending on the execution environment.
    cost_mode = "default"
    cost_mode = "calculated"

    max_chars = 100000  # 測定するテキストの文字数の最大値

    current_dir = os.path.dirname(os.path.abspath(__file__))
    if japanese:
        file_path = os.path.join(current_dir, "..", "data", "jap-n.txt")
    else:
        file_path = os.path.join(current_dir, "..", "data", "English_sample.txt")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text_to_check = f.read()

        if len(text_to_check) > max_chars:
            text_to_check = text_to_check[:max_chars]

        text_alt = None
        if japanese:
            text_alt = (
                text_to_check.replace("ja", "zya")
                .replace("ji", "zi")
                .replace("ju", "zu")
                .replace("je", "zxe")
                .replace("jo", "zyo")
                .replace("Ja", "Zya")
                .replace("Ji", "Zi")
                .replace("Ju", "Zu")
                .replace("Je", "Zxe")
                .replace("Jo", "Zyo")
                .replace("tye", "txe")
                .replace("Tye", "Txe")
                .replace("che", "txe")
                .replace("Che", "Txe")
                .replace("she", "sxe")
                .replace("She", "Sxe")
                .replace("sye", "sxe")
                .replace("Sye", "Sxe")
                .replace("cye", "txe")
                .replace("Cye", "Txe")
                .replace("nye", "nxe")
                .replace("Nye", "Nxe")
                .replace("hye", "hxe")
                .replace("Hye", "Hxe")
                .replace("mye", "mxe")
                .replace("Mye", "Mxe")
                .replace("rye", "rxe")
                .replace("Rye", "Rxe")
                .replace("gye", "gxe")
                .replace("Gye", "Gxe")
                .replace("bye", "bxe")
                .replace("Bye", "Bxe")
                .replace("pye", "pxe")
                .replace("Pye", "Pxe")
                .replace("ye", "ixe")
                .replace("Ye", "Ixe")
            )

        print("-" * 50)
        print(f"File: '{file_path}' (Japanese Mode: {japanese})")
        print(f"Max Chars: {max_chars}")
        print("-" * 50)

        # 評価する形状モードのリスト
        if cost_mode == "calculated":
            # board_modes = ["row_staggered", "ortholinear", "column_staggered"]
            board_modes = ["row_staggered"]
        else:
            board_modes = [
                "row_staggered"
            ]  # default モードでは形状モードは無関係（固定マトリクス）

        for b_mode in board_modes:
            print(f"\n=== Board Mode: {b_mode.upper()} ===")

            # 1. 基準となるQWERTYのスコアを計算
            qwerty_layout = "qwertyuiopasdfghjkl;zxcvbnm,./"
            qwerty_score_orig, _, _, _, _ = evaluate_layout(
                "QWERTY",
                qwerty_layout,
                text_to_check,
                cost_mode,
                board_mode=b_mode,
                norm=1.0,
                silent=True,
            )
            if text_alt:
                qwerty_score_alt, _, _, _, _ = evaluate_layout(
                    "QWERTY",
                    qwerty_layout,
                    text_alt,
                    cost_mode,
                    board_mode=b_mode,
                    norm=1.0,
                    silent=True,
                )
                qwerty_norm = min(qwerty_score_orig, qwerty_score_alt)
            else:
                qwerty_norm = qwerty_score_orig

            # 2. 評価する共通レイアウトのリスト
            layouts_to_test = [
                ("QWERTY", "qwertyuiopasdfghjkl;zxcvbnm,./"),
                #("Stream2", "qprdkvcuy;asntwmheiozxlgbjf,./", {"c_k": True}),
                #("Stream3", "qprdkvjuy;asntwmheiozxlgbcf,./", {"c_k": True}),
                #("Wakasagi ", "qprdcbkuyxatnswmheio/,lgjfv;z."),
                #("FMIX12f", "qwfrkylup;asdtghneiozxcvbjm,./", {"c_k": True}),
                #("TwoFace r2.0", "qwerfylupjasdtghneiozxcvbkm,./"),
                # ("TwoFace r2.1", "qwerfylupjasdtgmneiozxcvbkh,./"),
                #("TwoFace r2.2", "qwerfkluyjasdtghneiozxcvbpm,./"),
                # ("TwoFace r2.3", "qwerfjluykasdtghneiozxcvbpm,./"),
                # ("Arensito", "ql,p/;fudkarenbgsitozw.hjvcymx"),
                # ("FMIX", "qwldkjfuy;asrtghneiozxcvbpm,./", {"c_k": True}),
                #("FMIX16", "qwldkjfuy;arstghneiozxcvbpm,./", {"c_k": True}),
                # ("FMIX16_2", "qwldjkfuy;arstghneiozxcvbpm,./"),
                #("MTGAP", "ypoujkdlcwinea,mhtsrqz/.:bfgvx", {"c_k": True}),
                # ("FMIX13f", "qwrfkylup;asdtghneiozxcvbjm,./", {"c_k": True}),
                # ("FMIX12", "qwlrkyfup;asdtghneiozxcvbjm,./"),
                # ("FMIX13", "qwrlkyfup;asdtghneiozxcvbjm,./", {"c_k": True}),
                #("Colemak", "qwfpgjluy;arstdhneiozxcvbkm,./", {"c_k": True}),
                #("ColemakDH", "qwfpbjluy;arstgmneiozxcdvkh,./", {"c_k": True}),
                #("FMIX14", "qwldkyfup;asrtghneiozxcvbjm,./"),
                #            ("FMIX14 fuj", 'qwldkyfuj;asrtghneiozxcvbpm,./'),
                #            ("FMIX14 vbk", 'qwldjyfup;asrtghneiozxcvbkm,./'),
                #("Canary", "wlypbzfou'crstgmneiaqjvdkxh/,.", {"c_k": True}),
                #("Dvorak", "/,.pyfgcrlaoeuidhtns;qjkxbmwvz", {"c_k": True}),
                #("aret", "qcufkzlpy;aretdmnoisjwxgbvh,./"),
                #("Stream   ", "qwrd;jluyxasntgvheiozpfcbkm,./"),
                ("oonishi", "qlu,.fwrypeiao-ktnshzxcv;gdmjb"),
                #("Boo", ",.ucvqfdlyaoesgbntri;x/wzphmkj"),
                # ("Stronk", "fdlbvjgou,strnkymaeizqxhpwc/;."),
                # ("aptv3", "wgdfbqluoyrsthkjneaixcmpvz,.;/"),
                # ("kotone", "qwdrfjluyxnstegceaiozpmhbkv,./"),
            ]

            # 3. 日本語モードの場合は、日本語特化配列を追加
            if japanese:
                layouts_to_test.extend(
                    [
                         (
                             "minato-simple",
                             "jwrdf;luyxns[k,-]tg[nn]aeiozpmhbvj,./",
                         ),
                         (
                             "minato",
                             "jwrdf;[yu,l][u,unn][yo]xnsktg[nn,ann][a,ann][e,enn][i,inn][o,onn]zpmh[b,v][-,a-][ya,yan],./",
                        ),
                        (
                            "tsumugi",
                            "jwrmf;lexxnstkg[nn][i,inn]aouzpd[h,v]b[-,i-]y,./",
                        ),
                        (
                            "seoto",
                            "pzhf^^[yo]ow[ya]dsntgla[i,nn][u,-]ebrmk^y,[yu].v",
                        ),
                        (
                            "tsumugi2",
                            "jwrmf;le,xnstkg[nn][i,inn]aouzpd[h,v]b[-,i-]yx./",
                        ),
                        (
                            "xxx",
                            "jwrmf;uyoxnstkg[nn][a,ann]iuozpd[h,v]b[-,a-]e,./",
                        ),
                        # (
                        #     "minato-ex",
                        #     "jwrdf;[yu,l]u[yo]xnsktg[nn,ann]a[e,xe][i,xi]ozpm[h,ou][b,v][-,a-][ya,ya],./",
                        # ),
                        #("FMIX13R", "qwdrfylup;ask[t,-]ghneiozxcvbjm,./"),
                    ]
                )

            # 4. ループで一括スコアリング
            for item in layouts_to_test:
                name = item[0]
                layout = item[1]
                opts = item[2] if len(item) > 2 else {}
                use_c = opts.get("c_k", False) if japanese else False

                score_orig, comps_orig, has_j_orig, count_orig, vmap_orig = (
                    evaluate_layout(
                        name,
                        layout,
                        text_to_check,
                        cost_mode,
                        board_mode=b_mode,
                        norm=qwerty_norm,
                        silent=True,
                        c_k=use_c,
                    )
                )
                if text_alt:
                    score_alt, comps_alt, has_j_alt, count_alt, vmap_alt = (
                        evaluate_layout(
                            name,
                            layout,
                            text_alt,
                            cost_mode,
                            board_mode=b_mode,
                            norm=qwerty_norm,
                            silent=True,
                            c_k=use_c,
                        )
                    )
                    if japanese and not has_j_orig:
                        best_score = score_alt
                        best_comps = comps_alt
                        best_count = count_alt
                        best_vmap = vmap_alt
                        label = "Alt(zya)"
                    else:
                        is_orig = score_orig <= score_alt
                        best_score = score_orig if is_orig else score_alt
                        best_comps = comps_orig if is_orig else comps_alt
                        best_count = count_orig if is_orig else count_alt
                        best_vmap = vmap_orig if is_orig else vmap_alt
                        label = "Orig" if is_orig else "Alt(zya)"
                else:
                    best_score = score_orig
                    best_comps = comps_orig
                    best_count = count_orig
                    best_vmap = vmap_orig
                    label = "Orig"

                if use_c:
                    v_str = ",".join(
                        f"{best_vmap[v]}{v}" for v in ["a", "i", "u", "e", "o"]
                    )
                    label += f", c_k({v_str})"

                print(
                    f"[{cost_mode.upper():<10}] Layout: {name:<12} : Score: {best_score:.4f} ({label})"
                )

                # Format the components breakdown
                if best_comps:
                    comp_names = [
                        "Static",
                        "Move",
                        "HandSplit",
                        "Tendon",
                        "Flexion",
                        "SFB",
                        "SFS",
                        "Scissor",
                        "FSS",
                        "Redirect",
                        "Roll",
                        "RowJump",
                        "LSS",
                        "HandFatigue",
                        "FingerFatigue",
                    ]
                    display_comps = list(best_comps)

                    if name == "QWERTY" and (not text_alt or label.startswith("Orig")):
                        # Save qwerty_total_comp globally (a bit hacky but it works since QWERTY is first)
                        global qwerty_total_comp
                        qwerty_total_comp = sum(display_comps)

                    if "qwerty_total_comp" in globals() and qwerty_total_comp > 0:
                        comp_strs = []
                        for c_name, c_val in zip(comp_names, display_comps):
                            pct = (c_val) / qwerty_total_comp * 100
                            comp_strs.append(f"{c_name}:{pct:.2f}pt")
                        avg_c = (
                            (sum(display_comps) / best_count) if best_count > 0 else 0
                        )
                        print(
                            "    Breakdown -> "
                            + " | ".join(comp_strs)
                            + f" (Strokes: {best_count:,}, Avg/Stroke: {avg_c:.2f})"
                        )

        print("-" * 50)

    except FileNotFoundError:
        print(
            f"\nError: File '{file_path}' not found. Please check the path.",
            file=sys.stderr,
        )
    except Exception as e:
        print(f"\nAn error occurred: {e}", file=sys.stderr)


if __name__ == "__main__":
    calc(False)
    calc(True)

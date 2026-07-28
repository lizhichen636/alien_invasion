import time
from enum import Enum
from typing import Optional, List
from dataclasses import dataclass


class PowerUpType(Enum):
    """Enumeration of power-up ability types."""
    BULLET_COUNT = "bullet_count"
    BULLET_PIERCE = "bullet_pierce"
    EXTRA_BULLET = "extra_bullet"


@dataclass
class PowerUpAbility:
    """Data model for power-up ability."""
    ability_id: PowerUpType
    name: str
    description: str
    icon_path: Optional[str] = None
    is_selected: bool = False
    is_active: bool = False
    activation_time: Optional[float] = None
    duration: Optional[int] = None  # in milliseconds for timed effects
    stack_count: int = 0  # 该能力被选中的叠加次数
    
    def activate(self):
        """Mark ability as active and increment stack."""
        self.is_active = True
        self.is_selected = True
        self.stack_count += 1
        self.activation_time = time.time()
        
    def deactivate(self):
        """Mark ability as inactive."""
        self.is_active = False
        self.activation_time = None
        
    def is_expired(self):
        """Check if timed ability has expired."""
        if self.duration is None or self.activation_time is None:
            return False
        elapsed = (time.time() - self.activation_time) * 1000  # Convert to ms
        return elapsed >= self.duration


@dataclass
class GameTimer:
    """Data model for game timer tracking."""
    start_time: float = 0.0
    total_seconds: float = 0.0
    is_running: bool = False
    boss_start_time: Optional[float] = None
    boss_duration: Optional[float] = None
    last_boss_duration: Optional[float] = None
    
    def start(self):
        """Start the timer."""
        self.start_time = time.time()
        self.is_running = True
        
    def pause(self):
        """Pause the timer."""
        if self.is_running:
            self.total_seconds += time.time() - self.start_time
            self.is_running = False
            
    def resume(self):
        """Resume the timer."""
        if not self.is_running:
            self.start_time = time.time()
            self.is_running = True
            
    def get_elapsed(self):
        """Get elapsed time in seconds."""
        if not self.is_running:
            return self.total_seconds
        return self.total_seconds + (time.time() - self.start_time)
        
    def start_boss_timer(self):
        """Start boss fight timer."""
        self.boss_start_time = time.time()
        
    def stop_boss_timer(self):
        """Stop boss fight timer and record duration."""
        if self.boss_start_time:
            self.boss_duration = time.time() - self.boss_start_time
            self.last_boss_duration = self.boss_duration
            self.boss_start_time = None
            
    def get_boss_duration(self):
        """Get current boss fight duration."""
        if self.boss_start_time:
            return time.time() - self.boss_start_time
        return self.boss_duration


@dataclass
class AbilitySelectionState:
    """State tracking for ability selection interface."""
    is_active: bool = False
    selection_complete: bool = False
    options: Optional[List[PowerUpAbility]] = None
    selected_index: Optional[int] = None
    display_dimensions: tuple = (500, 420)
    display_position: tuple = (0, 0)
    
    def set_options(self, abilities: List[PowerUpAbility]):
        """Set the available ability options."""
        self.options = abilities
        self.selected_index = None
        self.selection_complete = False
    
    def select(self, index: int):
        """Select an ability by index."""
        if self.options and 0 <= index < len(self.options):
            self.selected_index = index
            self.options[index].activate()
    
    def get_selected_ability(self) -> Optional[PowerUpAbility]:
        """Get the currently selected ability, or None."""
        if self.selected_index is not None and self.options:
            return self.options[self.selected_index]
        return None
    
    def reset(self):
        """Reset selection state for a new selection round."""
        self.is_active = False
        self.selection_complete = False
        self.selected_index = None
    selection_complete: bool = False
    display_position: tuple = (0, 0)  # (x, y)
    display_dimensions: tuple = (400, 300)  # (width, height)
    
    def reset(self):
        """Reset selection state."""
        self.is_active = False
        self.selected_index = None
        self.selection_complete = False
        
    def set_options(self, options: List[PowerUpAbility]):
        """Set available ability options."""
        self.options = options
        
    def select(self, index: int):
        """Select ability at given index."""
        if self.options and 0 <= index < len(self.options):
            self.selected_index = index
            # Deselect other options
            for i, option in enumerate(self.options):
                option.is_selected = (i == index)
                
    def get_selected_ability(self) -> Optional[PowerUpAbility]:
        """Get selected ability."""
        if self.selected_index is not None and self.options:
            return self.options[self.selected_index]
        return None
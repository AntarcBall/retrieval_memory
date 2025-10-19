from dataclasses import dataclass
from typing import List, Optional
import heapq

@dataclass
class Data:
    prompt: str
    answer: str
    options: List[str]

class MemoryItem:
    def __init__(self, data, certainty_score: int = 0, deferral_count: int = 0, last_state = None):
        self.data = data
        self.certainty_score = certainty_score  # Lower score = higher priority
        self.deferral_count = deferral_count
        self.last_state = last_state

    def __lt__(self, other):
        # For priority queue - lower certainty score has higher priority
        return self.certainty_score < other.certainty_score

class QuizEngine:
    def __init__(self, k_value: int = 5):
        self.main_queue = []  # Priority queue (min-heap based on certainty_score)
        self.deferred_queue = []  # FIFO queue for deferred items
        self.current_item = None
        self.k_value = k_value
        self.running = False

    def add_item(self, item: MemoryItem):
        heapq.heappush(self.main_queue, item)

    def get_next_item(self) -> Optional['MemoryItem']:
        # First check if we have deferred items that are ready
        ready_deferred_items = []
        remaining_deferred_items = []
        
        for item in self.deferred_queue:
            if item.deferral_count <= 0:
                # Update certainty score based on last state before moving to main queue
                if item.last_state == "NOPE":
                    item.certainty_score = 0  # Reset or significantly lower score
                elif item.last_state == "YET":
                    item.certainty_score = max(0, item.certainty_score + 1)  # Slight improvement
                ready_deferred_items.append(item)
            else:
                remaining_deferred_items.append(item)
        
        self.deferred_queue = remaining_deferred_items
        
        # Decrement deferral_count for remaining items
        for item in self.deferred_queue:
            item.deferral_count = max(0, item.deferral_count - 1)
        
        # Add ready deferred items to main queue
        for item in ready_deferred_items:
            heapq.heappush(self.main_queue, item)
        
        # Get next item from main queue
        if self.main_queue:
            self.current_item = heapq.heappop(self.main_queue)
            return self.current_item
        elif self.deferred_queue:
            # If main queue is empty but we have deferred items, take the first one
            self.current_item = self.deferred_queue.pop(0)
            return self.current_item
        
        return None

    def process_response(self, cognitive_state: str):
        if not self.current_item:
            return
            
        if cognitive_state == "OK":
            # Increase certainty score (lower priority)
            self.current_item.certainty_score += 2
            self.current_item.deferral_count = 0
            heapq.heappush(self.main_queue, self.current_item)
        elif cognitive_state in ["YET", "NOPE"]:
            # Mark as deferred with k_value deferrals
            self.current_item.last_state = cognitive_state
            self.current_item.deferral_count = self.k_value
            self.deferred_queue.append(self.current_item)
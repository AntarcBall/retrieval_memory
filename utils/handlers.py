import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datas.models import QuizEngine

class ScoreManager:
    def __init__(self, n_seconds: int = 3):
        self.n_seconds = n_seconds

    def determine_state(self, user_input: str, time_taken: float) -> str:
        """
        Determine cognitive state based on user input and time taken
        """
        if user_input == "umm":
            return "NOPE"
        elif time_taken >= self.n_seconds:
            return "NOPE" if user_input == "timeout" else "YET"
        else:
            return "OK"

class InputHandler:
    def __init__(self, ui_controller, quiz_engine: 'QuizEngine', score_manager):
        self.ui_controller = ui_controller
        self.quiz_engine = quiz_engine
        self.score_manager = score_manager
        self.start_time = None
        self.timeout_id = None

    def start_timer(self, timeout_seconds: int):
        """
        Start the response timer
        """
        self.start_time = time.time()
        # Cancel any existing timeout
        if self.timeout_id:
            self.ui_controller.root.after_cancel(self.timeout_id)
        
        # Schedule timeout
        self.timeout_id = self.ui_controller.root.after(timeout_seconds * 1000, self.on_timeout)

    def on_know_button_click(self):
        """
        Handle know button click
        """
        if self.timeout_id:
            self.ui_controller.root.after_cancel(self.timeout_id)
        
        if self.start_time:
            time_taken = time.time() - self.start_time
        else:
            time_taken = 0
            
        cognitive_state = self.score_manager.determine_state("know", time_taken)
        self.quiz_engine.process_response(cognitive_state)
        self.ui_controller.handle_response(cognitive_state)

    def on_umm_button_click(self):
        """
        Handle umm button click
        """
        if self.timeout_id:
            self.ui_controller.root.after_cancel(self.timeout_id)
        
        if self.start_time:
            time_taken = time.time() - self.start_time
        else:
            time_taken = 0
            
        cognitive_state = self.score_manager.determine_state("umm", time_taken)
        self.quiz_engine.process_response(cognitive_state)
        self.ui_controller.handle_response(cognitive_state)

    def on_timeout(self):
        """
        Handle timeout event
        """
        cognitive_state = self.score_manager.determine_state("timeout", self.score_manager.n_seconds)
        self.quiz_engine.process_response(cognitive_state)
        self.ui_controller.handle_response(cognitive_state)
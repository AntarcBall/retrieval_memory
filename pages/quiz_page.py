import tkinter as tk
from tkinter import messagebox
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datas.models import QuizEngine
    from utils.handlers import InputHandler, ScoreManager

class QuizPage:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.quiz_engine: QuizEngine = None
        self.input_handler: InputHandler = None
        self.score_manager: ScoreManager = None
        
        # Create UI components
        self.setup_ui()

    def setup_ui(self):
        self.root.title("Memory Quiz App")
        self.root.geometry("800x600")
        
        # Background
        self.bg_frame = tk.Frame(self.root, bg="#f0f0f0", width=800, height=600)
        self.bg_frame.pack(fill=tk.BOTH, expand=True)
        
        # Quiz card
        self.card_frame = tk.Frame(self.bg_frame, bg="white", relief=tk.RAISED, bd=2)
        self.card_frame.place(relx=0.5, rely=0.4, anchor=tk.CENTER, width=400, height=200)
        
        self.prompt_label = tk.Label(
            self.card_frame, 
            text="Click Start to Begin", 
            font=("Arial", 24), 
            bg="white",
            wraplength=350
        )
        self.prompt_label.pack(expand=True)
        
        # Buttons frame
        self.buttons_frame = tk.Frame(self.bg_frame, bg="#f0f0f0")
        self.buttons_frame.place(relx=0.5, rely=0.7, anchor=tk.CENTER)
        
        # Know button
        self.know_button = tk.Button(
            self.buttons_frame,
            text="I know",
            font=("Arial", 16),
            bg="#4CAF50",
            fg="white",
            width=10,
            height=2,
            command=self.on_know_click
        )
        self.know_button.pack(side=tk.LEFT, padx=20)
        
        # Umm button
        self.umm_button = tk.Button(
            self.buttons_frame,
            text="Umm...",
            font=("Arial", 16),
            bg="#FF9800",
            fg="white",
            width=10,
            height=2,
            command=self.on_umm_click
        )
        self.umm_button.pack(side=tk.LEFT, padx=20)
        
        # Reset button
        self.reset_button = tk.Button(
            self.root,
            text="Reset",
            font=("Arial", 12),
            bg="#f44336",
            fg="white",
            width=10,
            height=1,
            command=self.on_reset_click
        )
        self.reset_button.place(relx=0.95, rely=0.05, anchor=tk.NE)
        
        # Start button - prominently placed in the center
        self.start_button = tk.Button(
            self.root,
            text="Start Quiz",
            font=("Arial", 16, "bold"),
            bg="#2196F3",
            fg="white",
            width=15,
            height=2,
            command=self.on_start_click
        )
        self.start_button.place(relx=0.5, rely=0.85, anchor=tk.CENTER)

    def on_know_click(self):
        if self.input_handler and self.quiz_engine and self.quiz_engine.running:
            self.input_handler.on_know_button_click()

    def on_umm_click(self):
        if self.input_handler and self.quiz_engine and self.quiz_engine.running:
            self.input_handler.on_umm_button_click()

    def on_reset_click(self):
        self.reset_quiz()
        
    def on_start_click(self):
        if self.quiz_engine and not self.quiz_engine.running:
            self.start_quiz()

    def load_default_data(self):
        # Load default example data
        from utils.preprocessing import QuizEngineLoader
        default_data = {
            "Fruits": ["apple", "banana", "strawberry"],
            "Vegetables": ["carrot", "spinach", "cucumber"],
            "Meat": ["beef", "pork", "chicken"]
        }
        
        loader = QuizEngineLoader(k_value=5)
        self.quiz_engine = loader.load_from_category_map(default_data)
        
        # Set up the other components
        from utils.handlers import ScoreManager, InputHandler
        self.score_manager = ScoreManager(n_seconds=5)  # 5 second timeout
        self.input_handler = InputHandler(self, self.quiz_engine, self.score_manager)

    def start_quiz(self):
        if not self.quiz_engine:
            messagebox.showerror("Error", "No quiz data loaded!")
            return
            
        self.quiz_engine.running = True
        self.start_button.config(state=tk.DISABLED)
        
        # Start the first question
        self.next_question()

    def reset_quiz(self):
        # Reload default data
        self.load_default_data()
        
        # Reset UI
        self.prompt_label.config(text="Click Start to Begin")
        self.start_button.config(text="Start Quiz", state=tk.NORMAL)
        self.quiz_engine.running = False
        
        # Cancel any active timers
        if self.input_handler and self.input_handler.timeout_id:
            self.root.after_cancel(self.input_handler.timeout_id)

    def next_question(self):
        if not self.quiz_engine.running:
            return
            
        item = self.quiz_engine.get_next_item()
        if item:
            self.prompt_label.config(text=item.data.prompt)
            
            # Start timer for this question
            if self.input_handler:
                self.input_handler.start_timer(self.score_manager.n_seconds)
        else:
            # Quiz completed
            self.quiz_engine.running = False
            self.prompt_label.config(text="Quiz Completed!")
            self.start_button.config(text="Start New Quiz", state=tk.NORMAL)
            
    def handle_response(self, cognitive_state):
        # If it was a NOPE response, show the answer for a short time
        if cognitive_state == "NOPE" and self.quiz_engine.current_item:
            original_text = self.quiz_engine.current_item.data.prompt
            answer_text = self.quiz_engine.current_item.data.answer
            
            # Temporarily show the answer
            self.prompt_label.config(text=f"Answer: {answer_text}")
            
            # Schedule the next question after showing the answer
            self.root.after(1500, lambda: self.after_showing_answer(original_text))
        else:
            # Move to next question immediately
            self.root.after(100, self.next_question)

    def after_showing_answer(self, original_prompt):
        # Update the prompt text back to the original
        self.prompt_label.config(text=original_prompt)
        # Now move to the next question
        self.next_question()
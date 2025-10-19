import tkinter as tk
from pages.quiz_page import QuizPage

def main():
    root = tk.Tk()
    app = QuizPage(root)
    # Load default data after initialization
    app.load_default_data()
    root.mainloop()

if __name__ == "__main__":
    main()
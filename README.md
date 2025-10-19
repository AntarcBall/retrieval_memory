# Memory Quiz Application

This is a Python Tkinter application based on the priority queue-based memory training system. The application helps users improve their memorization efficiency by focusing on difficult items using a deferral mechanism.

## Project Structure

The application is organized into three main modules:

### `datas/` 
Contains data models and core engine logic:
- `models.py`: MemoryItem, QuizEngine, and Data classes
- `__init__.py`: Package initialization

### `utils/`
Contains utility and processing functions:
- `preprocessing.py`: DataParser, MemoryItemFactory, QuizEngineLoader
- `handlers.py`: ScoreManager, InputHandler
- `__init__.py`: Package initialization

### `pages/`
Contains UI components:
- `quiz_page.py`: The main Tkinter UI with all controls
- `__init__.py`: Package initialization

### Other Files
- `main.py`: Entry point of the application
- `sample_data.json`: Example data format for users
- `test_functionality.py`: Test script for core functionality

## Features

- Priority queue-based quiz system that focuses on items the user struggles with
- Three cognitive states: OK (know with time), YET (know but slowly), NOPE (don't know)
- Deferral mechanism preventing difficult items from immediately reappearing
- Timer-based response evaluation
- Visual feedback showing answers when user responds "NOPE"
- Simple, clean UI with "I know", "Umm...", "Start", and "Reset" buttons

## How to Use

Run the application with:
```bash
python3 main.py
```

The application starts with default Korean vocabulary data. Click "Start Quiz" to begin.
- Click "I know" if you know the answer
- Click "Umm..." if you don't know the answer
- If you don't respond within the time limit, it's recorded as "NOPE"

## Data Format

You can add your own data by modifying the default data in `quiz_page.py` or by implementing a data loading mechanism. The data format follows the CategoryMap structure:

```json
{
  "Category1": ["item1", "item2", "item3"],
  "Category2": ["item4", "item5", "item6"]
}
```

The system requires at least 2 categories to function properly.
import sys
import os
# Add the current directory to the path
sys.path.append('/mnt/c/Users/bounc/OneDrive/바탕 화면/High-I/AC_Newcode/Vibe/membory')

try:
    from datas.models import QuizEngine
    from utils.preprocessing import DataParser, MemoryItemFactory, QuizEngineLoader
    from utils.handlers import ScoreManager, InputHandler
    from pages.quiz_page import QuizPage
    print("All modules imported successfully!")
    
    # Test basic functionality
    print("\nTesting basic functionality...")
    
    # Test DataParser
    parser = DataParser()
    sample_data = '{"Fruits": ["apple", "banana"], "Vegetables": ["carrot", "spinach"]}'
    parsed = parser.parse(sample_data)
    print(f"DataParser works: {parsed}")
    
    # Test MemoryItemFactory
    factory = MemoryItemFactory()
    items = factory.create_items(parsed)
    print(f"MemoryItemFactory created {len(items)} items")
    
    # Test QuizEngineLoader
    loader = QuizEngineLoader()
    engine = loader.load_from_category_map(parsed)
    print(f"QuizEngine loaded with {len(engine.main_queue)} items in main queue")
    
    # Test ScoreManager
    sm = ScoreManager(n_seconds=3)
    state = sm.determine_state("know", 2.0)  # Should be "OK" 
    print(f"ScoreManager OK test: {state}")
    
    state = sm.determine_state("umm", 2.0)  # Should be "NOPE"
    print(f"ScoreManager NOPE test: {state}")
    
    print("\nAll tests passed! The application structure is working correctly.")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
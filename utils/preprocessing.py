import json
from typing import Dict, List, Any, TYPE_CHECKING
from datas.models import MemoryItem, Data

if TYPE_CHECKING:
    from datas.models import QuizEngine

class DataParser:
    def __init__(self):
        pass

    def parse(self, raw_data: str) -> Dict[str, List[str]]:
        """
        Parse raw JSON string into CategoryMap
        """
        try:
            parsed_data = json.loads(raw_data)
            
            # Validate structure
            if not isinstance(parsed_data, dict):
                raise ValueError("Data must be a dictionary/JSON object")
                
            # Validate keys and values
            for key, value in parsed_data.items():
                if not isinstance(key, str):
                    raise ValueError(f"Category keys must be strings, got {type(key)} for key {key}")
                if not isinstance(value, list):
                    raise ValueError(f"Values must be arrays, got {type(value)} for category {key}")
                for item in value:
                    if not isinstance(item, str):
                        raise ValueError(f"All items in category {key} must be strings, got {type(item)}")
            
            # Check that we have at least 2 categories
            if len(parsed_data) < 2:
                raise ValueError("Must have at least 2 categories for meaningful quizzes")
                
            return parsed_data
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {str(e)}")

class MemoryItemFactory:
    def __init__(self):
        pass

    def create_items(self, category_map: Dict[str, List[str]]) -> List[MemoryItem]:
        """
        Create MemoryItem objects from CategoryMap
        """
        # Collect all categories as options
        all_options = list(category_map.keys())
        
        memory_items = []
        
        # Create an item for each prompt in each category
        for answer, prompts in category_map.items():
            for prompt in prompts:
                data = Data(prompt=prompt, answer=answer, options=all_options)
                item = MemoryItem(data=data, certainty_score=0, deferral_count=0, last_state=None)
                memory_items.append(item)
        
        return memory_items

class QuizEngineLoader:
    def __init__(self, k_value: int = 5):
        self.k_value = k_value

    def load_from_category_map(self, category_map: Dict[str, List[str]]) -> 'QuizEngine':
        """
        Load a quiz engine from a category map
        """
        # Create items from category map
        factory = MemoryItemFactory()
        items = factory.create_items(category_map)
        
        # Create and configure engine
        from datas.models import QuizEngine
        engine = QuizEngine(k_value=self.k_value)
        
        # Add all items to main queue
        for item in items:
            engine.add_item(item)
        
        return engine
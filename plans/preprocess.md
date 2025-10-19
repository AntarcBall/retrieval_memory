## 데이터 전처리 및 엔진 초기화 기획서

### 1. 제안 자료 형태: `CategoryMap`

암기 항목의 분류를 위한 기본 자료 구조로 **`CategoryMap` (Key-Value) 형태**를 제안함.

- **구조:** $JSON$ 객체 (혹은 $Python$의 $Dictionary$).
    
- **$Key$:** 문자열. 암기 항목이 속한 **'범주' (정답)** 를 의미함.
    
- **$Value$:** 문자열 배열. 해당 범주에 속하는 **'항목' (문제)** 들의 목록임.
    
- **예시 $JSON$:**
    
    JSON
    
    ```
    {
      "과일": ["사과", "바나나", "딸기"],
      "채소": ["당근", "시금치", "오이"],
      "육류": ["소고기", "돼지고기", "닭고기"]
    }
    ```
    
- **존재 조건:** 의미 있는 퀴즈(배타 집합 구분)가 성립하기 위해, $Key$ (범주)는 **최소 2개 이상** 존재해야 함.
    

---

### 2. 전처리 및 초기화 모듈

#### A. `DataParser` (데이터 파서)

- **책임:** 사용자로부터 입력받은 원본 데이터($JSON$ 등)를 검증하고, 시스템이 사용할 수 있는 `CategoryMap` 객체로 변환함.
    
- **주요 기능:**
    
    1. 입력 데이터가 유효한 $JSON$ 형식인지 확인(parse)함.
        
    2. $JSON$이 `CategoryMap` 구조( $Key$: $String$, $Value$: $Array$)를 따르는지 검증함.
        
    3. 범주($Key$)의 개수가 2개 이상인지 확인함. (1개 이하면 퀴즈 성립 불가)
        
    4. 검증에 실패하면 예외(Error)를 반환함.
        
    5. 성공 시, 유효한 `CategoryMap` 객체를 `MemoryItemFactory`에 전달함.
        

#### B. `MemoryItemFactory` (항목 생성기)

- **책임:** `DataParser`로부터 `CategoryMap`을 받아, `QuizEngine`이 사용할 `MemoryItem` 객체들의 리스트를 생성함.
    
- **주요 기능:**
    
    1. `CategoryMap`의 모든 $Key$(범주) 목록을 추출하여 '전체 선택지'(`all_options`) 리스트를 생성함. (예: `["과일", "채소", "육류"]`)
        
    2. `CategoryMap`을 순회하며 각 '항목'(예: "사과")에 대한 `MemoryItem` 객체를 생성함.
        
    3. 이때 `MemoryItem`의 `data` 속성을 다음과 같이 구체화하여 설정함:
        
        - `data.prompt`: 문제 (예: "사과")
            
        - `data.answer`: 정답 (예: "과일")
            
        - `data.options`: 전체 선택지 (예: `["과일", "채소", "육류"]`)
            
    4. `MemoryItem`의 초기 상태를 설정함:
        
        - `certainty_score`: 0 (초기값)
            
        - `deferral_count`: 0 (초기값)
            
        - `last_state`: $null$
            
    5. 생성된 모든 `MemoryItem` 객체들을 단일 리스트로 취합하여 `QuizEngineLoader`에 반환함.
        

#### C. `QuizEngineLoader` (엔진 로더)

- **책임:** `MemoryItem` 리스트를 받아 `QuizEngine`을 생성하고, 퀴즈 세션을 시작할 준비를 완료함.
    
- **주요 기능:**
    
    1. `MemoryItemFactory`로부터 `MemoryItem` 객체 리스트를 전달받음.
        
    2. `k_value` (유예 횟수) 등 필요한 설정값으로 `QuizEngine`의 새 인스턴스(instance)를 생성함.
        
    3. `MemoryItem` 리스트를 순회하며, 각 항목을 `QuizEngine`의 `main_queue` (우선순위 큐)에 `push`함.
        
        - 모든 항목이 동일한 `certainty_score`(0)를 가지므로, 큐는 초기에 이 항목들을 내부 로직에 따라 정렬함.
            
    4. `QuizEngine`의 상태를 '준비 완료(Ready)'로 설정하고, 첫 번째 `pop`(퀴즈 시작)을 대기함.
        

---

### 3. 초기화 워크플로우

1. 사용자가 원본 데이터($JSON$)를 서비스에 입력함.
    
2. `DataParser`가 입력을 받아 **'2-A'** 의 검증 및 파싱을 수행함.
    
3. `DataParser`가 유효한 `CategoryMap`을 `MemoryItemFactory`에 전달함.
    
4. `MemoryItemFactory`가 `CategoryMap`의 $Key$ 목록(예: `["과일", "채소", "육류"]`)을 `all_options`로 확보함.
    
5. `MemoryItemFactory`가 `CategoryMap`의 "과일" $Key$의 "사과" 항목을 처리함:
    
    - `new MemoryItem` 생성:
        
        - `data`: `{ prompt: "사과", answer: "과일", options: ["과일", "채소", "육류"] }`
            
        - `certainty_score`: 0
            
        - `deferral_count`: 0
            
6. `MemoryItemFactory`가 모든 항목(바나나, 딸기, 당근...)에 대해 **'5'** 번 과정을 반복하여, `MemoryItem` 객체들의 리스트를 생성함.
    
7. `QuizEngineLoader`가 이 리스트를 전달받음.
    
8. `QuizEngineLoader`가 `new QuizEngine(k=5)`와 같이 엔진 인스턴스를 생성함.
    
9. `QuizEngineLoader`가 리스트의 모든 `MemoryItem`을 `QuizEngine.main_queue.push()`를 통해 삽입함.
    
10. `QuizEngineLoader`가 시스템에 '초기화 완료' 신호를 보냄.
    
11. 시스템(UI)은 `QuizEngine`의 첫 번째 항목(예: "당근")을 사용자에게 제시하며 퀴즈 이터레이션(iteration)을 개시함.
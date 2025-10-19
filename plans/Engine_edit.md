'Umm' 버튼($UmmButton$) 도입은 사용자의 입력을 '안다'/'모른다'의 이진 선택에서 '안다'/'모르겠다(Umm)'로 변경함. 이는 `InputHandler`와 `ScoreManager`의 로직 변경 및 $UI$ 피드백을 위한 모듈 추가를 필요로 함.

### A. 수정/추가 모듈 정의

#### 1. `InputHandler` (수정)

- **기능 (변경):**
    
    - $N$초 타이머를 작동시킴.
        
    - `KnowButton` 클릭, `UmmButton` 클릭, 또는 타임아웃 이벤트를 감지함.
        
    - 발생한 이벤트(버튼 종류, 소요 시간)를 `ScoreManager`에 전달함.
        

#### 2. `ScoreManager` (수정)

- **기능 (변경):**
    
    - `InputHandler`로부터 입력 이벤트( `KnowButton` 클릭, `UmmButton` 클릭, 타임아웃)와 소요 시간을 전달받음.
        
    - 이를 조합하여 '인지 상태'($OK$, $YET$, $NOPE$)를 판정함.
        
    - `UmmButton` 클릭은 항상 $NOPE$로 판정함.
        

#### 3. `UIController` (신규)

- **책임:** `QuizEngine`의 상태나 `ScoreManager`의 판정 결과를 $UI$에 시각적으로 반영함.
    
- **주요 기능:**
    
    - `QuizCard`의 `PromptText`를 갱신함.
        
    - **(신규)** $NOPE$ 판정 시, `QuizCard`의 내용을 '정답'으로 일시적(예: 1.5초)으로 변경하는 피드백을 수행함.
        

### B. 'Umm' 버튼 반영 상태 판정 로직 (`ScoreManager` 수행)

- **입력:** `InputEvent` ( `KnowButton` 클릭, `UmmButton` 클릭, 타임아웃), `TimeTaken`, `N_Seconds`
    
- **출력:** '인지 상태' (`CognitiveState`)
    

1. `InputEvent` == `UmmButton` 클릭 $\rightarrow$ **$NOPE$**
    
2. `InputEvent` == 타임아웃 $\rightarrow$ **$NOPE$**
    
3. `InputEvent` == `KnowButton` 클릭 AND `TimeTaken` $>=$ `N_Seconds` (기준 시간 초과) $\rightarrow$ **$YET$**
    
4. `InputEvent` == `KnowButton` 클릭 AND `TimeTaken` $<$ `N_Seconds` (기준 시간 내) $\rightarrow$ **$OK$**
    

### C. 'Umm' 버튼 클릭 시 핵심 워크플로우 (1 Iteration 수정)

1. **항목 제시 (Engine $\rightarrow$ UI):**
    
    - `QuizEngine`이 `main_queue`에서 `current_item`을 `pop`함.
        
    - `UIController`가 `current_item.data.prompt` (예: "apple")를 `QuizCard`에 표시함.
        
2. **입력 대기 (Handler):**
    
    - `InputHandler`가 타이머($N$초)를 시작하고 `KnowButton` 또는 `UmmButton` 클릭을 대기함.
        
3. **상태 판정 (Manager):**
    
    - 사용자 입력(또는 타임아웃) 발생 시, `InputHandler`는 결과를 `ScoreManager`에 전달함.
        
    - `ScoreManager`는 'B. 상태 판정 로직'에 따라 `CognitiveState`($OK$, $YET$, $NOPE$)를 판정하여 `QuizEngine`과 `UIController`에 전달함.
        
4. **항목 처리 (Engine 및 UI):**
    
    - `QuizEngine`과 `UIController`는 `CognitiveState`에 따라 분기하여 처리함.
        
    - **CASE 1: $OK$ 또는 $YET$**
        
        - (기존과 동일) `QuizEngine`이 `current_item`의 `certainty_score`를 조정함.
            
        - $OK$는 `main_queue`에, $YET$은 `deferred_queue`에 ( $k$회 유예와 함께) 삽입함.
            
        - `UIController`가 다음 항목을 `QuizEngine`에서 가져와 즉시 제시함.
            
    - **CASE 2: $NOPE$ ( `UmmButton` 클릭 또는 타임아웃)**
        
        - **(신규 $UI$ 피드백)** `UIController`가 `QuizCard`의 텍스트를 `current_item.data.answer` (예: "과일")로 변경하여 **일시적(1.5초)으로 노출함.**
            
        - **(엔진 로직)** `QuizEngine`이 `current_item`의 `last_state`를 $NOPE$로 기록하고 `deferral_count`를 $k$로 설정하여 `deferred_queue`에 삽입함.
            
        - **(다음 진행)** 1.5초의 정답 노출이 끝난 후, `UIController`가 다음 항목을 `QuizEngine`에서 가져와 제시함.
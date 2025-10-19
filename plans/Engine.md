## 암기 서비스 모듈화 기획서

### 1. 개요

본 문서는 사용자의 암기 효율을 극대화하기 위한 웹 서비스의 핵심 로직을 정의함. 시스템은 **우선순위 큐(Priority Queue)** 를 기반으로 작동하며, 사용자의 단순 응답('안다/모른다')을 $N$초 타이머와 결합하여 '인지 상태'($OK$, $YET$, $NOPE$)로 변환함.

핵심 원칙은 $NOPE$ 또는 $YET$ 항목이 즉시 재등장하여 단기 기억으로 처리되는 것을 방지하는 것임. 이를 위해 **유예 반복(Deferral Iteration)** 메커니즘을 도입함.

---

### 2. 핵심 모듈 정의

#### A. `MemoryItem` (암기 항목 객체)

- **속성:**
    
    - `data`: 퀴즈의 내용 (예: '사과', 'Apple').
        
    - `certainty_score` (확실점수): 항목의 암기 확실도를 나타내는 정수. **점수가 낮을수록 불확실**하며 우선순위가 높음.
        
    - `deferral_count` (유예 카운트): $k$회 유예가 필요한 경우, 남은 반복 횟수를 저장함. 0일 경우 유예 상태가 아님.
        
    - `last_state` (최종 인지상태): 직전 퀴즈의 결과($OK$, $YET$, $NOPE$)를 저장함.
        

#### B. `QuizEngine` (퀴즈 세션 엔진)

- **속성:**
    
    - `main_queue` (메인 큐): **우선순위 큐**로 구현됨. `MemoryItem`의 `certainty_score`를 기준으로 최소 힙(Min-Heap) 정렬을 수행함. (가장 점수 낮은 항목이 1순위)
        
    - `deferred_queue` (유예 큐): `deferral_count`가 1 이상인 `MemoryItem`이 대기하는 일반 큐(FIFO) 또는 리스트.
        
    - `current_item` (현재 항목): 사용자에게 현재 노출된 `MemoryItem`.
        
    - `k_value` (유예 설정값): $YET$ 또는 $NOPE$ 발생 시 부여할 기본 유예 반복 횟수(예: $k=5$).
        

#### C. `InputHandler` (사용자 입력 처리기)

- **기능:**
    
    - 세션 시작 시 $N$초 타이머를 작동시킴.
        
    - 사용자의 키보드/마우스 입력을 감지함 ('안다' / '모른다').
        
    - 입력 결과(입력값, 소요 시간)를 `QuizEngine`에 전달함.
        

#### D. `ScoreManager` (상태 판정 및 점수 관리기)

- **기능:**
    
    - `InputHandler`로부터 입력값(안다/모른다/타임아웃)과 소요 시간을 전달받음.
        
    - 이를 조합하여 '인지 상태'($OK$, $YET$, $NOPE$)를 판정함.
        
    - 판정된 상태에 따라 `certainty_score` 변동 규칙을 `QuizEngine`에 반환함.
        

---

### 3. 상태 판정 로직 (`ScoreManager` 수행)

- **입력:** `UserInput` (안다, 모른다), `TimeTaken` (소요 시간), `N_Seconds` (기준 시간)
    
- **출력:** '인지 상태' (`CognitiveState`)
    

1. `UserInput` == '모른다' $\rightarrow$ **$NOPE$**
    
2. `TimeTaken` $>=$ `N_Seconds` (타임아웃) $\rightarrow$ **$NOPE$**
    
3. `UserInput` == '안다' AND `TimeTaken` $>=$ `N_Seconds` (기준 시간 초과) $\rightarrow$ **$YET$**
    
4. `UserInput` == '안다' AND `TimeTaken` $<$ `N_Seconds` (기준 시간 내) $\rightarrow$ **$OK$**
    

---

### 4. 핵심 워크플로우 (1 Iteration)

1. **항목 추출 (Engine):**
    
    - `QuizEngine`은 `main_queue`에서 `certainty_score`가 가장 낮은 항목(루트)을 `pop`하여 `current_item`으로 설정하고 사용자에게 제시함.
        
    - `main_queue`가 비어있다면 `deferred_queue`에서 가장 오래된 항목을 가져옴.
        
2. **입력 대기 (Handler):**
    
    - `InputHandler`가 타이머($N$초)를 시작하고 사용자 입력을 대기함.
        
3. **상태 판정 (Manager):**
    
    - 사용자 입력(또는 타임아웃) 발생 시, `InputHandler`는 결과를 `ScoreManager`에 전달함.
        
    - `ScoreManager`는 '3. 상태 판정 로직'에 따라 `CognitiveState`($OK$, $YET$, $NOPE$)를 판정하여 `QuizEngine`에 반환함.
        
4. **항목 처리 (Engine):**
    
    - `QuizEngine`은 `CognitiveState`에 따라 `current_item`을 처리함.
        
    - **CASE 1: $OK$**
        
        - `current_item`의 `certainty_score`를 증가시킴 (예: $+2$).
            
        - `current_item`의 `deferral_count`를 0으로 설정함.
            
        - `current_item`을 `main_queue`에 다시 `push`함. (점수가 높아져 우선순위가 낮아짐)
            
    - **CASE 2: $YET$ 또는 $NOPE$**
        
        - `current_item`의 `last_state`를 $YET$ 또는 $NOPE$로 기록함.
            
        - `current_item`의 `deferral_count`를 `k_value` (예: 5)로 설정함.
            
        - `current_item`을 `deferred_queue`에 삽입함.
            
        - **중요:** 이 시점에서는 `certainty_score`를 변경하지 않음.
            
5. **유예 항목 관리 (Engine):**
    
    - **매 반복(Iteration)마다** `QuizEngine`은 `deferred_queue`에 있는 모든 항목의 `deferral_count`를 1씩 감소시킴.
        
    - `deferral_count`가 0이 된 항목이 발생하면, 해당 항목을 `deferred_queue`에서 제거함.
        
    - 제거된 항목의 `last_state`를 확인하여 `certainty_score`를 **이때 반영함.**
        
        - $last\_state$가 $YET$ $\rightarrow$ `certainty_score`를 소폭 증가 (예: $+1$)
            
        - $last\_state$가 $NOPE$ $\rightarrow$ `certainty_score`를 크게 감소 또는 리셋 (예: 0으로 설정)
            
    - 새로운 `certainty_score`가 반영된 항목을 `main_queue`에 `push`함. (망각 곡선에 따라 적절히 유예된 후, 가장 높은 우선순위로 다시 정렬됨)
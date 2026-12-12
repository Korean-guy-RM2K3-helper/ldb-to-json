# ldb2json

**RPG Maker 2003** 데이터베이스(`RPG_RT.ldb`)를 JSON 파일(`rpg2003_data.json`)로 추출하는 Python 유틸리티입니다.  
EasyRPG의 `lcf2xml.exe`(`--encoding 949`)를 경유하여 XML(`.edb`)로 변환한 뒤, **RPG Maker 2003 + 매니악스 패치 + EasyRPG Commands** 기반 에디터·스크립트 환경에서 활용하기 좋은 구조로 파싱합니다.

---

## 주요 기능

- **XML 경유 변환 및 자동 정리**
  - `lcf2xml.exe`를 호출해 임시 XML(`RPG_RT.edb`)을 생성하고, 파싱이 완료되면 임시 파일을 자동으로 삭제합니다.
- **7개 핵심 DB 카테고리 전수 추출**
  - `classes`: 클래스 ID, 이름, 경험치 곡선(`exp_base`, `exp_inflation`, `exp_correction`)
  - `items`: 아이템 ID, 이름, 분류, 가격, 사용 횟수, 설명, 능력치 보정, 회복량, 대상 설정, 스위치 ID, 착용 가능 클래스(`class_set`), 상태 이상(`state_set`)
  - `skills`: 스킬 ID, 이름, 설명, 유형, MP 소모, 위력, 범위, 속성/상태이상 효과
  - `switches`: 스위치 ID 및 이름 매핑
  - `enemies`: 적 캐릭터 ID, 이름, 능력치, 보상(경험치/골드/드롭 아이템), 상태·속성 유효도
  - `troops`: 적 그룹 ID, 이름, 배치 멤버 좌표(`enemy_id`, `x`, `y`)
  - `elements`: 속성 ID, 이름, 속성 유형, 데미지 배율
- **방어적 데이터 파싱**
  - 공백 또는 콤마(`,`)로 구분된 배열(`T F T F ...`)을 리스트 형태로 안전하게 분할합니다.
  - 빈 값이나 비숫자 문자열이 들어와도 기본값으로 처리하여 변환 중 예외 발생을 방지합니다.
  - PyInstaller 실행 파일(`.exe`) 환경과 일반 `.py` 스크립트 실행 환경 모두에서 실행 파일 기준 경로(`BASE_DIR`)를 자동으로 인식합니다.

---

## 폴더 구조

실행 파일(`ldb2json.exe` 또는 `ldb2json.py`)이 위치한 폴더에 `lcf2xml.exe`와 `RPG_RT.ldb`가 함께 있어야 합니다.

```text
BASE_DIR/
├── ldb2json.py          # (또는 빌드된 ldb2json.exe)
├── lcf2xml.exe          # EasyRPG XML 변환기 (필수)
├── RPG_RT.ldb           # 변환 대상 RPG Maker 2003 DB 파일 (필수)
└── data/
    └── json/
        └── rpg2003_data.json   # 실행 완료 시 자동 생성되는 결과물
```

---

## 사용법

### 1. Python 환경에서 직접 실행
Python 3 표준 라이브러리(`subprocess`, `xml.etree.ElementTree`, `json`, `os`, `sys`)만 사용하므로 별도 패키지 설치가 필요 없습니다.

```bash
python ldb2json.py
```

### 2. 실행 파일(`.exe`)로 빌드 후 사용
PyInstaller 등으로 단일 실행 파일로 패키징한 경우, `lcf2xml.exe` 및 `RPG_RT.ldb`와 같은 폴더에 두고 실행합니다.

```bash
pyinstaller --onefile ldb2json.py
```

### 3. 외부 에디터/툴 연동 시 주의사항
- `ldb2json`은 별도의 CLI 인자나 드래그 앤 드롭 경로를 받지 않고 **항상 자기 자신이 위치한 폴더(`BASE_DIR`)의 `RPG_RT.ldb`**를 읽습니다.
- 외부 프로그램에서 `subprocess` 등으로 호출할 때는 `ldb2json.exe`가 게임 폴더 내부에 위치하도록 구성하거나 작업 경로를 맞춰야 정상적으로 최신화됩니다.

---

## 출력 JSON 구조 예시

생성 위치: `data/json/rpg2003_data.json` (UTF-8 인코딩)

```json
{
    "classes": {
        "0001": {
            "name": "평민(남)",
            "exp_base": 30,
            "exp_inflation": 30,
            "exp_correction": 0
        }
    },
    "items": {
        "0001": {
            "name": "회복약",
            "type": 6,
            "price": 50,
            "uses": 1,
            "description": "HP를 50 회복한다.",
            "atk": 0,
            "def": 0,
            "spi": 0,
            "agi": 0,
            "entire_party": "F",
            "ko_only": "F",
            "recover_hp_rate": 0,
            "recover_hp": 50,
            "recover_sp_rate": 0,
            "recover_sp": 0,
            "switch_id": 0,
            "class_set": ["T", "T", "F"],
            "state_set": []
        }
    },
    "skills": {},
    "switches": {
        "0001": "초기화 스위치"
    },
    "enemies": {},
    "troops": {},
    "elements": {}
}
```

---

## 참고 사항

- **플래그 문자열 (`T` / `F`):** `entire_party`, `ko_only`, `class_set`, `state_set` 필드는 XML 원본 표기 그대로 문자열(`"T"`, `"F"`)로 저장됩니다. 불리언 연산이 필요한 경우 데이터를 불러오는 쪽에서 변환하여 사용하세요.
- **빈 항목 제외:** 데이터베이스에서 이름이 비어 있는(`""`) 더미 항목은 자동으로 건너뜁니다.
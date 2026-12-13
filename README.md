# ldb2json

[한국어](#한국어) | [English](#english) | [日本語](#日本語)

---

<a name="한국어"></a>
## 🇰🇷 한국어

**RPG Maker 2003** 데이터베이스(`RPG_RT.ldb`)를 JSON 파일(`rpg2003_data.json`)로 추출하는 유틸리티입니다.  
EasyRPG의 `lcf2xml.exe`(`--encoding 949`)를 경유하여 XML(`.edb`)로 변환한 뒤, **RPG Maker 2003 + 매니악스 패치 + EasyRPG Commands** 기반 에디터·스크립트 환경에서 활용하기 좋은 구조로 파싱합니다.

### 필수 프로그램
- **`lcf2xml.exe`** (릴리즈에 동봉되어 있습니다. `ldb2json.exe`와 반드시 같은 폴더에 있어야 합니다.)

### 주요 기능
- **XML 경유 변환 및 자동 정리:** `lcf2xml.exe`를 호출해 임시 XML(`RPG_RT.edb`)을 생성하고, 파싱 완료 후 임시 파일을 자동으로 삭제합니다.
- **7개 핵심 DB 카테고리 전수 추출:**
  - `classes`: 클래스 ID, 이름, 경험치 곡선(`exp_base`, `exp_inflation`, `exp_correction`)
  - `items`: 아이템 ID, 이름, 분류, 가격, 사용 횟수, 설명, 능력치 보정, 회복량, 대상 설정, 스위치 ID, 착용 가능 클래스(`class_set`), 상태 이상(`state_set`)
  - `skills`: 스킬 ID, 이름, 설명, 유형, MP 소모, 위력, 범위, 속성/상태이상 효과
  - `switches`: 스위치 ID 및 이름 매핑
  - `enemies`: 적 캐릭터 ID, 이름, 능력치, 보상(경험치/골드/드롭 아이템), 상태·속성 유효도
  - `troops`: 적 그룹 ID, 이름, 배치 멤버 좌표(`enemy_id`, `x`, `y`)
  - `elements`: 속성 ID, 이름, 속성 유형, 데미지 배율
- **방어적 데이터 파싱:** 공백/콤마 구분 배열(`T F T F ...`) 리스트 변환 및 빈 값·비숫자 예외 방지 처리.

### 폴더 구조 및 사용법
릴리즈에서 다운로드한 `ldb2json.exe`와 `lcf2xml.exe`를 변환할 게임의 `RPG_RT.ldb`가 있는 폴더에 넣고 `ldb2json.exe`를 실행합니다.

```text
GAME_FOLDER/
├── ldb2json.exe         # 실행 파일
├── lcf2xml.exe          # 필수 프로그램 (릴리즈 동봉)
├── RPG_RT.ldb           # 변환 대상 RPG Maker 2003 DB 파일
└── data/
    └── json/
        └── rpg2003_data.json   # 실행 완료 시 자동 생성되는 결과물
```

### 참고 사항
- **실행 기준 경로:** `ldb2json.exe`는 별도의 CLI 인자나 드래그 앤 드롭을 받지 않고 **항상 자기 자신이 위치한 폴더의 `RPG_RT.ldb`**를 읽습니다.
- **플래그 문자열 (`T` / `F`):** `entire_party`, `ko_only`, `class_set`, `state_set` 필드는 XML 원본 표기 그대로 문자열(`"T"`, `"F"`)로 저장됩니다.
- **빈 항목 제외:** 데이터베이스에서 이름이 비어 있는(`""`) 더미 항목은 자동으로 건너뜁니다.

---

<a name="english"></a>
## 🇺🇸 English

A utility that extracts **RPG Maker 2003** database (`RPG_RT.ldb`) into a structured JSON file (`rpg2003_data.json`).  
It converts `RPG_RT.ldb` to XML (`.edb`) via EasyRPG's `lcf2xml.exe` (`--encoding 949`) and parses the data for tools and scripts built around **RPG Maker 2003 + Maniacs Patch + EasyRPG Commands**.

### Required Program
- **`lcf2xml.exe`** (Included in the release. Must be placed in the same directory as `ldb2json.exe`.)

### Key Features
- **XML Conversion & Auto-Cleanup:** Invokes `lcf2xml.exe` to generate a temporary `RPG_RT.edb` file and automatically deletes it once parsing is complete.
- **Extracts 7 Core DB Categories:**
  - `classes`: Class ID, name, experience curve (`exp_base`, `exp_inflation`, `exp_correction`)
  - `items`: Item ID, name, type, price, uses, description, stat modifiers, recovery values, target scope, switch ID, equippable classes (`class_set`), states (`state_set`)
  - `skills`: Skill ID, name, description, type, MP cost, power, scope, attribute/state effects
  - `switches`: Switch ID and name mapping
  - `enemies`: Enemy ID, name, stats, rewards (EXP/gold/drop item), state & attribute ranks
  - `troops`: Troop ID, name, member coordinates (`enemy_id`, `x`, `y`)
  - `elements`: Attribute ID, name, attribute type, damage multiplier
- **Safe Data Parsing:** Splits space/comma-separated arrays (`T F T F ...`) into lists and safely handles empty or non-numeric values.

### Folder Structure & Usage
Place `ldb2json.exe` and `lcf2xml.exe` (from the release) into the same folder as your game's `RPG_RT.ldb`, then run `ldb2json.exe`.

```text
GAME_FOLDER/
├── ldb2json.exe         # Executable
├── lcf2xml.exe          # Required program (Included in release)
├── RPG_RT.ldb           # Target RPG Maker 2003 DB file
└── data/
    └── json/
        └── rpg2003_data.json   # Generated output file
```

### Notes
- **Working Directory:** `ldb2json.exe` does not accept CLI arguments or drag-and-drop paths; it always reads `RPG_RT.ldb` located in **its own directory**.
- **Boolean Flag Strings (`T` / `F`):** Fields such as `entire_party`, `ko_only`, `class_set`, and `state_set` are preserved as raw strings (`"T"`, `"F"`) from the XML.
- **Empty Entries Excluded:** Dummy entries with empty names (`""`) are automatically skipped.

---

<a name="日本語"></a>
## 🇯🇵 日本語

**RPGツクール2003** のデータベース（`RPG_RT.ldb`）を JSON ファイル（`rpg2003_data.json`）として抽出するユーティリティです。  
EasyRPG の `lcf2xml.exe`（`--encoding 949`）を経由して XML（`.edb`）に変換した後、**RPGツクール2003 + Maniacs Patch + EasyRPG Commands** 環境のエディタやスクリプトで扱いやすい形式にパースします。

### 必須プログラム
- **`lcf2xml.exe`**（リリースに同梱されています。必ず `ldb2json.exe` と同じフォルダに配置してください。）

### 主な機能
- **XML経由の変換と自動削除:** `lcf2xml.exe` を呼び出して一時ファイル（`RPG_RT.edb`）を生成し、JSON 出力後に自動で削除します。
- **7つの主要DBカテゴリを一括抽出:**
  - `classes`: 職業ID、名前、経験値曲線（`exp_base`, `exp_inflation`, `exp_correction`）
  - `items`: アイテムID、名前、種別、価格、使用回数、説明、能力値補正、回復量、対象設定、スイッチID、装備可能職業（`class_set`）、ステート（`state_set`）
  - `skills`: スキルID、名前、説明、種別、消費MP、威力、範囲、属性・ステート効果
  - `switches`: スイッチIDと名前のマッピング
  - `enemies`: 敵キャラID、名前、能力値、報酬（経験値・お金・ドロップアイテム）、ステート・属性有効度
  - `troops`: 敵グループID、名前、配置メンバー座標（`enemy_id`, `x`, `y`）
  - `elements`: 属性ID、名前、属性タイプ、ダメージ倍率
- **安全なデータパース:** 空白・カンマ区切りの配列（`T F T F ...`）をリスト化し、空欄や非数値データによるエラーを防止します。

### フォルダ構成と使い方
リリースに同梱されている `ldb2json.exe` と `lcf2xml.exe` を、対象ゲームの `RPG_RT.ldb` があるフォルダに配置して `ldb2json.exe` を実行してください。

```text
GAME_FOLDER/
├── ldb2json.exe         # 実行ファイル
├── lcf2xml.exe          # 必須プログラム（リリース同梱）
├── RPG_RT.ldb           # 変換対象のRPGツクール2003 DBファイル
└── data/
    └── json/
        └── rpg2003_data.json   # 実行後に自動生成される出力ファイル
```

### 注意事項
- **実行基準パス:** `ldb2json.exe` はコマンドライン引数やドラッグ＆ドロップには対応しておらず、**常に自身が配置されているフォルダ内の `RPG_RT.ldb`** を読み込みます。
- **フラグ文字列（`T` / `F`）:** `entire_party`、`ko_only`、`class_set`、`state_set` などの項目は、XML 元の表記のまま文字列（`"T"` / `"F"`）として保存されます。
- **空項目の除外:** 名前が空欄（`""`）のダミーデータは自動的にスキップされます。

---

## 출력 JSON 구조 예시 / Output JSON Example / 出力JSON構造例

`data/json/rpg2003_data.json` (UTF-8)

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
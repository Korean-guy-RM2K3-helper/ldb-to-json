import subprocess
import xml.etree.ElementTree as ET
import json
import os
import sys

# PyInstaller 실행파일 환경과 일반 .py 환경 모두에서 실제 작업 폴더(경로)를 올바르게 잡도록 설정
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LCF2XML_PATH = os.path.join(BASE_DIR, "lcf2xml.exe")
LDB_PATH = os.path.join(BASE_DIR, "RPG_RT.ldb")
EDB_PATH = os.path.join(BASE_DIR, "RPG_RT.edb")

# 파일 출력 경로를 하위폴더 /data/json 으로 변경
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "json")
OUTPUT_JSON = os.path.join(OUTPUT_DIR, "rpg2003_data.json")

def convert_ldb_to_xml():
    if not os.path.exists(LDB_PATH) or not os.path.exists(LCF2XML_PATH):
        print("[오류] lcf2xml.exe 또는 RPG_RT.ldb 파일이 누락되었습니다.")
        return False
        
    print("1단계: lcf2xml 실행 및 파일 변환 중...")
    if os.path.exists(EDB_PATH):
        os.remove(EDB_PATH)

    cmd = [LCF2XML_PATH, "--encoding", "949", LDB_PATH]
    subprocess.run(cmd, shell=False)
    
    if os.path.exists(EDB_PATH):
        print("[성공] 변환 완료 (.edb 파일 확인 완료)")
        return True
    else:
        print("[실패] 변환 실패: .edb 파일이 존재하지 않습니다.")
        return False

def extract_rich_data():
    print("2단계: 클래스, 아이템, 스킬, 스위치, 적, 적 그룹, 속성 데이터 전수 스캔 중...")
    
    try:
        with open(EDB_PATH, "r", encoding="utf-8", errors="ignore") as f:
            xml_content = f.read()
        root = ET.fromstring(xml_content)
    except Exception as e:
        print(f"[오류] XML 로드 에러: {e}")
        return
    
    result_data = {
        "classes": {},
        "items": {},
        "skills": {},
        "switches": {},
        "enemies": {},
        "troops": {},
        "elements": {}
    }

    # 숫자가 아닌 문자열이 들어와도 에러 없이 기본 정수로 바꾸는 안전 변환기
    def safe_int(val_str, default=0):
        if val_str is None or val_str == "":
            return default
        try:
            return int(val_str)
        except ValueError:
            return default

    # 내부 노드 안전 추출 로컬 함수 (소문자/대문자 노드명 모두 완전 검색)
    def get_node_val(parent_node, t_name, default=""):
        node = parent_node.find(t_name)
        if node is None:
            node = parent_node.find(t_name.capitalize())
        if node is None:
            node = parent_node.find(t_name.upper())
        return node.text if node is not None and node.text is not None else default

    # 리스트 형태의 공백/콤마 분할 데이터 파싱 함수 (T F T F 대응)
    def get_node_list(parent_node, t_name):
        node = parent_node.find(t_name)
        if node is None:
            node = parent_node.find(t_name.capitalize())
        if node is None:
            node = parent_node.find(t_name.upper())
        if node is not None and node.text:
            text = node.text.replace(',', ' ')
            return [val.strip() for val in text.split() if val.strip()]
        return []

    # 0. 클래스(Classes) 상세조사
    for tag_name in ["Class", "class"]:
        for cls in root.iter(tag_name):
            cls_id = cls.get("id")
            
            name_tag = cls.find("name")
            if name_tag is None:
                name_tag = cls.find("Name")
            cls_name = name_tag.text if name_tag is not None else ""
            
            if cls_id and cls_name and cls_name.strip():
                if cls_id in result_data["classes"]:
                    continue

                class_info = {
                    "name": cls_name.strip(),
                    "exp_base": safe_int(get_node_val(cls, "exp_base")),
                    "exp_inflation": safe_int(get_node_val(cls, "exp_inflation")),
                    "exp_correction": safe_int(get_node_val(cls, "exp_correction"))
                }
                result_data["classes"][cls_id] = class_info

    # 1. 아이템 상세조사
    for tag_name in ["Item", "item", "Weapon", "weapon", "Armor", "armor"]:
        for item in root.iter(tag_name):
            item_id = item.get("id")
            
            name_tag = item.find("name")
            if name_tag is None:
                name_tag = item.find("Name")
            item_name = name_tag.text if name_tag is not None else ""
            
            if item_id and item_name and item_name.strip():
                if item_id in result_data["items"]:
                    continue

                item_info = {
                    "name": item_name.strip(),
                    "type": safe_int(get_node_val(item, "type")),
                    "price": safe_int(get_node_val(item, "price")),
                    "uses": safe_int(get_node_val(item, "uses")),
                    "description": get_node_val(item, "description"),
                    "atk": safe_int(get_node_val(item, "atk_points1")),
                    "def": safe_int(get_node_val(item, "def_points1")),
                    "spi": safe_int(get_node_val(item, "spi_points1")),
                    "agi": safe_int(get_node_val(item, "agi_points1")),
                    "entire_party": get_node_val(item, "entire_party"),
                    "ko_only": get_node_val(item, "ko_only"),
                    "recover_hp_rate": safe_int(get_node_val(item, "recover_hp_rate")),
                    "recover_hp": safe_int(get_node_val(item, "recover_hp")),
                    "recover_sp_rate": safe_int(get_node_val(item, "recover_sp_rate")),
                    "recover_sp": safe_int(get_node_val(item, "recover_sp")),
                    "switch_id": safe_int(get_node_val(item, "switch_id")),
                    "class_set": get_node_list(item, "class_set"),
                    "state_set": get_node_list(item, "state_set")
                }
                result_data["items"][item_id] = item_info

    # 2. 스킬 상세조사
    for tag_name in ["Skill", "skill"]:
        for skill in root.iter(tag_name):
            skill_id = skill.get("id")
            
            name_tag = skill.find("name")
            if name_tag is None:
                name_tag = skill.find("Name")
            skill_name = name_tag.text if name_tag is not None else ""
            
            if skill_id and skill_name and skill_name.strip():
                raw_eff_type = get_node_val(skill, "state_eff_type")
                if not raw_eff_type:
                    raw_eff_type = get_node_val(skill, "state_effects", "0")

                skill_info = {
                    "name": skill_name.strip(),
                    "description": get_node_val(skill, "description"),
                    "type": safe_int(get_node_val(skill, "type")),                     
                    "mp_consumption_type": safe_int(get_node_val(skill, "mp_consumption_type")), 
                    "mp_consumption": safe_int(get_node_val(skill, "mp_consumption")), 
                    "atk": safe_int(get_node_val(skill, "atk")),                       
                    "stat_decrease": safe_int(get_node_val(skill, "stat_decrease")), 
                    "scope": safe_int(get_node_val(skill, "scope")), 
                    "state_eff_type": safe_int(raw_eff_type), 
                    "affect_attr": get_node_list(skill, "affect_attr"),              
                    "affect_state": get_node_list(skill, "affect_state")             
                }
                result_data["skills"][skill_id] = skill_info

    # 3. 스위치 기본조사
    for tag_name in ["Switch", "switch"]:
        for sw in root.iter(tag_name):
            sw_id = sw.get("id")
            
            name_tag = sw.find("name")
            if name_tag is None:
                name_tag = sw.find("Name")
            sw_name = name_tag.text if name_tag is not None else ""
            
            if sw_id and sw_name and sw_name.strip():
                result_data["switches"][sw_id] = sw_name.strip()

    # 4. 적 캐릭터(Enemies) 전수 조사
    for tag_name in ["Enemy", "enemy"]:
        for en in root.iter(tag_name):
            en_id = en.get("id")
            
            name_tag = en.find("name")
            if name_tag is None:
                name_tag = en.find("Name")
            en_name = name_tag.text if name_tag is not None else ""
            
            if en_id and en_name and en_name.strip():
                enemy_info = {
                    "name": en_name.strip(),
                    "hp": safe_int(get_node_val(en, "max_hp")),
                    "mp": safe_int(get_node_val(en, "max_sp")) or safe_int(get_node_val(en, "max_mp")),
                    "attack": safe_int(get_node_val(en, "atk")) or safe_int(get_node_val(en, "attack")),
                    "defense": safe_int(get_node_val(en, "def")) or safe_int(get_node_val(en, "defense")),
                    "mind": safe_int(get_node_val(en, "spi")) or safe_int(get_node_val(en, "mind")),
                    "agility": safe_int(get_node_val(en, "agi")) or safe_int(get_node_val(en, "agility")),
                    "exp": safe_int(get_node_val(en, "exp")),
                    "item_id": safe_int(get_node_val(en, "item_id")) or safe_int(get_node_val(en, "drop_item_id")),
                    "gold": safe_int(get_node_val(en, "gold")) or safe_int(get_node_val(en, "money")),
                    "state_rate": get_node_list(en, "state_ranks") or get_node_list(en, "state_rate"),
                    "element_rate": get_node_list(en, "attribute_ranks") or get_node_list(en, "element_rate")
                }
                result_data["enemies"][en_id] = enemy_info

    # 5. 적 그룹(Troops) 전수 조사
    for tag_name in ["Troop", "troop"]:
        for tr in root.iter(tag_name):
            tr_id = tr.get("id")
            
            name_tag = tr.find("name")
            if name_tag is None:
                name_tag = tr.find("Name")
            tr_name = name_tag.text if name_tag is not None else ""
            
            if tr_id and tr_name and tr_name.strip():
                members_list = []
                for member_tag in ["Member", "member", "TroopMember", "troop_member"]:
                    for mem in tr.iter(member_tag):
                        mem_id = mem.get("id")
                        if mem_id:
                            members_list.append({
                                "member_id": mem_id,
                                "enemy_id": safe_int(get_node_val(mem, "enemy_id")),
                                "x": safe_int(get_node_val(mem, "x")),
                                "y": safe_int(get_node_val(mem, "y"))
                            })
                
                result_data["troops"][tr_id] = {
                    "name": tr_name.strip(),
                    "members": members_list
                }

    # 6. 속성(Elements/Attributes) 전수 조사
    for tag_name in ["Attribute", "attribute", "Element", "element"]:
        for el in root.iter(tag_name):
            el_id = el.get("id")
            
            name_tag = el.find("name")
            if name_tag is None:
                name_tag = el.find("Name")
            el_name = name_tag.text if name_tag is not None else ""
            
            if el_id and el_name and el_name.strip():
                if el_id in result_data["elements"]:
                    continue
                    
                result_data["elements"][el_id] = {
                    "name": el_name.strip(),
                    "attribute_type": safe_int(get_node_val(el, "type")) or safe_int(get_node_val(el, "attribute_type")),
                    "damage_multiplier": safe_int(get_node_val(el, "damage_multiplier")) or safe_int(get_node_val(el, "a_rate", "100"))
                }

    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    # JSON 파일 저장
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=4)
        
    print(f"[완료] 스캔 완료! [클래스: {len(result_data['classes'])}개] [아이템: {len(result_data['items'])}개] [스킬: {len(result_data['skills'])}개]")
    print(f"       [스위치: {len(result_data['switches'])}개] [적몬스터: {len(result_data['enemies'])}개] [적그룹: {len(result_data['troops'])}개] [속성: {len(result_data['elements'])}개]")
    print(f"[완료] 결과 저장이 완료되었습니다 -> {OUTPUT_JSON}")

    if os.path.exists(EDB_PATH):
        os.remove(EDB_PATH)
        print("[정리] 임시 변환 파일(RPG_RT.edb)을 성공적으로 정리했습니다.")

if __name__ == "__main__":
    if convert_ldb_to_xml():
        extract_rich_data()

# 身份证验证工具模块
import re
from datetime import datetime


def validate_id_card(id_card):
    """
    验证身份证号码格式是否正确
    支持15位和18位身份证号码
    """
    # 18位身份证正则表达式
    id_card_pattern = r'^(\d{17})([0-9]|X|x)$'
    # 15位身份证正则表达式
    id_card_pattern_15 = r'^\d{15}$'
    
    if len(id_card) == 18:
        if not re.match(id_card_pattern, id_card):
            return False
        
        # 验证校验码
        return validate_check_digit(id_card)
    elif len(id_card) == 15:
        return bool(re.match(id_card_pattern_15, id_card))
    else:
        return False


def validate_check_digit(id_card):
    """
    验证18位身份证号码的校验码
    """
    if len(id_card) != 18:
        return False
    
    # 权重系数
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    # 校验码对应表
    check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    
    # 前17位数字
    id_card_base = id_card[:17]
    
    try:
        # 计算校验和
        total = sum(int(id_card_base[i]) * weights[i] for i in range(17))
        # 获取校验码位置
        check_code_index = total % 11
        # 获取正确的校验码
        correct_check_code = check_codes[check_code_index]
        
        # 比较最后一位与正确校验码
        return id_card[-1].upper() == correct_check_code.upper()
    except ValueError:
        # 如果身份证中有非数字字符（除了最后一位X），则验证失败
        return False


def get_birth_date_from_id_card(id_card):
    """
    从身份证号码中提取出生日期
    """
    if len(id_card) == 18:
        # 18位身份证：第7-14位为出生日期（YYYYMMDD）
        birth_date_str = id_card[6:14]
        try:
            birth_date = datetime.strptime(birth_date_str, '%Y%m%d')
            return birth_date.strftime('%Y-%m-%d')
        except ValueError:
            return None
    elif len(id_card) == 15:
        # 15位身份证：第7-12位为出生日期（YYMMDD）
        birth_year = id_card[6:8]
        birth_month = id_card[8:10]
        birth_day = id_card[10:12]
        
        # 由于15位身份证只有2位年份，需要推算完整年份
        # 假设在1900-1999年间出生
        full_year = '19' + birth_year
        birth_date_str = full_year + birth_month + birth_day
        try:
            birth_date = datetime.strptime(birth_date_str, '%Y%m%d')
            return birth_date.strftime('%Y-%m-%d')
        except ValueError:
            return None
    else:
        return None


def get_gender_from_id_card(id_card):
    """
    从身份证号码中提取性别
    """
    if len(id_card) == 18:
        # 18位身份证：第17位为顺序码，奇数为男性，偶数为女性
        gender_digit = int(id_card[16])
    elif len(id_card) == 15:
        # 15位身份证：第15位为顺序码，奇数为男性，偶数为女性
        gender_digit = int(id_card[14])
    else:
        return None
    
    return '男' if gender_digit % 2 == 1 else '女'


def verify_chinese_name(name):
    """
    验证姓名是否为中文，支持少数民族姓名中的点号
    """
    if not name or len(name) < 2 or len(name) > 30:
        return False
    
    # 支持中文字符和常见的少数民族姓名分隔符（如·）
    chinese_pattern = r'^[\u4e00-\u9fa5·.•]{2,30}$'
    return bool(re.match(chinese_pattern, name))


def extract_id_card_info(id_card):
    """
    提取身份证中的详细信息
    """
    if not validate_id_card(id_card):
        return None
    
    info = {
        'valid': True,
        'birth_date': get_birth_date_from_id_card(id_card),
        'gender': get_gender_from_id_card(id_card),
        'length': len(id_card)
    }
    
    return info
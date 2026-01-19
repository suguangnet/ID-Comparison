#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
身份证号码比对Web应用
使用Flask框架和阿里云市场实名认证API进行身份证信息验证
"""

from flask import Flask, render_template, request, jsonify
import re
import json
import requests
from config import Config
from utils.id_validator import validate_id_card, verify_chinese_name, extract_id_card_info

app = Flask(__name__)
app.config.from_object(Config)

# API配置信息
API_CONFIG = {
    'app_code': Config.APP_CODE
}

# API接口地址
API_URL = f'{Config.API_BASE_URL}/idenAuthentication'  # 阿里云市场API端点


def call_id_verification_api(id_card, name):
    """
    调用阿里云市场实名认证API验证身份证和姓名
    """
    try:
        # 构建请求体数据，使用阿里云市场API要求的参数格式
        data = {
            'idNo': id_card,  # 身份证号码
            'name': name      # 姓名
        }
        
        # 设置请求头，使用AppCode进行认证，按照阿里云API示例设置Content-Type
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Authorization': f'APPCODE {API_CONFIG['app_code']}'
        }
        
        # 发送POST请求到API
        response = requests.post(API_URL, data=data, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            # 检查API返回的业务状态
            # 如果API返回了错误信息，仍然返回给前端，但标记为失败
            if isinstance(result, dict) and ('respCode' in result and result['respCode'] != '0000'):
                # API返回了业务错误，例如身份证格式错误或不匹配
                return {
                    'success': False,
                    'message': result.get('respMessage', 'API返回业务错误'),
                    'api_response': result
                }
            else:
                # API调用成功，添加身份证详细信息
                id_info = extract_id_card_info(id_card)
                if id_info:
                    if 'id_card_info' not in result:
                        result['id_card_info'] = id_info
                    result['success'] = True
                return result
        elif response.status_code == 401:
            return {'success': False, 'message': 'API授权失败，请检查AppCode是否正确'}
        elif response.status_code == 403:
            # 根据阿里云文档，403状态码可能表示配额耗尽
            return {'success': False, 'message': 'API访问被拒绝，可能是因为用量超限或配额用完'}
        elif response.status_code == 429:
            return {'success': False, 'message': '请求过于频繁，请稍后再试'}
        else:
            return {'success': False, 'message': f'API请求失败，状态码: {response.status_code}'}
            
    except requests.exceptions.Timeout:
        return {'success': False, 'message': 'API请求超时，请稍后重试'}
    except requests.exceptions.ConnectionError:
        return {'success': False, 'message': '无法连接到验证服务，请检查网络连接'}
    except requests.exceptions.RequestException as e:
        return {'success': False, 'message': f'请求异常: {str(e)}'}
    except ValueError:  # JSON解析错误
        # API可能返回非JSON格式的错误信息
        return {'success': False, 'message': f'API返回格式错误: {response.text}'}
    except Exception as e:
        return {'success': False, 'message': f'未知错误: {str(e)}'}


def get_region_info(code_prefix):
    """
    根据身份证号前6位获取地区信息
    这是一个简化的地区映射，实际应用中可以连接更完整的地区数据库
    """
    # 简化的地区代码映射
    region_map = {
        '110000': '北京市',
        '120000': '天津市',
        '130000': '河北省',
        '140000': '山西省',
        '150000': '内蒙古自治区',
        '210000': '辽宁省',
        '220000': '吉林省',
        '230000': '黑龙江省',
        '310000': '上海市',
        '320000': '江苏省',
        '330000': '浙江省',
        '340000': '安徽省',
        '350000': '福建省',
        '360000': '江西省',
        '370000': '山东省',
        '410000': '河南省',
        '420000': '湖北省',
        '430000': '湖南省',
        '440000': '广东省',
        '450000': '广西壮族自治区',
        '460000': '海南省',
        '500000': '重庆市',
        '510000': '四川省',
        '520000': '贵州省',
        '530000': '云南省',
        '540000': '西藏自治区',
        '610000': '陕西省',
        '620000': '甘肃省',
        '630000': '青海省',
        '640000': '宁夏回族自治区',
        '650000': '新疆维吾尔自治区',
        # 以下是一些更具体的地区代码
        '652300': '新疆维吾尔自治区昌吉回族自治州',
        '652302': '新疆维吾尔自治区昌吉回族自治州阜康市',
        '220100': '吉林省长春市',
        '220122': '吉林省长春市农安县',
    }
    
    # 尝试匹配具体地区（6位）
    if code_prefix in region_map:
        return region_map[code_prefix]

    # 尝试匹配省级（前2位） 
    province_code = code_prefix[:2] + '0000'
    if province_code in region_map:
        return region_map[province_code]
    
    return None


@app.route('/')
def index():
    """
    主页路由
    """
    return render_template('index.html')


@app.route('/verify', methods=['POST'])
def verify_id():
    """
    身份证验证路由
    支持两种模式：
    1. 姓名+身份证号比对验证
    2. 仅身份证号结构信息解析（姓名字段为*）
    """
    try:
        data = request.get_json()
        
        id_card = data.get('id_card', '').strip()
        name = data.get('name', '').strip()
        
        # 验证身份证格式
        if not validate_id_card(id_card):
            return jsonify({
                'success': False,
                'message': '身份证号码格式不正确'
            })
        
        # 如果姓名为空或为*，则只显示身份证结构信息
        if not name or name.strip() == '*':
            # 仅提取身份证中的结构信息（非权威验证信息）
            id_info = extract_id_card_info(id_card)
            if id_info:
                result = {
                    'success': True,
                    'message': '身份证结构信息解析成功（请注意：这只是从身份证号中解析的信息，非权威验证结果）',
                    'id_card_info': id_info
                }
                
                # 从身份证号推断地区信息（非权威信息）
                region_info = get_region_info(id_card[:6])
                if region_info:
                    result['region_info'] = region_info
                
                return jsonify(result)
            else:
                return jsonify({
                    'success': False,
                    'message': '身份证号码格式不正确或无法解析信息'
                })
        else:
            # 验证姓名格式
            if not verify_chinese_name(name):
                return jsonify({
                    'success': False,
                    'message': '姓名格式不正确，请输入中文姓名'
                })
            
            # 调用实名认证API进行姓名和身份证比对
            api_result = call_id_verification_api(id_card, name)
            
            return jsonify(api_result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'服务器内部错误: {str(e)}'
        })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
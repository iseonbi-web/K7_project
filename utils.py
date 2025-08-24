#!/usr/bin/env python3
"""
유틸리티 함수들
"""

def format_currency(amount, decimal_places=1):
    """
    금액을 조원, 억원 단위로 포맷팅
    
    Args:
        amount (float): 원 단위 금액
        decimal_places (int): 소수점 자릿수
        
    Returns:
        str: 포맷팅된 금액 문자열
    """
    if amount == 0:
        return "0원"
    
    abs_amount = abs(amount)
    sign = "-" if amount < 0 else ""
    
    # 조원 단위 (1,000,000,000,000원 = 1조원)
    if abs_amount >= 1_000_000_000_000:
        value = abs_amount / 1_000_000_000_000
        if value >= 10:
            return f"{sign}{value:.{decimal_places}f}조원"
        else:
            return f"{sign}{value:.{decimal_places}f}조원"
    
    # 억원 단위 (100,000,000원 = 1억원)
    elif abs_amount >= 100_000_000:
        value = abs_amount / 100_000_000
        if value >= 10:
            return f"{sign}{value:.{decimal_places}f}억원"
        else:
            return f"{sign}{value:.{decimal_places}f}억원"
    
    # 만원 단위 (10,000원 = 1만원)
    elif abs_amount >= 10_000:
        value = abs_amount / 10_000
        if value >= 10:
            return f"{sign}{value:.{decimal_places}f}만원"
        else:
            return f"{sign}{value:.{decimal_places}f}만원"
    
    # 원 단위
    else:
        return f"{sign}{abs_amount:,.0f}원"

def format_percentage(value, decimal_places=1):
    """
    퍼센트 값 포맷팅
    
    Args:
        value (float): 퍼센트 값
        decimal_places (int): 소수점 자릿수
        
    Returns:
        str: 포맷팅된 퍼센트 문자열
    """
    return f"{value:.{decimal_places}f}%"

def format_ratio(value, decimal_places=1):
    """
    비율 값 포맷팅
    
    Args:
        value (float): 비율 값
        decimal_places (int): 소수점 자릿수
        
    Returns:
        str: 포맷팅된 비율 문자열
    """
    return f"{value:.{decimal_places}f}배"

def format_change_rate(current, previous, decimal_places=1):
    """
    증감률 계산 및 포맷팅
    
    Args:
        current (float): 당기 값
        previous (float): 전기 값
        decimal_places (int): 소수점 자릿수
        
    Returns:
        dict: 증감률 정보 (rate, formatted, class, icon)
    """
    if previous == 0:
        return {
            'rate': 0,
            'formatted': '-',
            'class': 'text-muted',
            'icon': ''
        }
    
    rate = ((current - previous) / previous) * 100
    
    return {
        'rate': rate,
        'formatted': f"{abs(rate):.{decimal_places}f}%",
        'class': 'text-success' if rate >= 0 else 'text-danger',
        'icon': '▲' if rate >= 0 else '▼'
    }


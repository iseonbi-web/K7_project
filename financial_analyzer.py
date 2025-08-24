#!/usr/bin/env python3
"""
재무제표 분석 및 시각화 도구
"""

import plotly.graph_objs as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
from utils import format_currency, format_percentage, format_ratio

class FinancialAnalyzer:
    """재무제표 분석 클래스"""
    
    # Vivid Blue 기반 색상 팔레트
    MODERN_COLORS = {
        'assets': {
            'main': '#0066FF',       # Vivid Blue (자산)
            'secondary': '#3385FF',  # 밝은 Vivid Blue
            'light': '#66A3FF',      # 라이트 Vivid Blue
            'gradient': ['#E6F2FF', '#CCE5FF', '#99CCFF', '#66A3FF', '#3385FF', '#0066FF']
        },
        'liabilities': {
            'main': '#FF6B35',       # 오렌지 (부채 - 경고색)
            'secondary': '#FF8C42',  # 밝은 오렌지
            'light': '#FFAD5E',      # 라이트 오렌지
            'gradient': ['#FFF4E6', '#FFE8CC', '#FFCC99', '#FFAD5E', '#FF8C42', '#FF6B35']
        },
        'equity': {
            'main': '#7B68EE',       # 미디엄 슬레이트 블루 (자본)
            'secondary': '#9370DB',  # 미디엄 퍼플
            'light': '#BA55D3',      # 미디엄 오키드
            'gradient': ['#F0EBFF', '#E0D4FF', '#D1C4E9', '#BA55D3', '#9370DB', '#7B68EE']
        },
        'income': {
            'main': '#0066FF',       # Vivid Blue (수익 - 메인 컬러와 동일)
            'secondary': '#1976D2',  # 딥 블루
            'light': '#42A5F5',      # 라이트 블루
            'gradient': ['#E3F2FD', '#BBDEFB', '#90CAF9', '#64B5F6', '#42A5F5', '#2196F3']
        },
        'accent': '#FF1744',         # 액센트 레드
        'neutral': '#37474F',        # 다크 그레이
        'background': '#F8FAFF'      # 매우 연한 블루 배경
    }
    
    def __init__(self):
        """분석기 초기화"""
        pass
    
    def create_treemap_balance_sheet(self, financial_data, year):
        """
        재무상태표 트리맵 생성 (좌측: 자산, 우측상단: 부채, 우측하단: 자본)
        부채와 자본을 비중에 맞게 사이즈 조정
        
        Args:
            financial_data (dict): 파싱된 재무제표 데이터
            year (str): 분석 연도
            
        Returns:
            dict: Plotly 차트 데이터
        """
        if not financial_data or not financial_data.get('financial_statements', {}).get('BS'):
            print("❌ 트리맵 생성 실패: 재무제표 데이터 없음")
            return None
        
        # 연결재무제표 우선, 없으면 개별재무제표
        bs_data = (financial_data['financial_statements']['BS'].get('CFS') or 
                  financial_data['financial_statements']['BS'].get('OFS'))
        
        if not bs_data:
            print("❌ 트리맵 생성 실패: BS 데이터 없음")
            print(f"BS 구조: {financial_data['financial_statements']['BS'].keys()}")
            return None
        
        # 주요 계정 추출
        try:
            assets = float(bs_data.get('자산총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            liabilities = float(bs_data.get('부채총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            equity = float(bs_data.get('자본총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            
            # 유동자산, 비유동자산 등 세부 항목
            current_assets = float(bs_data.get('유동자산', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            non_current_assets = assets - current_assets if current_assets > 0 else 0
            
            current_liabilities = float(bs_data.get('유동부채', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            non_current_liabilities = liabilities - current_liabilities if current_liabilities > 0 else 0
            
        except (ValueError, AttributeError) as e:
            print(f"❌ 트리맵 생성 실패: 계정 추출 오류 - {e}")
            return None
        
        # 부채비율과 자본비율 계산
        debt_ratio = (liabilities / assets) * 100 if assets > 0 else 0
        equity_ratio = (equity / assets) * 100 if assets > 0 else 0
        
        print(f"🎯 재무상태표 비율 분석:")
        print(f"   자산총계: {format_currency(assets)}")
        print(f"   부채총계: {format_currency(liabilities)} ({debt_ratio:.1f}%)")
        print(f"   자본총계: {format_currency(equity)} ({equity_ratio:.1f}%)")
        print(f"   부채비율: {debt_ratio:.1f}%")
        print(f"   자본비율: {equity_ratio:.1f}%")
        
        # 서브플롯을 사용한 배치 (좌측: 자산, 우측상단: 부채, 우측하단: 자본)
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
        
        # 서브플롯 생성 (2x2 그리드, 좌측은 전체 높이, 우측은 상하 분할)
        fig = make_subplots(
            rows=2, cols=2,
            specs=[
                [{"type": "treemap", "rowspan": 2}, {"type": "treemap"}],  # 좌측: 자산(전체 높이), 우측상단: 부채
                [None, {"type": "treemap"}]  # 우측하단: 자본
            ],
            subplot_titles=('', '', ''),  # 서브플롯 타이틀 제거
            vertical_spacing=0.005,  # 간격 최소화
            horizontal_spacing=0.005  # 간격 최소화
        )
        
        # 1. 좌측: 자산 (전체 높이)
        asset_labels = ['자산']
        asset_parents = ['']
        asset_values = [assets]
        asset_colors = [self.MODERN_COLORS['assets']['main']]
        asset_text = [f"<b>자산</b><br><b>{format_currency(assets)}</b>"]
        
        # 2. 우측 상단: 부채 (비중에 맞게 크기 조정)
        liability_labels = ['부채']
        liability_parents = ['']
        liability_values = [liabilities]
        liability_colors = [self.MODERN_COLORS['liabilities']['main']]
        liability_text = [f"<b>부채</b><br><b>{format_currency(liabilities)}</b><br><b>({debt_ratio:.1f}%)</b>"]
        
        # 3. 우측 하단: 자본 (비중에 맞게 크기 조정)
        equity_labels = ['자본']
        equity_parents = ['']
        equity_values = [equity]
        equity_colors = [self.MODERN_COLORS['equity']['main']]
        equity_text = [f"<b>자본</b><br><b>{format_currency(equity)}</b><br><b>({equity_ratio:.1f}%)</b>"]
        
        # 각 서브플롯에 트리맵 추가
        print(f"🎯 트리맵 배치:")
        print(f"   자산: {format_currency(assets)} (좌측 전체)")
        print(f"   부채: {format_currency(liabilities)} ({debt_ratio:.1f}%) (우측 상단)")
        print(f"   자본: {format_currency(equity)} ({equity_ratio:.1f}%) (우측 하단)")
        
        # 1. 자산 트리맵 (좌측, row=1, col=1, 전체 높이)
        fig.add_trace(go.Treemap(
            labels=asset_labels,
            parents=asset_parents,
            values=asset_values,
            text=asset_text,
            textinfo="text",
            textfont=dict(size=18, color='white', family='Arial Black'),
            textposition="middle center",
            marker=dict(colors=asset_colors, line=dict(width=2, color='white'))
        ), row=1, col=1)
        
        # 2. 부채 트리맵 (우측 상단, row=1, col=2)
        fig.add_trace(go.Treemap(
            labels=liability_labels,
            parents=liability_parents,
            values=liability_values,
            text=liability_text,
            textinfo="text",
            textfont=dict(size=16, color='white', family='Arial Black'),
            textposition="middle center",
            marker=dict(colors=liability_colors, line=dict(width=2, color='white'))
        ), row=1, col=2)
        
        # 3. 자본 트리맵 (우측 하단, row=2, col=2)
        fig.add_trace(go.Treemap(
            labels=equity_labels,
            parents=equity_parents,
            values=equity_values,
            text=equity_text,
            textinfo="text",
            textfont=dict(size=16, color='white', family='Arial Black'),
            textposition="middle center",
            marker=dict(colors=equity_colors, line=dict(width=2, color='white'))
        ), row=2, col=2)
        
        print("✅ 3개 트리맵 배치 완료")
        
        # 레이아웃 설정
        fig.update_layout(
            title=dict(
                text=f'<b>{year}년 재무상태표 구조</b><br><span style="font-size:14px; color:#666;">부채비율: {debt_ratio:.1f}% | 자본비율: {equity_ratio:.1f}%</span>',
                font=dict(size=20, color=self.MODERN_COLORS['neutral'], family='Arial Black'),
                x=0.5,
                y=0.95
            ),
            paper_bgcolor=self.MODERN_COLORS['background'],
            plot_bgcolor='white',
            font=dict(size=12, color=self.MODERN_COLORS['neutral'], family='Arial'),
            margin=dict(t=100, l=20, r=20, b=20),
            height=600,
            showlegend=False
        )
        
        print("✅ 재무상태표 트리맵 생성 완료!")
        print(f"   부채비율에 따른 부채 사각형 크기: {debt_ratio:.1f}%")
        print(f"   자본비율에 따른 자본 사각형 크기: {equity_ratio:.1f}%")
        
        return fig
    
    def _get_financial_value(self, data, key_candidates):
        """재무 데이터에서 값을 추출하는 헬퍼 메서드"""
        for key in key_candidates:
            if key in data and data[key].get('thstrm_amount'):
                try:
                    value = float(data[key]['thstrm_amount'].replace(',', '') or '0')
                    return value
                except (ValueError, AttributeError):
                    continue
        return 0.0
    
    def create_profitability_spider_chart(self, financial_data, year):
        """수익성 분석 스파이더 차트 생성"""
        try:
            # 재무상태표 및 손익계산서 데이터
            bs_data = (financial_data['financial_statements']['BS'].get('CFS') or 
                      financial_data['financial_statements']['BS'].get('OFS'))
            is_data = (financial_data['financial_statements']['IS'].get('CFS') or 
                      financial_data['financial_statements']['IS'].get('OFS'))
            
            if not bs_data or not is_data:
                print(f"재무제표 데이터 부족 - BS: {bool(bs_data)}, IS: {bool(is_data)}")
                if bs_data:
                    print(f"BS 데이터 키: {list(bs_data.keys())[:10]}")  # 처음 10개만 출력
                if is_data:
                    print(f"IS 데이터 키: {list(is_data.keys())[:10]}")  # 처음 10개만 출력
                return None
            
            # 필요한 재무 데이터 추출 (기존 방식과 동일)
            try:
                total_assets = float(bs_data.get('자산총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                total_equity = float(bs_data.get('자본총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                
                revenue = float(is_data.get('매출액', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                operating_profit = float(is_data.get('영업이익', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                net_income = float(is_data.get('당기순이익', {}).get('thstrm_amount', '0').replace(',', '') or '0')
            except (ValueError, AttributeError) as e:
                print(f"재무 데이터 추출 오류: {e}")
                return None
            
            # 디버깅용 로그
            print(f"수익성 분석 데이터 - 총자산: {total_assets}, 자본: {total_equity}, 매출: {revenue}, 영업이익: {operating_profit}, 순이익: {net_income}")
            
            # 수익성 지표 계산
            profitability_metrics = {}
            
            # 1. 자기자본이익률 (ROE) = 순이익 / 자기자본 × 100
            if total_equity > 0:
                roe = (net_income / total_equity) * 100
                profitability_metrics['자기자본이익률'] = roe
            
            # 2. 총자산이익률 (ROA) = 순이익 / 총자산 × 100
            if total_assets > 0:
                roa = (net_income / total_assets) * 100
                profitability_metrics['총자산이익률'] = roa
            
            # 3. 순이익률 = 순이익 / 매출액 × 100
            if revenue > 0:
                net_profit_margin = (net_income / revenue) * 100
                profitability_metrics['순이익률'] = net_profit_margin
            
            # 4. 영업이익률 = 영업이익 / 매출액 × 100
            if revenue > 0:
                operating_profit_margin = (operating_profit / revenue) * 100
                profitability_metrics['영업이익률'] = operating_profit_margin
            
            # 최소 2개 지표가 있어야 차트 생성
            if len(profitability_metrics) < 2:
                print(f"수익성 지표 부족: {len(profitability_metrics)}개 (최소 2개 필요)")
                print(f"계산된 지표: {profitability_metrics}")
                return None
            
            # 스파이더 차트 생성
            import plotly.graph_objects as go
            
            categories = list(profitability_metrics.keys())
            values = list(profitability_metrics.values())
            
            # 값들을 0-100 범위로 정규화 (시각화를 위해)
            max_value = max(abs(v) for v in values) if values else 1
            normalized_values = []
            
            for v in values:
                if max_value > 0:
                    # 음수도 고려하여 정규화 (0-100 범위)
                    normalized = max(0, min(100, (v / max_value) * 50 + 50))
                    normalized_values.append(normalized)
                else:
                    normalized_values.append(0)
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatterpolar(
                r=normalized_values,
                theta=categories,
                fill='toself',
                name=f'{year}년 수익성',
                line=dict(color=self.MODERN_COLORS['assets']['main'], width=3),
                fillcolor=f"rgba({int(self.MODERN_COLORS['assets']['main'][1:3], 16)}, "
                         f"{int(self.MODERN_COLORS['assets']['main'][3:5], 16)}, "
                         f"{int(self.MODERN_COLORS['assets']['main'][5:7], 16)}, 0.3)",
                hovertemplate='<b>%{theta}</b><br>' +
                            '값: %{customdata:.2f}%<br>' +
                            '<extra></extra>',
                customdata=values
            ))
            
            # 각 지표별 해석 기준 정의
            profitability_interpretations = {
                '자기자본이익률': {
                    'description': '자기자본 대비 순이익 비율 (투자 수익성)',
                    'excellent': '15% 이상',
                    'good': '10-15%', 
                    'average': '5-10%',
                    'poor': '5% 미만'
                },
                '총자산이익률': {
                    'description': '총자산 대비 순이익 비율 (자산 활용 효율성)',
                    'excellent': '10% 이상',
                    'good': '5-10%',
                    'average': '3-5%', 
                    'poor': '3% 미만'
                },
                '순이익률': {
                    'description': '매출 대비 순이익 비율 (최종 수익성)',
                    'excellent': '15% 이상',
                    'good': '10-15%',
                    'average': '5-10%',
                    'poor': '5% 미만'
                },
                '영업이익률': {
                    'description': '매출 대비 영업이익 비율 (본업 수익성)',
                    'excellent': '20% 이상', 
                    'good': '10-20%',
                    'average': '5-10%',
                    'poor': '5% 미만'
                }
            }

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100],
                        ticksuffix='',
                        tickfont=dict(size=10),
                        gridcolor='lightgray'
                    ),
                    angularaxis=dict(
                        tickfont=dict(size=12, color=self.MODERN_COLORS['neutral']),
                        gridcolor='lightgray'
                    )
                ),
                title=dict(
                    text=f'<b>{year}년 수익성 분석</b><br><span style="font-size:14px; color:#666;">ROE, ROA, 순이익률, 영업이익률</span>',
                    font=dict(size=18, color=self.MODERN_COLORS['neutral'], family='Arial Black'),
                    x=0.5,
                    y=0.95
                ),
                showlegend=True,  # 범례 표시
                legend=dict(
                    x=1.02,
                    y=0.5,
                    bgcolor="rgba(255,255,255,0.8)",
                    bordercolor=self.MODERN_COLORS['assets']['main'],
                    borderwidth=1,
                    font=dict(size=10)
                ),
                paper_bgcolor=self.MODERN_COLORS['background'],
                plot_bgcolor='white',
                height=650,  # 높이 증가
                margin=dict(t=80, l=50, r=350, b=80)  # 오른쪽 마진 더 증가
            )
            
            # 수익성 지표 값과 해석을 깔끔하게 정리
            annotations = []
            y_positions = [0.9, 0.7, 0.5, 0.3]  # 위치 조정
            
            for i, (metric, value) in enumerate(profitability_metrics.items()):
                interpretation = profitability_interpretations.get(metric, {})
                
                # 값에 따른 평가 결정
                if metric in ['자기자본이익률', '순이익률']:
                    if value >= 15:
                        evaluation = "우수"
                        color = "#28a745"  # 녹색
                    elif value >= 10:
                        evaluation = "양호"
                        color = "#17a2b8"  # 청록색
                    elif value >= 5:
                        evaluation = "보통"
                        color = "#ffc107"  # 노란색
                    else:
                        evaluation = "개선필요"
                        color = "#dc3545"  # 빨간색
                elif metric == '총자산이익률':
                    if value >= 10:
                        evaluation = "우수"
                        color = "#28a745"
                    elif value >= 5:
                        evaluation = "양호"
                        color = "#17a2b8"
                    elif value >= 3:
                        evaluation = "보통"
                        color = "#ffc107"
                    else:
                        evaluation = "개선필요"
                        color = "#dc3545"
                elif metric == '영업이익률':
                    if value >= 20:
                        evaluation = "우수"
                        color = "#28a745"
                    elif value >= 10:
                        evaluation = "양호"
                        color = "#17a2b8"
                    elif value >= 5:
                        evaluation = "보통"
                        color = "#ffc107"
                    else:
                        evaluation = "개선필요"
                        color = "#dc3545"
                
                # 지표별 상세 정보를 더 깔끔하게 정리
                annotation_text = f"<b style='font-size:12px; color:{color}'>{metric}</b><br>" + \
                               f"<b style='font-size:14px; color:{color}'>{value:.2f}% ({evaluation})</b><br>" + \
                               f"<span style='font-size:9px; color:#444'>{interpretation.get('description', '')}</span><br>" + \
                               f"<span style='font-size:8px; color:#666'>" + \
                               f"<b>평가기준:</b><br>" + \
                               f"우수: {interpretation.get('excellent', '')} | 양호: {interpretation.get('good', '')}<br>" + \
                               f"보통: {interpretation.get('average', '')} | 개선: {interpretation.get('poor', '')}</span>"
                
                annotations.append(dict(
                    text=annotation_text,
                    xref="paper", yref="paper",
                    x=1.02, y=y_positions[i] if i < len(y_positions) else 0.1,
                    showarrow=False,
                    font=dict(size=10, color=self.MODERN_COLORS['neutral']),
                    bgcolor="rgba(255,255,255,0.95)",
                    bordercolor=color,
                    borderwidth=2,
                    borderpad=10,
                    align="left",
                    width=280  # 고정 너비로 정렬
                ))
            
            fig.update_layout(annotations=annotations)
            
            return fig
            
        except (ValueError, AttributeError, KeyError) as e:
            print(f"수익성 스파이더 차트 생성 오류: {e}")
            print(f"전체 재무 데이터 구조: {financial_data.keys() if isinstance(financial_data, dict) else type(financial_data)}")
            if isinstance(financial_data, dict) and 'financial_statements' in financial_data:
                print(f"재무제표 구조: {financial_data['financial_statements'].keys()}")
                if 'BS' in financial_data['financial_statements']:
                    print(f"BS 구조: {financial_data['financial_statements']['BS'].keys()}")
                if 'IS' in financial_data['financial_statements']:
                    print(f"IS 구조: {financial_data['financial_statements']['IS'].keys()}")
            return None
    
    def get_ratio_definitions(self):
        """재무비율 정의 및 해석기준"""
        return {
            '유동비율': {
                'name': '유동비율 (Current Ratio)',
                'formula': '유동자산 ÷ 유동부채 × 100',
                'description': '1년 이내에 현금화 가능한 자산으로 1년 이내 상환해야 할 부채를 얼마나 충당할 수 있는지 나타내는 단기 지급능력 지표',
                'interpretation_criteria': {
                    '우수': '200% 이상 - 단기 채무상환능력이 매우 양호함',
                    '양호': '150% ~ 199% - 단기 채무상환능력이 안정적임',
                    '보통': '100% ~ 149% - 단기 채무상환능력이 적정 수준임',
                    '주의': '100% 미만 - 단기 채무상환능력이 부족할 수 있음'
                }
            },
            '부채비율': {
                'name': '부채비율 (Debt to Equity Ratio)',
                'formula': '부채총계 ÷ 자본총계 × 100',
                'description': '자기자본 대비 부채의 비중을 나타내는 재무안정성 지표. 낮을수록 재무구조가 안정적임',
                'interpretation_criteria': {
                    '우수': '100% 이하 - 재무구조가 매우 안정적임',
                    '양호': '101% ~ 200% - 재무구조가 양호함',
                    '보통': '201% ~ 300% - 재무구조에 주의가 필요함',
                    '위험': '300% 초과 - 재무구조가 불안정함'
                }
            },
            '자기자본비율': {
                'name': '자기자본비율 (Equity Ratio)',
                'formula': '자본총계 ÷ 자산총계 × 100',
                'description': '총자산 중 자기자본이 차지하는 비중을 나타내는 재무안정성 지표. 높을수록 재무구조가 안정적임',
                'interpretation_criteria': {
                    '우수': '50% 이상 - 재무구조가 매우 안정적임',
                    '양호': '30% ~ 49% - 재무구조가 양호함',
                    '보통': '20% ~ 29% - 재무구조가 보통 수준임',
                    '주의': '20% 미만 - 재무구조가 불안정할 수 있음'
                }
            },
            '이자보상배율': {
                'name': '이자보상배율 (Interest Coverage Ratio)',
                'formula': '영업이익 ÷ 금융비용',
                'description': '영업이익으로 이자비용을 몇 배나 충당할 수 있는지를 나타내는 지표. 높을수록 이자지급능력이 양호함',
                'interpretation_criteria': {
                    '우수': '5배 이상 - 이자지급능력이 매우 양호함',
                    '양호': '2.5배 ~ 4.9배 - 이자지급능력이 안정적임',
                    '보통': '1.5배 ~ 2.4배 - 이자지급능력이 보통 수준임',
                    '위험': '1.5배 미만 - 이자지급에 어려움이 있을 수 있음'
                }
            },
            'ROE': {
                'name': 'ROE (Return on Equity)',
                'formula': '당기순이익 ÷ 자본총계 × 100',
                'description': '자기자본을 이용하여 얼마나 효율적으로 이익을 창출했는지를 나타내는 수익성 지표',
                'interpretation_criteria': {
                    '우수': '15% 이상 - 자기자본 수익성이 매우 우수함',
                    '양호': '10% ~ 14.9% - 자기자본 수익성이 양호함',
                    '보통': '5% ~ 9.9% - 자기자본 수익성이 보통 수준임',
                    '부진': '5% 미만 - 자기자본 수익성이 부진함'
                }
            }
        }

    def calculate_financial_ratios(self, financial_data):
        """
        재무비율 계산
        
        Args:
            financial_data (dict): 파싱된 재무제표 데이터
            
        Returns:
            dict: 계산된 재무비율들
        """
        ratios = {}
        ratio_definitions = self.get_ratio_definitions()
        
        try:
            # 재무상태표 데이터
            bs_data = (financial_data['financial_statements']['BS'].get('CFS') or 
                      financial_data['financial_statements']['BS'].get('OFS'))
            
            # 손익계산서 데이터
            is_data = (financial_data['financial_statements']['IS'].get('CFS') or 
                      financial_data['financial_statements']['IS'].get('OFS'))
            
            if bs_data:
                # 주요 계정 추출
                current_assets = float(bs_data.get('유동자산', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                current_liabilities = float(bs_data.get('유동부채', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                total_assets = float(bs_data.get('자산총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                total_liabilities = float(bs_data.get('부채총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                total_equity = float(bs_data.get('자본총계', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                
                # 1. 유동비율 (Current Ratio)
                if current_liabilities > 0:
                    current_ratio = (current_assets / current_liabilities) * 100
                    ratios['유동비율'] = {
                        'value': current_ratio,
                        'unit': '%',
                        'interpretation': self._interpret_current_ratio(current_ratio),
                        'definition': ratio_definitions['유동비율']
                    }
                
                # 2. 부채비율 (Debt Ratio)
                if total_equity > 0:
                    debt_ratio = (total_liabilities / total_equity) * 100
                    ratios['부채비율'] = {
                        'value': debt_ratio,
                        'unit': '%',
                        'interpretation': self._interpret_debt_ratio(debt_ratio),
                        'definition': ratio_definitions['부채비율']
                    }
                
                # 3. 자기자본비율 (Equity Ratio)
                if total_assets > 0:
                    equity_ratio = (total_equity / total_assets) * 100
                    ratios['자기자본비율'] = {
                        'value': equity_ratio,
                        'unit': '%',
                        'interpretation': self._interpret_equity_ratio(equity_ratio),
                        'definition': ratio_definitions['자기자본비율']
                    }
            
            if is_data and bs_data:
                # 손익계산서에서 필요한 데이터
                net_income = float(is_data.get('당기순이익', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                operating_income = float(is_data.get('영업이익', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                interest_expense = float(is_data.get('금융비용', {}).get('thstrm_amount', '0').replace(',', '') or '0')
                
                # 4. 이자보상배율 (Interest Coverage Ratio)
                if interest_expense > 0:
                    interest_coverage = operating_income / interest_expense
                    ratios['이자보상배율'] = {
                        'value': interest_coverage,
                        'unit': '배',
                        'interpretation': self._interpret_interest_coverage(interest_coverage),
                        'definition': ratio_definitions['이자보상배율']
                    }
                
                # 5. ROE (Return on Equity)
                if total_equity > 0:
                    roe = (net_income / total_equity) * 100
                    ratios['ROE'] = {
                        'value': roe,
                        'unit': '%',
                        'interpretation': self._interpret_roe(roe),
                        'definition': ratio_definitions['ROE']
                    }
        
        except (ValueError, AttributeError, KeyError):
            pass
        
        return ratios
    
    def _interpret_current_ratio(self, ratio):
        """유동비율 해석"""
        if ratio >= 200:
            return "우수 - 단기 채무상환능력이 매우 양호함"
        elif ratio >= 150:
            return "양호 - 단기 채무상환능력이 안정적임"
        elif ratio >= 100:
            return "보통 - 단기 채무상환능력이 적정 수준임"
        else:
            return "주의 - 단기 채무상환능력이 부족할 수 있음"
    
    def _interpret_debt_ratio(self, ratio):
        """부채비율 해석"""
        if ratio <= 100:
            return "우수 - 재무구조가 매우 안정적임"
        elif ratio <= 200:
            return "양호 - 재무구조가 안정적임"
        elif ratio <= 300:
            return "보통 - 재무구조가 적정 수준임"
        else:
            return "주의 - 부채 의존도가 높아 재무위험이 클 수 있음"
    
    def _interpret_equity_ratio(self, ratio):
        """자기자본비율 해석"""
        if ratio >= 50:
            return "우수 - 자기자본이 충분하여 재무안정성이 높음"
        elif ratio >= 30:
            return "양호 - 자기자본이 적정 수준임"
        elif ratio >= 20:
            return "보통 - 자기자본이 최소 수준임"
        else:
            return "주의 - 자기자본이 부족하여 재무위험이 클 수 있음"
    
    def _interpret_interest_coverage(self, ratio):
        """이자보상배율 해석"""
        if ratio >= 10:
            return "우수 - 이자지급능력이 매우 안정적임"
        elif ratio >= 5:
            return "양호 - 이자지급능력이 안정적임"
        elif ratio >= 2.5:
            return "보통 - 이자지급능력이 적정 수준임"
        else:
            return "주의 - 이자지급능력이 부족할 수 있음"
    
    def _interpret_roe(self, ratio):
        """ROE 해석"""
        if ratio >= 15:
            return "우수 - 자기자본 수익성이 매우 높음"
        elif ratio >= 10:
            return "양호 - 자기자본 수익성이 양호함"
        elif ratio >= 5:
            return "보통 - 자기자본 수익성이 적정 수준임"
        elif ratio >= 0:
            return "저조 - 자기자본 수익성이 낮음"
        else:
            return "손실 - 당기순손실 발생"
    
    def create_comparison_chart(self, current_data, previous_data, chart_type='balance_sheet'):
        """
        당기/전기 비교 차트 생성
        
        Args:
            current_data (dict): 당기 데이터
            previous_data (dict): 전기 데이터
            chart_type (str): 'balance_sheet' 또는 'income_statement'
            
        Returns:
            dict: Plotly 차트 데이터
        """
        if chart_type == 'balance_sheet':
            return self._create_balance_sheet_comparison(current_data, previous_data)
        else:
            return self._create_income_statement_comparison(current_data, previous_data)
    
    def _create_balance_sheet_comparison(self, current_data, previous_data):
        """재무상태표 비교 차트"""
        try:
            # 데이터 추출
            categories = ['자산총계', '부채총계', '자본총계']
            current_values = []
            previous_values = []
            
            for category in categories:
                current_val = float(current_data.get(category, {}).get('thstrm_amount', '0').replace(',', '') or '0')
                previous_val = float(current_data.get(category, {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                
                current_values.append(current_val)
                previous_values.append(previous_val)
            
            # 조원 단위로 변환
            previous_values_trillion = [v / 1_000_000_000_000 for v in previous_values]
            current_values_trillion = [v / 1_000_000_000_000 for v in current_values]
            
            # 차트 생성
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='전기',
                x=categories,
                y=previous_values_trillion,
                marker_color=self.MODERN_COLORS['assets']['main'],
                text=[f"{v:.1f}조원" for v in previous_values_trillion],
                textposition='outside',
                textfont=dict(size=10, color='black', family='Arial Black'),
                customdata=[format_currency(v) for v in previous_values],
                hovertemplate='<b>%{x} (전기)</b><br>금액: %{customdata}<extra></extra>',
                width=0.35  # 막대 넓이 줄이기
            ))
            
            fig.add_trace(go.Bar(
                name='당기',
                x=categories,
                y=current_values_trillion,
                marker_color=self.MODERN_COLORS['liabilities']['main'],
                text=[f"{v:.1f}조원" for v in current_values_trillion],
                textposition='outside',
                textfont=dict(size=10, color='black', family='Arial Black'),
                customdata=[format_currency(v) for v in current_values],
                hovertemplate='<b>%{x} (당기)</b><br>금액: %{customdata}<extra></extra>',
                width=0.35  # 막대 넓이 줄이기
            ))
            
            fig.update_layout(
                title=dict(
                    text='재무상태표 당기/전기 비교',
                    font=dict(size=14, color=self.MODERN_COLORS['neutral'], family='Arial Black'),
                    x=0.5
                ),
                xaxis=dict(
                    title='',  # x축 제목 제거
                    tickfont=dict(size=10, color=self.MODERN_COLORS['neutral'])
                ),
                yaxis=dict(
                    title='금액 (조원)',
                    tickformat='.1f',
                    ticksuffix='조원',
                    tickfont=dict(size=10, color=self.MODERN_COLORS['neutral'])
                ),
                barmode='group',
                template='plotly_white',
                font=dict(size=10, color=self.MODERN_COLORS['neutral']),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=9)
                ),
                height=380,  # 고정 높이
                width=None,  # 자동 너비
                autosize=True,  # 자동 크기 조정
                margin=dict(t=50, l=40, r=20, b=40),
                paper_bgcolor=self.MODERN_COLORS['background'],
                plot_bgcolor='white',
                bargap=0.6  # 막대 간격을 넓혀서 막대 넓이 줄이기
            )
            
            # y축 자동 조정
            max_value = max(max(current_values_trillion), max(previous_values_trillion))
            fig.update_yaxes(
                range=[0, max_value * 1.1],
                tickformat='.1f'
            )
            
            return fig
            
        except Exception as e:
            return None
    
    def _create_income_statement_comparison(self, current_data, previous_data):
        """손익계산서 비교 차트"""
        try:
            categories = ['매출액', '영업이익', '당기순이익']
            current_values = []
            previous_values = []
            
            for category in categories:
                current_val = float(current_data.get(category, {}).get('thstrm_amount', '0').replace(',', '') or '0')
                previous_val = float(current_data.get(category, {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                
                current_values.append(current_val)
                previous_values.append(previous_val)
            
            # 조원 단위로 변환
            previous_values_trillion = [v / 1_000_000_000_000 for v in previous_values]
            current_values_trillion = [v / 1_000_000_000_000 for v in current_values]
            
            # 차트 생성
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='전기',
                x=categories,
                y=previous_values_trillion,
                marker_color=self.MODERN_COLORS['equity']['main'],
                text=[f"{v:.1f}조원" for v in previous_values_trillion],
                textposition='outside',
                textfont=dict(size=10, color='black', family='Arial Black'),
                customdata=[format_currency(v) for v in previous_values],
                hovertemplate='<b>%{x} (전기)</b><br>금액: %{customdata}<extra></extra>',
                width=0.35  # 막대 넓이 줄이기
            ))
            
            fig.add_trace(go.Bar(
                name='당기',
                x=categories,
                y=current_values_trillion,
                marker_color=self.MODERN_COLORS['income']['main'],
                text=[f"{v:.1f}조원" for v in current_values_trillion],
                textposition='outside',
                textfont=dict(size=10, color='black', family='Arial Black'),
                customdata=[format_currency(v) for v in current_values],
                hovertemplate='<b>%{x} (당기)</b><br>금액: %{customdata}<extra></extra>',
                width=0.35  # 막대 넓이 줄이기
            ))
            
            fig.update_layout(
                title=dict(
                    text='손익계산서 당기/전기 비교',
                    font=dict(size=14, color=self.MODERN_COLORS['neutral'], family='Arial Black'),
                    x=0.5
                ),
                xaxis=dict(
                    title='',  # x축 제목 제거
                    tickfont=dict(size=10, color=self.MODERN_COLORS['neutral'])
                ),
                yaxis=dict(
                    title='금액 (조원)',
                    tickformat='.1f',
                    ticksuffix='조원',
                    tickfont=dict(size=10, color=self.MODERN_COLORS['neutral'])
                ),
                barmode='group',
                template='plotly_white',
                font=dict(size=10, color=self.MODERN_COLORS['neutral']),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=9)
                ),
                height=380,  # 고정 높이
                width=None,  # 자동 너비
                autosize=True,  # 자동 크기 조정
                margin=dict(t=50, l=40, r=20, b=40),
                paper_bgcolor=self.MODERN_COLORS['background'],
                plot_bgcolor='white',
                bargap=0.6  # 막대 간격을 넓혀서 막대 넓이 줄이기
            )
            
            # y축 자동 조정
            max_value = max(max(current_values_trillion), max(previous_values_trillion))
            fig.update_yaxes(
                range=[0, max_value * 1.1],
                tickformat='.1f'
            )
            
            return fig
            
        except Exception as e:
            return None
    
    def create_multi_year_dashboard(self, multi_year_data):
        """
        다년도 시계열 분석 대시보드 생성
        
        Args:
            multi_year_data (dict): 연도별 재무제표 데이터
            
        Returns:
            dict: 시계열 분석 차트 데이터
        """
        # 서브플롯 생성 (3x2 레이아웃 - 더 많은 차트)
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                '📈 매출액 및 영업이익 추이', '💰 순이익 및 ROE 추이', 
                '🏢 자산, 부채, 자본 추이', '📊 주요 재무비율 추이',
                '💧 유동성 지표 추이', '⚖️ 안정성 지표 추이'
            ),
            specs=[
                [{"secondary_y": True}, {"secondary_y": True}],
                [{"secondary_y": False}, {"secondary_y": True}],
                [{"secondary_y": False}, {"secondary_y": False}]
            ],
            vertical_spacing=0.08,
            horizontal_spacing=0.1
        )
        
        years = []
        revenue_data = []
        operating_profit_data = []
        profit_data = []
        assets_data = []
        liabilities_data = []
        equity_data = []
        roe_data = []
        debt_ratio_data = []
        current_ratio_data = []
        equity_ratio_data = []
        
        # 데이터 추출
        for year, data in sorted(multi_year_data.items()):
            if data and data.get('list'):
                years.append(int(year))
                
                # 손익계산서 데이터
                is_items = [item for item in data['list'] if item.get('sj_div') == 'IS']
                revenue = self._extract_account_value(is_items, '매출액')
                operating_profit = self._extract_account_value(is_items, '영업이익')
                profit = self._extract_account_value(is_items, '당기순이익')
                
                revenue_data.append(revenue / 1_000_000_000_000)  # 조원 단위
                operating_profit_data.append(operating_profit / 1_000_000_000_000)  # 조원 단위
                profit_data.append(profit / 1_000_000_000_000)  # 조원 단위
                
                # 재무상태표 데이터
                bs_items = [item for item in data['list'] if item.get('sj_div') == 'BS']
                assets = self._extract_account_value(bs_items, '자산총계')
                liabilities = self._extract_account_value(bs_items, '부채총계')
                equity = self._extract_account_value(bs_items, '자본총계')
                current_assets = self._extract_account_value(bs_items, '유동자산')
                current_liabilities = self._extract_account_value(bs_items, '유동부채')
                
                assets_data.append(assets / 1_000_000_000_000)  # 조원 단위
                liabilities_data.append(liabilities / 1_000_000_000_000)  # 조원 단위
                equity_data.append(equity / 1_000_000_000_000)  # 조원 단위
                
                # 재무비율 계산
                roe = (profit / equity * 100) if equity > 0 else 0
                debt_ratio = (liabilities / equity * 100) if equity > 0 else 0
                current_ratio = (current_assets / current_liabilities * 100) if current_liabilities > 0 else 0
                equity_ratio = (equity / assets * 100) if assets > 0 else 0
                
                roe_data.append(roe)
                debt_ratio_data.append(debt_ratio)
                current_ratio_data.append(current_ratio)
                equity_ratio_data.append(equity_ratio)
        
        # 차트 추가
        # 1. 매출액 및 영업이익 추이 (조원 단위)
        fig.add_trace(
            go.Scatter(x=years, y=revenue_data, name='매출액 (조원)',
                      line=dict(color=self.MODERN_COLORS['income']['main'], width=4),
                      marker=dict(size=10, symbol='circle')),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=years, y=operating_profit_data, name='영업이익 (조원)',
                      line=dict(color=self.MODERN_COLORS['income']['secondary'], width=3, dash='dot'),
                      marker=dict(size=8, symbol='diamond'),
                      yaxis='y2'),
            row=1, col=1, secondary_y=True
        )
        
        # 2. 순이익 및 ROE 추이
        fig.add_trace(
            go.Scatter(x=years, y=profit_data, name='당기순이익 (조원)',
                      line=dict(color=self.MODERN_COLORS['equity']['main'], width=4),
                      marker=dict(size=10, symbol='square')),
            row=1, col=2
        )
        fig.add_trace(
            go.Scatter(x=years, y=roe_data, name='ROE (%)',
                      line=dict(color=self.MODERN_COLORS['accent'], width=3, dash='dash'),
                      marker=dict(size=8, symbol='triangle-up'),
                      yaxis='y4'),
            row=1, col=2, secondary_y=True
        )
        
        # 3. 자산, 부채, 자본 추이 (조원 단위)
        fig.add_trace(
            go.Scatter(x=years, y=assets_data, name='자산총계 (조원)',
                      line=dict(color=self.MODERN_COLORS['assets']['main'], width=4),
                      marker=dict(size=10, symbol='circle')),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=years, y=liabilities_data, name='부채총계 (조원)',
                      line=dict(color=self.MODERN_COLORS['liabilities']['main'], width=3),
                      marker=dict(size=8, symbol='square')),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=years, y=equity_data, name='자본총계 (조원)',
                      line=dict(color=self.MODERN_COLORS['equity']['main'], width=3),
                      marker=dict(size=8, symbol='diamond')),
            row=2, col=1
        )
        
        # 4. 주요 재무비율 추이
        fig.add_trace(
            go.Scatter(x=years, y=debt_ratio_data, name='부채비율 (%)',
                      line=dict(color=self.MODERN_COLORS['liabilities']['main'], width=3),
                      marker=dict(size=8, symbol='circle')),
            row=2, col=2
        )
        fig.add_trace(
            go.Scatter(x=years, y=equity_ratio_data, name='자기자본비율 (%)',
                      line=dict(color=self.MODERN_COLORS['equity']['main'], width=3, dash='dot'),
                      marker=dict(size=8, symbol='square'),
                      yaxis='y8'),
            row=2, col=2, secondary_y=True
        )
        
        # 5. 유동성 지표 추이
        fig.add_trace(
            go.Scatter(x=years, y=current_ratio_data, name='유동비율 (%)',
                      line=dict(color=self.MODERN_COLORS['assets']['light'], width=3),
                      marker=dict(size=8, symbol='circle')),
            row=3, col=1
        )
        
        # 6. 안정성 지표 추이 (부채비율과 자기자본비율)
        fig.add_trace(
            go.Scatter(x=years, y=debt_ratio_data, name='부채비율 (%)',
                      line=dict(color=self.MODERN_COLORS['liabilities']['secondary'], width=3),
                      marker=dict(size=8, symbol='triangle-down')),
            row=3, col=2
        )
        fig.add_trace(
            go.Scatter(x=years, y=equity_ratio_data, name='자기자본비율 (%)',
                      line=dict(color=self.MODERN_COLORS['equity']['secondary'], width=3, dash='dash'),
                      marker=dict(size=8, symbol='triangle-up')),
            row=3, col=2
        )
        
        # 레이아웃 업데이트
        fig.update_layout(
            title=dict(
                text=f'<b>📊 {years[0]}년~{years[-1]}년 재무제표 시계열 분석</b>',
                font=dict(size=24, color=self.MODERN_COLORS['neutral'], family='Arial Black'),
                x=0.5,
                y=0.98
            ),
            template='plotly_white',
            font=dict(size=11, color=self.MODERN_COLORS['neutral']),
            paper_bgcolor=self.MODERN_COLORS['background'],
            plot_bgcolor='white',
            height=1000,  # 3x2 레이아웃에 맞게 높이 증가
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.08,
                xanchor="center",
                x=0.5,
                font=dict(size=10)
            ),
            margin=dict(t=80, l=60, r=60, b=100)
        )
        
        # 각 축에 대한 레이블 설정
        fig.update_xaxes(title_text="연도", title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="금액 (조원)", row=1, col=1, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="금액 (조원)", row=1, col=2, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="금액 (조원)", row=2, col=1, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="비율 (%)", row=2, col=2, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="비율 (%)", row=3, col=1, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="비율 (%)", row=3, col=2, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        
        # Secondary y축 레이블
        fig.update_yaxes(title_text="영업이익 (조원)", secondary_y=True, row=1, col=1, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="ROE (%)", secondary_y=True, row=1, col=2, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        fig.update_yaxes(title_text="자기자본비율 (%)", secondary_y=True, row=2, col=2, title_font=dict(size=12, color=self.MODERN_COLORS['neutral']))
        
        return fig
    
    def _extract_account_value(self, items, account_name):
        """특정 계정의 값을 추출"""
        for item in items:
            if item.get('account_nm') == account_name:
                try:
                    return float(item.get('thstrm_amount', '0').replace(',', '') or '0')
                except ValueError:
                    return 0
        return 0

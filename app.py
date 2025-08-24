#!/usr/bin/env python3
"""
재무제표 시각화 웹 애플리케이션
"""

from flask import Flask, render_template, request, jsonify
import json
import pandas as pd
import plotly.graph_objs as go
try:
    import plotly.utils
    PlotlyJSONEncoder = plotly.utils.PlotlyJSONEncoder
except:
    try:
        from plotly.utils import PlotlyJSONEncoder
    except:
        import plotly.io as pio
        PlotlyJSONEncoder = None
from datetime import datetime
import os

from company_database import CompanyDatabase
from opendart_client import OpenDartClient
from financial_analyzer import FinancialAnalyzer
from gemini_analyzer import GeminiAnalyzer
from utils import format_currency, format_percentage, format_change_rate

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # 실제 운영시에는 환경변수로 설정

# 전역 객체 초기화
try:
    db = CompanyDatabase()
    dart_client = OpenDartClient()
    analyzer = FinancialAnalyzer()
    gemini_analyzer = GeminiAnalyzer()
    print("✅ 데이터베이스, API 클라이언트 및 분석기 초기화 완료")
except Exception as e:
    print(f"❌ 초기화 오류: {e}")
    db = None
    dart_client = None
    analyzer = None
    gemini_analyzer = None

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/api/search_companies')
def search_companies():
    """회사 검색 API"""
    if not db:
        return jsonify({'error': '데이터베이스를 사용할 수 없습니다'}), 500
    
    query = request.args.get('q', '').strip()
    limit = int(request.args.get('limit', 10))
    
    # 검색 옵션 처리
    search_option = None
    if request.args.get('all', 'false').lower() == 'true':
        search_option = 'all'
    elif request.args.get('listed_only', 'false').lower() == 'true':
        search_option = 'listed_only'
    elif request.args.get('unlisted_only', 'false').lower() == 'true':
        search_option = 'unlisted_only'
    else:
        search_option = 'all'  # 기본값
    
    if not query:
        return jsonify({'companies': []})
    
    try:
        companies = db.search_companies(query, limit=limit, search_option=search_option)
        return jsonify({'companies': companies})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/company/<corp_code>')
def get_company(corp_code):
    """회사 정보 조회 API"""
    if not db:
        return jsonify({'error': '데이터베이스를 사용할 수 없습니다'}), 500
    
    try:
        company = db.get_company_by_code(corp_code)
        if company:
            return jsonify(company)
        else:
            return jsonify({'error': '회사를 찾을 수 없습니다'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/financial_data/<corp_code>')
def get_financial_data(corp_code):
    """재무제표 데이터 조회 API"""
    if not dart_client:
        return jsonify({'error': 'API 클라이언트를 사용할 수 없습니다'}), 500
    year = request.args.get('year', str(datetime.now().year - 1))
    reprt_code = request.args.get('reprt_code', '11011')
    
    try:
        # 재무제표 데이터 조회
        financial_data = dart_client.get_financial_statement(corp_code, year, reprt_code)
        
        if not financial_data:
            return jsonify({'error': '재무제표 데이터를 가져올 수 없습니다'}), 404
        
        # 데이터 파싱
        parsed_data = dart_client.parse_financial_data(financial_data)
        
        return jsonify(parsed_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/financial_chart/<corp_code>')
def get_financial_chart(corp_code):
    """재무제표 차트 데이터 생성 API"""
    if not dart_client:
        return jsonify({'error': 'API 클라이언트를 사용할 수 없습니다'}), 500
    start_year = int(request.args.get('start_year', datetime.now().year - 3))
    end_year = int(request.args.get('end_year', datetime.now().year - 1))
    chart_type = request.args.get('chart_type', 'revenue')
    
    try:
        # 여러 연도 데이터 조회
        multi_year_data = dart_client.get_financial_statements_multi_year(
            corp_code, start_year, end_year, '11011'
        )
        
        # 차트 데이터 생성
        chart_data = create_financial_chart(multi_year_data, chart_type, dart_client)
        
        return jsonify(chart_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/comprehensive_analysis/<corp_code>')
def get_comprehensive_analysis(corp_code):
    """종합 재무분석 API"""
    if not dart_client or not analyzer:
        return jsonify({'error': 'API 클라이언트를 사용할 수 없습니다'}), 500
    
    year = request.args.get('year', str(datetime.now().year - 1))
    report_code = request.args.get('report_code', '11011')  # 사업보고서 필터 추가
    
    try:
        # 재무제표 데이터 조회
        financial_data = dart_client.get_financial_statement(corp_code, year, report_code)
        if not financial_data:
            return jsonify({'error': '재무제표 데이터를 가져올 수 없습니다'}), 404
        
        parsed_data = dart_client.parse_financial_data(financial_data)
        if not parsed_data:
            return jsonify({'error': '재무제표 데이터 파싱 실패'}), 500
        
        result = {
            'company_info': parsed_data['company_info'],
            'charts': {},
            'ratios': {},
            'summary': {}
        }
        
        # 1. 트리맵 차트
        print(f"📊 트리맵 생성 시작...")
        treemap_fig = analyzer.create_treemap_balance_sheet(parsed_data, year)
        if treemap_fig:
            print(f"✅ 트리맵 생성 성공, JSON 변환 중...")
            if PlotlyJSONEncoder:
                result['charts']['treemap'] = json.dumps(treemap_fig, cls=PlotlyJSONEncoder)
            else:
                result['charts']['treemap'] = pio.to_json(treemap_fig)
            print(f"✅ 트리맵 JSON 변환 완료")
        else:
            print(f"❌ 트리맵 생성 실패")
        
        # 2. 재무비율 계산
        result['ratios'] = analyzer.calculate_financial_ratios(parsed_data)
        
        # 3. 당기/전기 비교 차트
        bs_data = (parsed_data['financial_statements']['BS'].get('CFS') or 
                  parsed_data['financial_statements']['BS'].get('OFS'))
        is_data = (parsed_data['financial_statements']['IS'].get('CFS') or 
                  parsed_data['financial_statements']['IS'].get('OFS'))
        
        if bs_data:
            bs_comparison_fig = analyzer.create_comparison_chart(bs_data, None, 'balance_sheet')
            if bs_comparison_fig:
                if PlotlyJSONEncoder:
                    result['charts']['balance_sheet_comparison'] = json.dumps(bs_comparison_fig, cls=PlotlyJSONEncoder)
                else:
                    result['charts']['balance_sheet_comparison'] = pio.to_json(bs_comparison_fig)
        
        if is_data:
            is_comparison_fig = analyzer.create_comparison_chart(is_data, None, 'income_statement')
            if is_comparison_fig:
                if PlotlyJSONEncoder:
                    result['charts']['income_statement_comparison'] = json.dumps(is_comparison_fig, cls=PlotlyJSONEncoder)
                else:
                    result['charts']['income_statement_comparison'] = pio.to_json(is_comparison_fig)
        
        # 4. 요약 테이블 데이터
        result['summary'] = create_summary_table(bs_data, is_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/multi_year_dashboard/<corp_code>')
def get_multi_year_dashboard(corp_code):
    """다년도 통합 대시보드 API"""
    if not dart_client or not analyzer:
        return jsonify({'error': 'API 클라이언트를 사용할 수 없습니다'}), 500
    
    start_year = int(request.args.get('start_year', datetime.now().year - 5))
    end_year = int(request.args.get('end_year', datetime.now().year - 1))
    
    try:
        # 다년도 데이터 조회
        multi_year_data = dart_client.get_financial_statements_multi_year(
            corp_code, start_year, end_year, '11011'
        )
        
        # 통합 대시보드 생성
        dashboard_fig = analyzer.create_multi_year_dashboard(multi_year_data)
        
        if PlotlyJSONEncoder:
            dashboard_json = json.dumps(dashboard_fig, cls=PlotlyJSONEncoder)
        else:
            dashboard_json = pio.to_json(dashboard_fig)
        
        return jsonify({
            'dashboard': dashboard_json,
            'years_analyzed': list(range(start_year, end_year + 1))
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profitability_spider/<corp_code>')
def get_profitability_spider(corp_code):
    """수익성 분석 스파이더 차트 API"""
    if not dart_client or not analyzer:
        return jsonify({'error': 'API 클라이언트를 사용할 수 없습니다'}), 500
    
    year = int(request.args.get('year', datetime.now().year - 1))
    report_code = request.args.get('report_code', '11011')  # 사업보고서 필터 추가
    
    try:
        # 재무제표 데이터 조회
        financial_data = dart_client.get_financial_statement(corp_code, year, report_code)
        if not financial_data:
            return jsonify({'error': '재무제표 데이터를 가져올 수 없습니다'}), 404
        
        # 데이터 파싱 (종합분석과 동일한 방식)
        parsed_data = dart_client.parse_financial_data(financial_data)
        if not parsed_data:
            return jsonify({'error': '재무제표 데이터 파싱 실패'}), 500
        
        # 수익성 스파이더 차트 생성
        spider_fig = analyzer.create_profitability_spider_chart(parsed_data, year)
        
        if not spider_fig:
            return jsonify({'error': '수익성 분석 데이터를 생성할 수 없습니다'}), 400
        
        # Plotly JSON 변환
        if PlotlyJSONEncoder:
            spider_json = json.dumps(spider_fig, cls=PlotlyJSONEncoder)
        else:
            spider_json = pio.to_json(spider_fig)
        
        return jsonify({
            'spider_chart': spider_json,
            'year': year
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/company/<corp_code>')
def company_detail(corp_code):
    """회사 상세 페이지"""
    if not db:
        return render_template('error.html', error='데이터베이스를 사용할 수 없습니다')
    
    try:
        company = db.get_company_by_code(corp_code)
        if not company:
            return render_template('error.html', error='회사를 찾을 수 없습니다')
        
        return render_template('company_detail.html', company=company)
        
    except Exception as e:
        return render_template('error.html', error=str(e))

def create_summary_table(bs_data, is_data):
    """주요 재무지표 요약 테이블 생성"""
    summary = {}
    
    try:
        if bs_data:
            # 재무상태표 주요 항목
            summary['balance_sheet'] = {
                '자산총계': {
                    'current': float(bs_data.get('자산총계', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(bs_data.get('자산총계', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                },
                '부채총계': {
                    'current': float(bs_data.get('부채총계', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(bs_data.get('부채총계', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                },
                '자본총계': {
                    'current': float(bs_data.get('자본총계', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(bs_data.get('자본총계', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                }
            }
        
        if is_data:
            # 손익계산서 주요 항목
            summary['income_statement'] = {
                '매출액': {
                    'current': float(is_data.get('매출액', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(is_data.get('매출액', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                },
                '영업이익': {
                    'current': float(is_data.get('영업이익', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(is_data.get('영업이익', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                },
                '당기순이익': {
                    'current': float(is_data.get('당기순이익', {}).get('thstrm_amount', '0').replace(',', '') or '0'),
                    'previous': float(is_data.get('당기순이익', {}).get('frmtrm_amount', '0').replace(',', '') or '0')
                }
            }
    except (ValueError, AttributeError):
        pass
    
    return summary

def create_financial_chart(multi_year_data, chart_type='revenue', client=None):
    """
    재무제표 차트 데이터 생성
    
    Args:
        multi_year_data (dict): 연도별 재무제표 데이터
        chart_type (str): 차트 타입
        client: OpenDartClient 인스턴스
        
    Returns:
        dict: Plotly 차트 JSON 데이터
    """
    years = []
    values = []
    
    # 차트 타입별 계정명 매핑
    account_mapping = {
        'revenue': '매출액',
        'profit': '당기순이익',
        'assets': '자산총계',
        'equity': '자본총계',
        'debt': '부채총계'
    }
    
    target_account = account_mapping.get(chart_type, '매출액')
    
    for year, data in multi_year_data.items():
        if data and data.get('list'):
            parsed = client.parse_financial_data(data) if client else None
            if parsed and parsed.get('financial_statements'):
                # 연결재무제표 우선, 없으면 개별재무제표
                fs_data = None
                if chart_type in ['revenue', 'profit']:
                    # 손익계산서
                    fs_data = (parsed['financial_statements']['IS'].get('CFS') or 
                              parsed['financial_statements']['IS'].get('OFS'))
                else:
                    # 재무상태표
                    fs_data = (parsed['financial_statements']['BS'].get('CFS') or 
                              parsed['financial_statements']['BS'].get('OFS'))
                
                if fs_data and target_account in fs_data:
                    amount_str = fs_data[target_account]['thstrm_amount']
                    try:
                        # 금액 문자열을 숫자로 변환 (쉼표 제거)
                        amount = float(amount_str.replace(',', '')) if amount_str else 0
                        years.append(int(year))
                        values.append(amount)
                    except ValueError:
                        continue
    
    # 파스텔 컬러 매핑
    pastel_colors = {
        'revenue': '#87CEEB',      # 스카이블루
        'profit': '#98FB98',       # 페일그린
        'assets': '#A8E6CF',       # 연한 초록
        'equity': '#FD9AB8',       # 연한 핑크
        'debt': '#FFD3A5'          # 연한 오렌지
    }
    
    color = pastel_colors.get(chart_type, '#87CEEB')
    
    # 차트 생성
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years,
        y=values,
        mode='lines+markers',
        name=target_account,
        line=dict(width=4, color=color),
        marker=dict(size=10, color=color, line=dict(width=2, color='white')),
        text=[format_currency(v) for v in values],
        textposition='top center',
        textfont=dict(size=12, color='black', family='Arial Black'),
        customdata=[format_currency(v) for v in values],
        hovertemplate='<b>%{x}년</b><br>%{fullData.name}: %{customdata}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text=f'{target_account} 추이',
            font=dict(size=18, color='black', family='Arial Black'),
            x=0.5
        ),
        xaxis_title=dict(
            text='연도',
            font=dict(size=14, color='black', family='Arial Black')
        ),
        yaxis_title=dict(
            text=f'{target_account} (원)',
            font=dict(size=14, color='black', family='Arial Black')
        ),
        hovermode='x unified',
        template='plotly_white',
        font=dict(size=12, color='black'),
        paper_bgcolor='white',
        plot_bgcolor='white',
        showlegend=True,
        legend=dict(
            font=dict(size=12, color='black', family='Arial Black')
        )
    )
    
    # JSON으로 변환
    if PlotlyJSONEncoder:
        graphJSON = json.dumps(fig, cls=PlotlyJSONEncoder)
    else:
        graphJSON = pio.to_json(fig)
    
    return {
        'chart': graphJSON,
        'data': {
            'years': years,
            'values': values,
            'account_name': target_account
        }
    }

@app.route('/api/stats')
def get_stats():
    """데이터베이스 통계 API"""
    if not db:
        return jsonify({'error': '데이터베이스를 사용할 수 없습니다'}), 500
    
    try:
        stats = db.get_database_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/gemini_analysis/<corp_code>')
def get_gemini_analysis(corp_code):
    """Gemini AI를 사용한 재무제표 분석 API"""
    if not gemini_analyzer or not dart_client:
        return jsonify({'error': 'AI 분석기를 사용할 수 없습니다'}), 500
    
    year = request.args.get('year', str(datetime.now().year - 1))
    reprt_code = request.args.get('reprt_code', '11011')
    
    try:
        # 회사 정보 조회
        company = db.get_company_by_code(corp_code) if db else None
        company_name = company.get('corp_name', '알 수 없는 회사') if company else '알 수 없는 회사'
        
        # 재무제표 데이터 조회
        financial_data = dart_client.get_financial_statement(corp_code, year, reprt_code)
        
        if not financial_data:
            return jsonify({'error': '재무제표 데이터를 가져올 수 없습니다'}), 404
        
        # 데이터 파싱
        parsed_data = dart_client.parse_financial_data(financial_data)
        
        # Gemini AI 분석
        analysis_result = gemini_analyzer.analyze_financial_statement(
            parsed_data, company_name, year
        )
        
        # 투자 조언도 함께 제공
        advice_result = gemini_analyzer.get_financial_advice(
            parsed_data, company_name, year
        )
        
        return jsonify({
            'analysis': analysis_result,
            'advice': advice_result
        })
        
    except Exception as e:
        return jsonify({'error': f'AI 분석 중 오류가 발생했습니다: {str(e)}'}), 500

if __name__ == '__main__':
    # 개발 서버 실행
    print("🚀 재무제표 시각화 웹 애플리케이션 시작")
    print("📱 브라우저에서 http://127.0.0.1:5000 접속")
    app.run(debug=True, host='127.0.0.1', port=5000)

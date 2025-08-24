import os
import google.generativeai as genai
from config import Config

class GeminiAnalyzer:
    def __init__(self):
        self.api_key = Config.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def _extract_amount(self, data_dict, *possible_names):
        """
        여러 가능한 계정명으로 금액을 추출하는 헬퍼 메서드
        
        Args:
            data_dict (dict): 계정 데이터 딕셔너리
            *possible_names: 가능한 계정명들
            
        Returns:
            float: 추출된 금액 (없으면 0)
        """
        for name in possible_names:
            if name in data_dict:
                account_data = data_dict[name]
                if isinstance(account_data, dict) and 'thstrm_amount' in account_data:
                    amount_str = account_data['thstrm_amount']
                    try:
                        # 문자열을 숫자로 변환 (쉼표 제거)
                        amount_str = str(amount_str).replace(',', '')
                        return float(amount_str) if amount_str else 0
                    except (ValueError, TypeError):
                        return 0
                elif isinstance(account_data, (int, float)):
                    return float(account_data)
        return 0
        
    def analyze_financial_statement(self, financial_data, company_name, year):
        """
        재무제표 데이터를 분석하고 쉽게 설명하는 프롬프트를 생성합니다.
        """
        try:
            # 재무제표 데이터 구조 파싱
            balance_sheet = {}
            income_statement = {}
            
            # financial_data 구조 확인 및 데이터 추출
            if 'financial_statements' in financial_data:
                # 새로운 구조 (parse_financial_data 결과)
                bs_data = financial_data['financial_statements'].get('BS', {})
                is_data = financial_data['financial_statements'].get('IS', {})
                
                # 개별재무제표에서 주요 계정 추출
                if 'OFS' in bs_data:
                    balance_sheet = bs_data['OFS']
                if 'OFS' in is_data:
                    income_statement = is_data['OFS']
            else:
                # 기존 구조 (직접 데이터)
                balance_sheet = financial_data.get('재무상태표', {})
                income_statement = financial_data.get('손익계산서', {})
            
            # 주요 지표 추출 (계정명으로 검색)
            total_assets = self._extract_amount(balance_sheet, '자산총계', '자산 총계', '자산')
            total_liabilities = self._extract_amount(balance_sheet, '부채총계', '부채 총계', '부채')
            total_equity = self._extract_amount(balance_sheet, '자본총계', '자본 총계', '자본')
            current_assets = self._extract_amount(balance_sheet, '유동자산', '유동 자산')
            current_liabilities = self._extract_amount(balance_sheet, '유동부채', '유동 부채')
            revenue = self._extract_amount(income_statement, '매출액', '매출', '매출금')
            operating_profit = self._extract_amount(income_statement, '영업이익', '영업 손익')
            net_income = self._extract_amount(income_statement, '당기순이익', '당기 순손익', '순손익')
            
            # Gemini API에 보낼 프롬프트 생성
            prompt = f"""
            다음은 {company_name}의 {year}년 재무제표 주요 지표입니다:

            [재무상태표]
            - 총자산: {total_assets:,}원
            - 총부채: {total_liabilities:,}원  
            - 총자본: {total_equity:,}원
            - 유동자산: {current_assets:,}원
            - 유동부채: {current_liabilities:,}원

            [손익계산서]
            - 매출액: {revenue:,}원
            - 영업이익: {operating_profit:,}원
            - 당기순이익: {net_income:,}원

            위 재무제표를 일반인이 이해하기 쉽게 분석해주세요. 다음 내용을 포함해주세요:

            1. **전체적인 재무상태 요약** (2-3문장)
            2. **자산구조 분석** (유동자산 vs 비유동자산 비중)
            3. **부채상황 분석** (부채비율, 안정성)
            4. **수익성 분석** (매출대비 이익률)
            5. **투자자 관점에서의 평가** (장점과 주의점)
            6. **전년 대비 변화** (가능한 경우)
            7. **기업대출심사 관점의 점검사항**:
               - 대출 적격성 평가
               - 주요 위험요소
               - 상환능력 분석
               - 담보가치 평가

            한국어로 답변하고, 전문용어는 쉬운 말로 풀어서 설명해주세요.
            각 항목은 간단명료하게 작성해주세요.
            """
            
            # Gemini API 호출
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'analysis': response.text,
                'company_name': company_name,
                'year': year
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'company_name': company_name,
                'year': year
            }
    
    def get_financial_advice(self, financial_data, company_name, year):
        """
        재무제표를 바탕으로 투자/경영 관점의 조언과 기업대출심사 점검사항을 제공합니다.
        """
        try:
            # 재무제표 데이터 구조 파싱
            balance_sheet = {}
            income_statement = {}
            
            # financial_data 구조 확인 및 데이터 추출
            if 'financial_statements' in financial_data:
                # 새로운 구조 (parse_financial_data 결과)
                bs_data = financial_data['financial_statements'].get('BS', {})
                is_data = financial_data['financial_statements'].get('IS', {})
                
                # 개별재무제표에서 주요 계정 추출
                if 'OFS' in bs_data:
                    balance_sheet = bs_data['OFS']
                if 'OFS' in is_data:
                    income_statement = is_data['OFS']
            else:
                # 기존 구조 (직접 데이터)
                balance_sheet = financial_data.get('재무상태표', {})
                income_statement = financial_data.get('손익계산서', {})
            
            # 주요 지표 추출 (계정명으로 검색)
            total_assets = self._extract_amount(balance_sheet, '자산총계', '자산 총계', '자산')
            total_liabilities = self._extract_amount(balance_sheet, '부채총계', '부채 총계', '부채')
            total_equity = self._extract_amount(balance_sheet, '자본총계', '자본 총계', '자본')
            current_assets = self._extract_amount(balance_sheet, '유동자산', '유동 자산')
            current_liabilities = self._extract_amount(balance_sheet, '유동부채', '유동 부채')
            revenue = self._extract_amount(income_statement, '매출액', '매출', '매출금')
            operating_profit = self._extract_amount(income_statement, '영업이익', '영업 손익')
            
            # 주요 재무비율 계산
            if total_assets > 0:
                debt_ratio = (total_liabilities / total_assets) * 100
                equity_ratio = (total_equity / total_assets) * 100
            else:
                debt_ratio = 0
                equity_ratio = 0
                
            if current_liabilities > 0:
                current_ratio = current_assets / current_liabilities
            else:
                current_ratio = 0
                
            if revenue > 0:
                operating_margin = (operating_profit / revenue) * 100
            else:
                operating_margin = 0
            
            # 투자 조언 프롬프트
            investment_prompt = f"""
            {company_name}의 {year}년 재무제표를 바탕으로 투자자 관점에서 조언을 제공해주세요.

            [주요 재무비율]
            - 부채비율: {debt_ratio:.1f}%
            - 자본비율: {equity_ratio:.1f}%
            - 유동비율: {current_ratio:.2f}
            - 영업이익률: {operating_margin:.1f}%
            - 총자산: {total_assets:,}원
            - 총부채: {total_liabilities:,}원
            - 총자본: {total_equity:,}원

            다음 관점에서 투자 조언을 제공해주세요:

            1. **투자 적합성**: 이 회사에 투자하는 것이 적절한가요?
            2. **주요 장점**: 투자할 만한 긍정적 요소는?
            3. **위험요소**: 투자 시 주의해야 할 점은?
            4. **업계 경쟁력**: 경쟁사 대비 위치와 강점
            5. **성장 전망**: 향후 재무지표 개선 가능성
            6. **투자 전략**: 단기/장기 투자 관점에서의 제안

            한국어로 답변하고, 일반 투자자가 이해하기 쉽게 설명해주세요.
            마지막에 "투자 결론"을 2-3문장으로 요약해주세요.
            """
            
            # 기업대출심사 점검사항 프롬프트
            loan_review_prompt = f"""
            {company_name}의 {year}년 재무제표를 바탕으로 기업대출심사 관점에서 점검사항을 분석해주세요.

            [주요 재무비율]
            - 부채비율: {debt_ratio:.1f}%
            - 자본비율: {equity_ratio:.1f}%
            - 유동비율: {current_ratio:.2f}
            - 영업이익률: {operating_margin:.1f}%
            - 총자산: {total_assets:,}원
            - 총부채: {total_liabilities:,}원
            - 총자본: {total_equity:,}원

            다음 관점에서 기업대출심사 점검사항을 분석해주세요:

            1. **대출 적격성**: 이 회사는 대출을 받을 수 있는가?
            2. **상환능력**: 대출금 상환 능력은 충분한가?
            3. **주요 위험요소**: 대출심사 시 주의해야 할 점은?
            4. **담보가치**: 자산의 담보가치는 적절한가?
            5. **현금흐름**: 영업활동 현금흐름은 안정적인가?
            6. **대출한도 제안**: 적정 대출한도는 어느 정도인가?
            7. **대출 조건**: 대출 시 적용해야 할 특별 조건은?

            한국어로 답변하고, 은행원이 실제로 점검해야 할 사항들을 중심으로 설명해주세요.
            마지막에 "대출심사 결론"을 2-3문장으로 요약해주세요.
            """
            
            # 투자 조언 생성
            investment_response = self.model.generate_content(investment_prompt)
            
            # 기업대출심사 점검사항 생성
            loan_review_response = self.model.generate_content(loan_review_prompt)
            
            return {
                'success': True,
                'investment_advice': investment_response.text,
                'loan_review': loan_review_response.text,
                'company_name': company_name,
                'year': year
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'company_name': company_name,
                'year': year
            }

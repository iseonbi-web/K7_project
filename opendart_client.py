"""
OPENDART API 클라이언트
환경 변수에서 API 키를 로드하여 사용합니다.
"""

import requests
import zipfile
import xml.etree.ElementTree as ET
import os
import json
from datetime import datetime
from config import config

class OpenDartClient:
    """OPENDART API 클라이언트 클래스"""
    
    def __init__(self):
        """클라이언트 초기화"""
        self.api_key = config.get_api_key()
        self.base_url = config.get_base_url()
    
    def download_corp_code_zip(self, save_path="corp_codes.zip"):
        """
        전체 회사 고유번호 ZIP 파일 다운로드
        
        Args:
            save_path (str): 저장할 파일 경로
            
        Returns:
            bool: 다운로드 성공 여부
        """
        url = f"{self.base_url}/corpCode.xml"
        params = {
            'crtfc_key': self.api_key
        }
        
        try:
            print("회사코드 ZIP 파일을 다운로드하는 중...")
            response = requests.get(url, params=params, stream=True)
            response.raise_for_status()
            
            # ZIP 파일로 저장
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"다운로드 완료: {save_path}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"API 요청 중 오류 발생: {e}")
            return False
    
    def extract_and_parse_corp_codes(self, zip_path="corp_codes.zip", extract_to="corp_codes"):
        """
        ZIP 파일을 압축 해제하고 XML을 파싱하여 회사 정보 반환
        
        Args:
            zip_path (str): ZIP 파일 경로
            extract_to (str): 압축 해제할 디렉토리
            
        Returns:
            list: 회사 정보 리스트 [{'corp_code': '', 'corp_name': '', ...}, ...]
        """
        try:
            # 압축 해제 디렉토리 생성
            os.makedirs(extract_to, exist_ok=True)
            
            # ZIP 파일 압축 해제
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
                print(f"압축 해제 완료: {extract_to}")
            
            # XML 파일 찾기
            xml_files = [f for f in os.listdir(extract_to) if f.endswith('.xml')]
            if not xml_files:
                print("XML 파일을 찾을 수 없습니다.")
                return []
            
            xml_file = os.path.join(extract_to, xml_files[0])
            print(f"XML 파일 파싱 중: {xml_file}")
            
            # XML 파싱
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            corp_list = []
            for corp in root.findall('.//list'):
                corp_info = {
                    'corp_code': corp.find('corp_code').text if corp.find('corp_code') is not None else '',
                    'corp_name': corp.find('corp_name').text if corp.find('corp_name') is not None else '',
                    'corp_eng_name': corp.find('corp_eng_name').text if corp.find('corp_eng_name') is not None else '',
                    'stock_code': corp.find('stock_code').text if corp.find('stock_code') is not None else '',
                    'modify_date': corp.find('modify_date').text if corp.find('modify_date') is not None else ''
                }
                corp_list.append(corp_info)
            
            print(f"총 {len(corp_list)}개 회사 정보를 파싱했습니다.")
            return corp_list
            
        except Exception as e:
            print(f"파일 처리 중 오류 발생: {e}")
            return []
    
    def download_and_parse_corp_codes(self, save_zip="corp_codes.zip", extract_to="corp_codes"):
        """
        회사코드 ZIP 파일 다운로드 후 바로 파싱하여 반환
        
        Args:
            save_zip (str): 저장할 ZIP 파일 경로
            extract_to (str): 압축 해제할 디렉토리
            
        Returns:
            list: 회사 정보 리스트
        """
        # ZIP 파일 다운로드
        if self.download_corp_code_zip(save_zip):
            # 파싱하여 반환
            return self.extract_and_parse_corp_codes(save_zip, extract_to)
        else:
            return []
    
    def find_company_by_name(self, company_name, corp_list=None):
        """
        회사명으로 회사 정보 검색
        
        Args:
            company_name (str): 검색할 회사명
            corp_list (list): 회사 리스트 (None인 경우 새로 다운로드)
            
        Returns:
            list: 매칭되는 회사 정보 리스트
        """
        if corp_list is None:
            print("회사 데이터를 다운로드하는 중...")
            corp_list = self.download_and_parse_corp_codes()
        
        # 회사명으로 검색 (부분 매칭)
        matching_companies = []
        for corp in corp_list:
            if company_name.lower() in corp['corp_name'].lower():
                matching_companies.append(corp)
        
        return matching_companies
    
    def export_to_json(self, corp_list, output_file="corp_codes.json", pretty=True):
        """
        회사 데이터를 JSON 파일로 내보내기
        
        Args:
            corp_list (list): 회사 정보 리스트
            output_file (str): 출력할 JSON 파일 경로
            pretty (bool): JSON을 예쁘게 포맷팅할지 여부
            
        Returns:
            bool: 내보내기 성공 여부
        """
        try:
            # JSON 데이터 구조 생성
            json_data = {
                "metadata": {
                    "total_companies": len(corp_list),
                    "listed_companies": len([corp for corp in corp_list if corp['stock_code'].strip()]),
                    "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "source": "OPENDART API"
                },
                "companies": corp_list
            }
            
            # JSON 파일로 저장
            with open(output_file, 'w', encoding='utf-8') as f:
                if pretty:
                    json.dump(json_data, f, ensure_ascii=False, indent=2)
                else:
                    json.dump(json_data, f, ensure_ascii=False)
            
            print(f"✅ JSON 파일 내보내기 완료: {output_file}")
            print(f"📊 총 {len(corp_list):,}개 회사 데이터 저장됨")
            return True
            
        except Exception as e:
            print(f"❌ JSON 내보내기 중 오류 발생: {e}")
            return False
    
    def export_listed_companies_only(self, corp_list=None, output_file="listed_companies.json"):
        """
        상장회사만 필터링하여 JSON으로 내보내기
        
        Args:
            corp_list (list): 회사 정보 리스트 (None인 경우 새로 다운로드)
            output_file (str): 출력할 JSON 파일 경로
            
        Returns:
            bool: 내보내기 성공 여부
        """
        if corp_list is None:
            print("회사 데이터를 다운로드하는 중...")
            corp_list = self.download_and_parse_corp_codes()
        
        # 상장회사만 필터링 (종목코드가 있는 회사)
        listed_companies = [corp for corp in corp_list if corp['stock_code'].strip()]
        
        return self.export_to_json(listed_companies, output_file)
    
    def export_by_category(self, corp_list=None, output_dir="json_exports"):
        """
        카테고리별로 JSON 파일 분할 내보내기
        
        Args:
            corp_list (list): 회사 정보 리스트 (None인 경우 새로 다운로드)
            output_dir (str): 출력 디렉토리
            
        Returns:
            bool: 내보내기 성공 여부
        """
        if corp_list is None:
            print("회사 데이터를 다운로드하는 중...")
            corp_list = self.download_and_parse_corp_codes()
        
        try:
            # 출력 디렉토리 생성
            os.makedirs(output_dir, exist_ok=True)
            
            # 상장회사와 비상장회사 분리
            listed_companies = [corp for corp in corp_list if corp['stock_code'].strip()]
            unlisted_companies = [corp for corp in corp_list if not corp['stock_code'].strip()]
            
            # 각각 JSON으로 저장
            success1 = self.export_to_json(listed_companies, 
                                         os.path.join(output_dir, "listed_companies.json"))
            success2 = self.export_to_json(unlisted_companies, 
                                         os.path.join(output_dir, "unlisted_companies.json"))
            success3 = self.export_to_json(corp_list, 
                                         os.path.join(output_dir, "all_companies.json"))
            
            return success1 and success2 and success3
            
        except Exception as e:
            print(f"❌ 카테고리별 내보내기 중 오류 발생: {e}")
            return False
    
    def get_company_info(self, corp_code):
        """
        회사 개요 조회
        
        Args:
            corp_code (str): 고유번호
            
        Returns:
            dict: 회사 정보
        """
        url = f"{self.base_url}/company.json"
        params = {
            'crtfc_key': self.api_key,
            'corp_code': corp_code
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API 요청 중 오류 발생: {e}")
            return None
    
    def get_financial_statement(self, corp_code, bsns_year, reprt_code='11011'):
        """
        단일회사 주요계정 재무제표 조회
        
        Args:
            corp_code (str): 고유번호 (8자리)
            bsns_year (str): 사업연도 (4자리, 2015년 이후)
            reprt_code (str): 보고서 코드
                - 11011: 사업보고서
                - 11012: 반기보고서  
                - 11013: 1분기보고서
                - 11014: 3분기보고서
            
        Returns:
            dict: 재무제표 정보 또는 None
        """
        url = f"{self.base_url}/fnlttSinglAcnt.json"
        params = {
            'crtfc_key': self.api_key,
            'corp_code': corp_code,
            'bsns_year': bsns_year,
            'reprt_code': reprt_code
        }
        
        try:
            print(f"📊 재무제표 조회 중... (회사코드: {corp_code}, 연도: {bsns_year})")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # 응답 상태 확인
            status = data.get('status')
            message = data.get('message')
            
            if status == '000':
                print(f"✅ 재무제표 조회 성공")
                return data
            else:
                print(f"❌ API 오류 (코드: {status}): {message}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ API 요청 중 오류 발생: {e}")
            return None
    
    def get_financial_statements_multi_year(self, corp_code, start_year, end_year, reprt_code='11011'):
        """
        여러 연도의 재무제표를 한번에 조회
        
        Args:
            corp_code (str): 고유번호
            start_year (int): 시작 연도
            end_year (int): 종료 연도
            reprt_code (str): 보고서 코드
            
        Returns:
            dict: 연도별 재무제표 데이터
        """
        results = {}
        
        for year in range(start_year, end_year + 1):
            year_str = str(year)
            print(f"📊 {year}년 재무제표 조회 중...")
            
            data = self.get_financial_statement(corp_code, year_str, reprt_code)
            if data and data.get('list'):
                results[year_str] = data
            else:
                print(f"⚠️ {year}년 데이터 없음")
                results[year_str] = None
        
        return results
    
    def parse_financial_data(self, financial_data):
        """
        재무제표 데이터를 파싱하여 시각화하기 쉬운 형태로 변환
        
        Args:
            financial_data (dict): API에서 받은 재무제표 데이터
            
        Returns:
            dict: 파싱된 재무제표 데이터
        """
        if not financial_data or not financial_data.get('list'):
            return None
        
        parsed_data = {
            'company_info': {},
            'financial_statements': {
                'BS': {},  # 재무상태표
                'IS': {}   # 손익계산서
            },
            'metadata': {}
        }
        
        # 첫 번째 항목에서 회사 정보 추출
        first_item = financial_data['list'][0]
        parsed_data['company_info'] = {
            'corp_name': first_item.get('corp_name', ''),
            'bsns_year': first_item.get('bsns_year', ''),
            'stock_code': first_item.get('stock_code', ''),
            'reprt_code': first_item.get('reprt_code', '')
        }
        
        # 재무제표 데이터 분류
        for item in financial_data['list']:
            sj_div = item.get('sj_div')  # BS: 재무상태표, IS: 손익계산서
            account_nm = item.get('account_nm')  # 계정명
            fs_div = item.get('fs_div')  # OFS: 개별, CFS: 연결
            
            if sj_div in ['BS', 'IS']:
                if fs_div not in parsed_data['financial_statements'][sj_div]:
                    parsed_data['financial_statements'][sj_div][fs_div] = {}
                
                parsed_data['financial_statements'][sj_div][fs_div][account_nm] = {
                    'thstrm_amount': item.get('thstrm_amount', '0'),  # 당기금액
                    'frmtrm_amount': item.get('frmtrm_amount', '0'),  # 전기금액
                    'bfefrmtrm_amount': item.get('bfefrmtrm_amount', '0'),  # 전전기금액
                    'thstrm_nm': item.get('thstrm_nm', ''),  # 당기명
                    'frmtrm_nm': item.get('frmtrm_nm', ''),  # 전기명
                    'currency': item.get('currency', ''),  # 통화단위
                    'ord': item.get('ord', 0)  # 정렬순서
                }
        
        return parsed_data

# 사용 예시
if __name__ == "__main__":
    try:
        # 클라이언트 생성
        client = OpenDartClient()
        print("OPENDART API 클라이언트가 성공적으로 초기화되었습니다.")
        print(f"API 키: {client.api_key[:10]}...")  # 보안을 위해 일부만 표시
        
        # 예시 1: 회사코드 ZIP 파일 다운로드
        print("\n=== 회사코드 다운로드 예시 ===")
        success = client.download_corp_code_zip("corp_codes.zip")
        if success:
            print("회사코드 ZIP 파일 다운로드 성공!")
        
        # 예시 2: ZIP 파일 압축 해제 및 파싱
        print("\n=== 회사코드 파싱 예시 ===")
        corp_list = client.extract_and_parse_corp_codes("corp_codes.zip")
        if corp_list:
            print(f"처음 5개 회사 정보:")
            for i, corp in enumerate(corp_list[:5]):
                print(f"{i+1}. {corp['corp_name']} ({corp['corp_code']}) - {corp['stock_code']}")
        
        # 예시 3: 회사명으로 검색
        print("\n=== 회사 검색 예시 ===")
        search_results = client.find_company_by_name("삼성", corp_list)
        print(f"'삼성' 검색 결과 ({len(search_results)}개):")
        for corp in search_results[:3]:  # 처음 3개만 표시
            print(f"- {corp['corp_name']} ({corp['corp_code']}) - {corp['stock_code']}")
        
        # 예시 4: 회사 정보 조회 (삼성전자)
        if search_results:
            samsung_corp = next((corp for corp in search_results if '삼성전자' in corp['corp_name']), None)
            if samsung_corp:
                print(f"\n=== {samsung_corp['corp_name']} 상세 정보 ===")
                corp_info = client.get_company_info(samsung_corp['corp_code'])
                if corp_info:
                    print(f"회사 정보: {corp_info}")
        
    except ValueError as e:
        print(f"설정 오류: {e}")
        print("실제 OPENDART API 키를 .env 파일에 설정해주세요.")
    except Exception as e:
        print(f"오류 발생: {e}")

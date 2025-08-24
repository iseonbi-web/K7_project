#!/usr/bin/env python3
"""
회사 데이터베이스 검색 및 관리 클래스
"""

import sqlite3
import os
from typing import List, Dict, Optional

class CompanyDatabase:
    """회사 데이터베이스 관리 클래스"""
    
    def __init__(self, db_file="companies.db"):
        """
        데이터베이스 초기화
        
        Args:
            db_file (str): 데이터베이스 파일 경로
        """
        self.db_file = db_file
        if not os.path.exists(db_file):
            raise FileNotFoundError(f"데이터베이스 파일을 찾을 수 없습니다: {db_file}")
    
    def get_connection(self):
        """데이터베이스 연결 반환"""
        return sqlite3.connect(self.db_file)
    
    def search_companies(self, query: str, limit: int = 20, listed_only: bool = False, search_option: str = 'all') -> List[Dict]:
        """
        회사명으로 회사 검색
        
        Args:
            query (str): 검색어
            limit (int): 최대 결과 수
            listed_only (bool): 상장회사만 검색할지 여부 (하위 호환성용)
            search_option (str): 검색 옵션 ('all', 'listed_only', 'unlisted_only')
            
        Returns:
            List[Dict]: 검색 결과 리스트
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # SQL 쿼리 구성
        base_query = '''
            SELECT corp_code, corp_name, corp_eng_name, stock_code, modify_date, is_listed
            FROM companies 
            WHERE corp_name LIKE ?
        '''
        
        # 검색 옵션에 따른 필터링
        if search_option == 'listed_only' or listed_only:
            base_query += ' AND is_listed = 1'
        elif search_option == 'unlisted_only':
            base_query += ' AND is_listed = 0'
        # search_option == 'all'인 경우 추가 조건 없음
        
        base_query += ' ORDER BY is_listed DESC, corp_name LIMIT ?'
        
        # 검색 실행
        search_term = f'%{query}%'
        cursor.execute(base_query, (search_term, limit))
        results = cursor.fetchall()
        
        # 결과를 딕셔너리 리스트로 변환
        companies = []
        for row in results:
            companies.append({
                'corp_code': row[0],
                'corp_name': row[1],
                'corp_eng_name': row[2],
                'stock_code': row[3],
                'modify_date': row[4],
                'is_listed': bool(row[5])
            })
        
        conn.close()
        return companies
    
    def get_company_by_code(self, corp_code: str) -> Optional[Dict]:
        """
        회사코드로 회사 정보 조회
        
        Args:
            corp_code (str): 회사 고유번호
            
        Returns:
            Dict: 회사 정보 또는 None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT corp_code, corp_name, corp_eng_name, stock_code, modify_date, is_listed
            FROM companies 
            WHERE corp_code = ?
        ''', (corp_code,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'corp_code': result[0],
                'corp_name': result[1],
                'corp_eng_name': result[2],
                'stock_code': result[3],
                'modify_date': result[4],
                'is_listed': bool(result[5])
            }
        return None
    
    def get_listed_companies(self, limit: int = 100) -> List[Dict]:
        """
        상장회사 목록 조회
        
        Args:
            limit (int): 최대 결과 수
            
        Returns:
            List[Dict]: 상장회사 리스트
        """
        return self.search_companies('', limit=limit, listed_only=True)
    
    def get_database_stats(self) -> Dict:
        """
        데이터베이스 통계 정보 조회
        
        Returns:
            Dict: 통계 정보
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 전체 회사 수
        cursor.execute('SELECT COUNT(*) FROM companies')
        total_companies = cursor.fetchone()[0]
        
        # 상장회사 수
        cursor.execute('SELECT COUNT(*) FROM companies WHERE is_listed = 1')
        listed_companies = cursor.fetchone()[0]
        
        # 메타데이터 조회
        cursor.execute('SELECT key, value FROM metadata')
        metadata = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'total_companies': total_companies,
            'listed_companies': listed_companies,
            'unlisted_companies': total_companies - listed_companies,
            'metadata': metadata
        }

# 테스트 함수
def test_database():
    """데이터베이스 테스트"""
    try:
        db = CompanyDatabase()
        
        print("🔍 데이터베이스 테스트 시작")
        
        # 통계 정보
        stats = db.get_database_stats()
        print(f"📊 통계: 전체 {stats['total_companies']:,}개, 상장 {stats['listed_companies']:,}개")
        
        # 삼성 검색
        samsung_companies = db.search_companies('삼성', limit=5)
        print(f"\n🔍 '삼성' 검색 결과 ({len(samsung_companies)}개):")
        for company in samsung_companies:
            status = "상장" if company['is_listed'] else "비상장"
            print(f"  - {company['corp_name']} ({company['corp_code']}) [{company['stock_code']}] {status}")
        
        # 특정 회사코드 조회
        if samsung_companies:
            corp_code = samsung_companies[0]['corp_code']
            company = db.get_company_by_code(corp_code)
            print(f"\n📋 회사코드 {corp_code} 조회:")
            print(f"  회사명: {company['corp_name']}")
            print(f"  영문명: {company['corp_eng_name']}")
            print(f"  종목코드: {company['stock_code']}")
        
        print("\n✅ 데이터베이스 테스트 완료!")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")

if __name__ == "__main__":
    test_database()


#!/usr/bin/env python3
"""
corp_codes.json을 SQLite 데이터베이스로 변환하는 스크립트
"""

import sqlite3
import json
import os
from datetime import datetime

def create_corp_database(json_file="corp_codes.json", db_file="companies.db"):
    """
    JSON 파일을 SQLite 데이터베이스로 변환
    
    Args:
        json_file (str): 입력 JSON 파일 경로
        db_file (str): 출력 데이터베이스 파일 경로
    """
    
    if not os.path.exists(json_file):
        print(f"❌ {json_file} 파일을 찾을 수 없습니다.")
        return False
    
    try:
        # JSON 데이터 로드
        print(f"📖 {json_file} 파일을 읽는 중...")
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        companies = data.get('companies', [])
        metadata = data.get('metadata', {})
        
        print(f"📊 총 {len(companies):,}개 회사 데이터 로드됨")
        
        # SQLite 데이터베이스 연결
        print(f"🗄️ {db_file} 데이터베이스 생성 중...")
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # 기존 테이블 삭제 (있다면)
        cursor.execute('DROP TABLE IF EXISTS companies')
        cursor.execute('DROP TABLE IF EXISTS metadata')
        
        # companies 테이블 생성
        cursor.execute('''
            CREATE TABLE companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                corp_code TEXT NOT NULL UNIQUE,
                corp_name TEXT NOT NULL,
                corp_eng_name TEXT,
                stock_code TEXT,
                modify_date TEXT,
                is_listed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # metadata 테이블 생성
        cursor.execute('''
            CREATE TABLE metadata (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 인덱스 생성 (검색 성능 향상)
        cursor.execute('CREATE INDEX idx_corp_name ON companies(corp_name)')
        cursor.execute('CREATE INDEX idx_corp_code ON companies(corp_code)')
        cursor.execute('CREATE INDEX idx_stock_code ON companies(stock_code)')
        cursor.execute('CREATE INDEX idx_is_listed ON companies(is_listed)')
        
        print("📋 테이블 및 인덱스 생성 완료")
        
        # 회사 데이터 삽입
        print("💾 회사 데이터 삽입 중...")
        insert_count = 0
        
        for company in companies:
            corp_code = company.get('corp_code', '')
            corp_name = company.get('corp_name', '')
            corp_eng_name = company.get('corp_eng_name', '')
            stock_code = company.get('stock_code', '').strip()
            modify_date = company.get('modify_date', '')
            is_listed = 1 if stock_code else 0
            
            cursor.execute('''
                INSERT OR REPLACE INTO companies 
                (corp_code, corp_name, corp_eng_name, stock_code, modify_date, is_listed)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (corp_code, corp_name, corp_eng_name, stock_code, modify_date, is_listed))
            
            insert_count += 1
            
            # 진행 상황 표시
            if insert_count % 10000 == 0:
                print(f"  📈 {insert_count:,}개 처리됨...")
        
        # 메타데이터 삽입
        cursor.execute('INSERT OR REPLACE INTO metadata VALUES (?, ?, ?)', 
                      ('total_companies', str(len(companies)), datetime.now().isoformat()))
        cursor.execute('INSERT OR REPLACE INTO metadata VALUES (?, ?, ?)', 
                      ('listed_companies', str(len([c for c in companies if c.get('stock_code', '').strip()])), datetime.now().isoformat()))
        cursor.execute('INSERT OR REPLACE INTO metadata VALUES (?, ?, ?)', 
                      ('source', metadata.get('source', 'OPENDART API'), datetime.now().isoformat()))
        cursor.execute('INSERT OR REPLACE INTO metadata VALUES (?, ?, ?)', 
                      ('export_date', metadata.get('export_date', ''), datetime.now().isoformat()))
        
        # 변경사항 저장
        conn.commit()
        
        # 통계 정보 조회
        cursor.execute('SELECT COUNT(*) FROM companies')
        total_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM companies WHERE is_listed = 1')
        listed_count = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"✅ 데이터베이스 생성 완료!")
        print(f"📊 총 회사 수: {total_count:,}개")
        print(f"📈 상장회사: {listed_count:,}개")
        print(f"📁 데이터베이스 파일: {db_file}")
        
        # 파일 크기 표시
        db_size_mb = os.path.getsize(db_file) / (1024 * 1024)
        print(f"💾 파일 크기: {db_size_mb:.2f} MB")
        
        return True
        
    except Exception as e:
        print(f"❌ 데이터베이스 생성 중 오류 발생: {e}")
        return False

def test_database(db_file="companies.db"):
    """
    생성된 데이터베이스 테스트
    """
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        print("\n🔍 데이터베이스 테스트:")
        
        # 삼성 관련 회사 검색
        cursor.execute('''
            SELECT corp_code, corp_name, stock_code, is_listed 
            FROM companies 
            WHERE corp_name LIKE '%삼성%' 
            ORDER BY is_listed DESC, corp_name
            LIMIT 10
        ''')
        
        results = cursor.fetchall()
        print("📋 '삼성' 검색 결과:")
        for corp_code, corp_name, stock_code, is_listed in results:
            status = "상장" if is_listed else "비상장"
            print(f"  - {corp_name} ({corp_code}) [{stock_code}] {status}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 데이터베이스 테스트 중 오류 발생: {e}")

def main():
    """메인 함수"""
    print("🚀 회사코드 데이터베이스 생성 도구")
    print("=" * 50)
    
    # 데이터베이스 생성
    success = create_corp_database()
    
    if success:
        # 데이터베이스 테스트
        test_database()
        print("\n✅ 데이터베이스가 성공적으로 생성되었습니다!")
        print("💡 이제 웹 애플리케이션에서 빠른 회사 검색이 가능합니다.")
    else:
        print("\n❌ 데이터베이스 생성에 실패했습니다.")

if __name__ == "__main__":
    main()


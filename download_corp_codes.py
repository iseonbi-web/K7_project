#!/usr/bin/env python3
"""
OPENDART 회사코드 다운로드 및 검색 스크립트
"""

import sys
from opendart_client import OpenDartClient

def main():
    """메인 함수"""
    try:
        # 클라이언트 생성
        print("OPENDART API 클라이언트 초기화 중...")
        client = OpenDartClient()
        print(f"✅ API 키 확인됨: {client.api_key[:10]}...")
        
        # 회사코드 ZIP 파일 다운로드 및 파싱
        print("\n📥 회사코드 데이터 다운로드 중...")
        corp_list = client.download_and_parse_corp_codes()
        
        if not corp_list:
            print("❌ 회사코드 데이터를 가져올 수 없습니다.")
            return
        
        print(f"✅ 총 {len(corp_list):,}개 회사 정보를 다운로드했습니다.")
        
        # 상장회사만 필터링
        listed_companies = [corp for corp in corp_list if corp['stock_code'].strip()]
        print(f"📊 상장회사: {len(listed_companies):,}개")
        
        # 처음 10개 회사 정보 출력
        print(f"\n📋 처음 10개 회사 정보:")
        print("-" * 80)
        print(f"{'순번':<4} {'회사명':<20} {'고유번호':<10} {'종목코드':<8} {'수정일자'}")
        print("-" * 80)
        
        for i, corp in enumerate(corp_list[:10], 1):
            print(f"{i:<4} {corp['corp_name']:<20} {corp['corp_code']:<10} {corp['stock_code']:<8} {corp['modify_date']}")
        
        # 인터랙티브 검색
        print(f"\n🔍 회사 검색 (종료하려면 'quit' 입력)")
        while True:
            try:
                search_term = input("\n검색할 회사명을 입력하세요: ").strip()
                
                if search_term.lower() in ['quit', 'exit', '종료']:
                    print("👋 프로그램을 종료합니다.")
                    break
                
                if not search_term:
                    continue
                
                # 검색 실행
                results = client.find_company_by_name(search_term, corp_list)
                
                if not results:
                    print(f"❌ '{search_term}'에 대한 검색 결과가 없습니다.")
                    continue
                
                print(f"\n📊 '{search_term}' 검색 결과 ({len(results)}개):")
                print("-" * 80)
                print(f"{'순번':<4} {'회사명':<25} {'고유번호':<10} {'종목코드':<8} {'수정일자'}")
                print("-" * 80)
                
                for i, corp in enumerate(results[:20], 1):  # 최대 20개까지만 표시
                    print(f"{i:<4} {corp['corp_name']:<25} {corp['corp_code']:<10} {corp['stock_code']:<8} {corp['modify_date']}")
                
                if len(results) > 20:
                    print(f"... 외 {len(results) - 20}개 더 있음")
                
            except KeyboardInterrupt:
                print(f"\n\n👋 프로그램을 종료합니다.")
                break
            except Exception as e:
                print(f"❌ 검색 중 오류 발생: {e}")
        
    except ValueError as e:
        print(f"❌ 설정 오류: {e}")
        print("💡 .env 파일에 실제 OPENDART API 키를 설정해주세요.")
        print("   1. OPENDART 홈페이지(https://opendart.fss.or.kr/)에서 API 키 발급")
        print("   2. .env 파일의 OPENDART_API_KEY 값을 실제 키로 변경")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 예상치 못한 오류 발생: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()


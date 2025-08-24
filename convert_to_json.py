#!/usr/bin/env python3
"""
OPENDART 회사코드 데이터를 JSON으로 변환하는 스크립트
"""

import sys
import os
from opendart_client import OpenDartClient

def main():
    """메인 함수"""
    try:
        # 클라이언트 생성
        print("🔄 OPENDART API 클라이언트 초기화 중...")
        client = OpenDartClient()
        
        # 기존에 다운로드된 데이터가 있는지 확인
        if os.path.exists("corp_codes.zip") and os.path.exists("corp_codes/CORPCODE.xml"):
            print("✅ 기존 회사코드 데이터 발견!")
            corp_list = client.extract_and_parse_corp_codes("corp_codes.zip")
        else:
            print("📥 회사코드 데이터를 새로 다운로드합니다...")
            corp_list = client.download_and_parse_corp_codes()
        
        if not corp_list:
            print("❌ 회사코드 데이터를 가져올 수 없습니다.")
            return
        
        print(f"📊 총 {len(corp_list):,}개 회사 데이터 로드됨")
        
        # 사용자에게 변환 옵션 제공
        print("\n🔧 JSON 변환 옵션을 선택하세요:")
        print("1. 전체 회사 데이터 → corp_codes.json")
        print("2. 상장회사만 → listed_companies.json")
        print("3. 카테고리별 분할 → json_exports/ 폴더")
        print("4. 모든 옵션 실행")
        print("5. 종료")
        
        while True:
            try:
                choice = input("\n선택 (1-5): ").strip()
                
                if choice == '1':
                    print("\n📤 전체 회사 데이터를 JSON으로 변환 중...")
                    success = client.export_to_json(corp_list, "corp_codes.json")
                    if success:
                        print("✅ corp_codes.json 파일이 생성되었습니다!")
                    break
                    
                elif choice == '2':
                    print("\n📤 상장회사 데이터를 JSON으로 변환 중...")
                    success = client.export_listed_companies_only(corp_list, "listed_companies.json")
                    if success:
                        print("✅ listed_companies.json 파일이 생성되었습니다!")
                    break
                    
                elif choice == '3':
                    print("\n📤 카테고리별로 JSON 파일을 생성 중...")
                    success = client.export_by_category(corp_list, "json_exports")
                    if success:
                        print("✅ json_exports/ 폴더에 파일들이 생성되었습니다!")
                        print("  - all_companies.json (전체)")
                        print("  - listed_companies.json (상장회사)")
                        print("  - unlisted_companies.json (비상장회사)")
                    break
                    
                elif choice == '4':
                    print("\n📤 모든 JSON 파일을 생성 중...")
                    
                    # 전체 데이터
                    success1 = client.export_to_json(corp_list, "corp_codes.json")
                    
                    # 상장회사만
                    success2 = client.export_listed_companies_only(corp_list, "listed_companies.json")
                    
                    # 카테고리별
                    success3 = client.export_by_category(corp_list, "json_exports")
                    
                    if success1 and success2 and success3:
                        print("\n✅ 모든 JSON 파일이 성공적으로 생성되었습니다!")
                        print("📁 생성된 파일들:")
                        print("  - corp_codes.json (전체 데이터)")
                        print("  - listed_companies.json (상장회사)")
                        print("  - json_exports/all_companies.json")
                        print("  - json_exports/listed_companies.json")
                        print("  - json_exports/unlisted_companies.json")
                    break
                    
                elif choice == '5':
                    print("👋 프로그램을 종료합니다.")
                    break
                    
                else:
                    print("❌ 잘못된 선택입니다. 1-5 중에서 선택해주세요.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 프로그램을 종료합니다.")
                break
            except Exception as e:
                print(f"❌ 입력 처리 중 오류 발생: {e}")
        
        # 생성된 파일들의 크기 정보 표시
        print("\n📋 생성된 파일 정보:")
        json_files = ["corp_codes.json", "listed_companies.json"]
        json_dir_files = ["json_exports/all_companies.json", "json_exports/listed_companies.json", "json_exports/unlisted_companies.json"]
        
        for file_path in json_files + json_dir_files:
            if os.path.exists(file_path):
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                print(f"  📄 {file_path}: {size_mb:.2f} MB")
        
    except ValueError as e:
        print(f"❌ 설정 오류: {e}")
        print("💡 config.env 파일에 실제 OPENDART API 키가 설정되어 있는지 확인해주세요.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 예상치 못한 오류 발생: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()


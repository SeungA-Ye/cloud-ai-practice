# 클라우드에 내 작업 공간 만들고 AI 붙여 보기

AWS 서울 리전(ap-northeast-2)에 시험용 서버 한 대를 만들고, 웹 서버 응답과 AI API 호출을 확인한 뒤, 만든 자원을 모두 정리한 기록입니다.

| 파일 | 내용 |
|---|---|
| [docs/run-log.md](docs/run-log.md) | IAM 사용자 확인, 인스턴스 접속, 웹 서버 응답, AI API 호출 기록 |
| [docs/cleanup-checklist.md](docs/cleanup-checklist.md) | 자원 목록, 정리 후 조회 결과, CloudTrail 이벤트, 과금 설명 |
| [docs/troubleshooting.md](docs/troubleshooting.md) | 오류 메시지 원문과 조치 |
| [call_once.py](call_once.py) | AI API를 한 번 호출하는 파이썬 코드 (표준 라이브러리만 사용) |

- 모든 출력은 직접 실행해 얻은 원문을 코드 블록에 붙였습니다.
- API 키, 비밀번호, 키 파일은 이 저장소에 없습니다. 키는 환경변수 `AI_API_KEY` 로만 다뤘습니다.

## AI에 맡긴 것 / 직접 판단한 것 / 검증 방법

- AI에 맡긴 것: 명령어와 call_once.py 초안, 문서 틀과 출력 옮겨 적기, 문장 다듬기, 모르는 개념 설명, AI 사전평가에서 부족하다고 나온 설명(루트와 IAM, 키 분실, 직접/부수 생성, 200 OK의 한계)의 초안
- 직접 판단한 것: 무료 플랜이 안 되는 것을 확인하고 유료 플랜으로 진행하기로 정했다. 서버를 오래 켜 둔다면 보안을 가장 먼저 확인하기로 했다.
- 검증 방법: 명령을 내 AWS 계정에서 직접 실행했다. 웹 서버와 AI API는 200 응답으로, 정리는 삭제 후 다시 조회한 결과와 CloudTrail 기록으로 확인했다.

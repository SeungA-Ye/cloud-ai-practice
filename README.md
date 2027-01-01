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

## 그림으로 보는 실습

### 1. 전체 구조: 무엇이 어디에 있나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    me["나 (practice-user)"] --> cs["CloudShell<br/>브라우저 속 명령 창<br/>키 파일 보관"]
    cs -->|"SSH 접속, 22번 포트"| sg
    subgraph aws["AWS 서울 리전"]
        sg["보안 그룹 (문지기)<br/>내 주소의 22번만 허용"] --> ec2
        subgraph ec2["EC2 인스턴스 (빌린 컴퓨터)"]
            nginx["nginx 웹 서버"]
            py["call_once.py"]
        end
        ebs["EBS 볼륨 (디스크)"] --- ec2
    end
    py -->|"질문 1건"| ai["Gemini API"]
    ai -->|"200 + 답변"| py
```

한 줄 설명: 나는 CloudShell에서 키 파일로 서버에 들어가, 그 안에서 웹 서버를 켜고 AI에게 질문을 한 번 보냈다.

### 2. 진행 순서: 만들고, 확인하고, 지웠다

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    a["1. 준비<br/>루트에 MFA, 예산 알림, practice-user"] --> b["2. 만들기<br/>키페어, 보안 그룹, 인스턴스"]
    b --> c["3. 접속<br/>SSH"]
    c --> d["4. 웹 서버 확인<br/>200 OK"]
    d --> e["5. AI 호출 확인<br/>200 + 응답 본문"]
    e --> f["6. 지우기<br/>인스턴스, 키페어, 보안 그룹"]
    f --> g["7. 다시 조회<br/>남은 것 없음, CloudTrail 기록"]
```

한 줄 설명: 지웠다고 끝내지 않고, 다시 조회해서 정말 없어졌는지 확인했다.

### 3. 계정: 왜 루트로 하지 않았나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart LR
    root["루트 계정<br/>마스터키"] --> all["결제, 해지까지<br/>모든 일 가능"] --> r1["새어 나가면<br/>피해가 가장 큼"]
    iam["practice-user<br/>방 열쇠"] --> some["허락한 일만 가능"] --> r2["새어 나가도<br/>피해 범위가 줄어듦"]
```

한 줄 설명: 마스터키는 MFA로 잠가 두고, 실습은 방 열쇠로 했다.

### 4. API 키: 어디를 지나가고 어떻게 지웠나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    k["API 키"] -->|"read -s: 화면에 안 보임"| env["환경변수 AI_API_KEY<br/>서버의 메모리에만 있음"]
    env --> py["call_once.py가 읽어서 사용"]
    py --> chk["명령 기록과 파일에<br/>키가 없는지 확인: 0건"]
    chk --> un["unset으로 지움"]
    k -.->|"적지 않음"| no["코드, 깃허브"]
```

한 줄 설명: 키를 코드에 적으면 깃허브에서 노출되므로, 환경변수에만 넣었다가 지웠다.

### 5. 자원과 요금: 무엇을 지워야 돈이 멈추나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    subgraph hand["직접 만든 것"]
        ec2["EC2 인스턴스<br/>켜져 있는 동안 요금"]
        key["키페어<br/>무료"]
        sg["보안 그룹<br/>무료"]
    end
    subgraph auto["인스턴스와 함께 생긴 것"]
        ebs["EBS 볼륨<br/>꺼도 요금, 지워야 멈춤"]
        ip["공인 IPv4 주소<br/>가지고 있는 동안 요금"]
    end
    ec2 -->|"함께 생김"| ebs
    ec2 -->|"함께 생김"| ip
```

한 줄 설명: 서버를 끄기만 하면 디스크 요금은 계속 나가므로, 서버를 지우고 디스크가 0개인지 확인했다.

## AI에 맡긴 것 / 직접 판단한 것 / 검증 방법

- AI에 맡긴 것: 명령어와 call_once.py 초안, 문서 틀과 출력 옮겨 적기, 문장 다듬기, 모르는 개념 설명, AI 사전평가에서 부족하다고 나온 설명(루트와 IAM, 키 분실, 직접/부수 생성, 200 OK의 한계)의 초안, README의 그림과 한 줄 설명
- 직접 판단한 것: 무료 플랜이 안 되는 것을 확인하고 유료 플랜으로 진행하기로 정했다. 서버를 오래 켜 둔다면 보안을 가장 먼저 확인하기로 했다.
- 검증 방법: 명령을 내 AWS 계정에서 직접 실행했다. 웹 서버와 AI API는 200 응답으로, 정리는 삭제 후 다시 조회한 결과와 CloudTrail 기록으로 확인했다.

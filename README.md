# 클라우드에 내 작업 공간 만들고 AI 붙여 보기

> **한마디로:** AWS에서 컴퓨터 한 대를 잠깐 빌려 웹 서버를 켜고, AI에게 질문을 한 번 보낸 뒤, 요금이 나가지 않게 모두 지웠습니다.

위에서 아래로 읽으면 그대로 설명 순서가 됩니다. (약 3분)

## 먼저 알아둘 말

| 말 | 쉬운 뜻 |
|---|---|
| AWS | 인터넷으로 컴퓨터를 빌려주는 회사 서비스 |
| EC2 인스턴스 | 빌린 컴퓨터 한 대 (이 글에서는 "서버") |
| CloudShell | 브라우저 안에서 쓰는 명령 창 |
| SSH | 멀리 있는 서버에 안전하게 들어가는 방법 |
| 키페어 | 서버에 들어갈 때 쓰는 열쇠 |
| 보안 그룹 | 서버 앞의 문지기. 누구를 들여보낼지 정한다 |
| nginx | 웹 페이지를 보여 주는 프로그램 (웹 서버) |
| API 키 | AI 서비스를 쓸 때 내는 비밀 출입증 |

## 1. 무엇을 만들었나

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

- **설명:** 저는 CloudShell에서 열쇠 파일로 서버에 들어갔습니다. 서버 안에서 웹 서버를 켜고, 파이썬 코드로 AI에게 질문을 한 번 보냈습니다.
- **보여 줄 곳:** [서버 접속 기록](docs/run-log.md#3-인스턴스-생성과-접속)

## 2. 어떤 순서로 했나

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

- **설명:** 준비하고, 만들고, 확인하고, 지웠습니다. 지운 뒤에 다시 조회해서 정말 없어졌는지도 확인했습니다.
- **보여 줄 곳:** [웹 서버 200 OK](docs/run-log.md#4-웹-서버-응답-확인), [AI 응답](docs/run-log.md#5-ai-api-호출과-키-관리)

## 3. 왜 루트 계정으로 하지 않았나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart LR
    root["루트 계정<br/>마스터키"] --> all["결제, 해지까지<br/>모든 일 가능"] --> r1["새어 나가면<br/>피해가 가장 큼"]
    iam["practice-user<br/>방 열쇠"] --> some["허락한 일만 가능"] --> r2["새어 나가도<br/>피해 범위가 줄어듦"]
```

- **설명:** 루트 계정은 모든 문이 열리는 마스터키라서, 새어 나가면 피해가 가장 큽니다. 그래서 잠가 두고, 필요한 권한만 준 practice-user로 실습했습니다.
- **보여 줄 곳:** [practice-user로 접속한 기록](docs/run-log.md#1-실습용-iam-사용자로-접속-확인)

## 4. API 키는 어떻게 지켰나

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    k["API 키"] -->|"read -s: 화면에 안 보임"| env["환경변수 AI_API_KEY<br/>서버의 메모리에만 있음"]
    env --> py["call_once.py가 읽어서 사용"]
    py --> chk["명령 기록과 파일에<br/>키가 없는지 확인: 0건"]
    chk --> un["unset으로 지움"]
    k -.->|"적지 않음"| no["코드, 깃허브"]
```

- **설명:** 키를 코드에 적으면 깃허브에 그대로 공개됩니다. 그래서 환경변수(서버가 잠깐 기억하는 값)에만 넣었고, 끝난 뒤 남은 곳이 없는지 확인하고 지웠습니다.
- **보여 줄 곳:** [키를 확인하고 지운 기록](docs/run-log.md#5-ai-api-호출과-키-관리), [키를 읽는 코드](call_once.py)

## 5. 무엇을 지워야 요금이 멈추나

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

- **설명:** 서버를 끄기만 하면 디스크 요금은 계속 나갑니다. 그래서 서버를 지웠고, 함께 생긴 디스크도 0개인지 확인했습니다.
- **보여 줄 곳:** [다시 조회한 결과](docs/cleanup-checklist.md#정리-후-다시-조회한-출력), [만들고 지운 기록(CloudTrail)](docs/cleanup-checklist.md#cloudtrail-이벤트-2건)

## 6. 막혔던 점

- **MFA 등록:** 휴대폰 번호 넣는 방법을 몰라 "코드가 올바르지 않다"는 오류가 났습니다. 등록을 취소하고 새 QR 코드로 다시 해서 성공했습니다.
- **로그인 뒤 Unauthorized 화면:** 비밀번호가 틀린 줄 알았는데 이미 로그인된 상태였습니다. 콘솔 주소를 다시 열어 해결했습니다.
- **보여 줄 곳:** [오류 원문과 조치](docs/troubleshooting.md)

## 예상 질문

질문을 누르면 답이 열립니다.

<details>
<summary>200 OK가 나오면 누구나 이 웹 페이지를 볼 수 있나요?</summary>

아니요. 서버 안에서만 확인했습니다. 문지기(보안 그룹)가 접속용 22번 문만 열어 두었고, 웹용 80번 문은 열지 않았습니다.

</details>

<details>
<summary>키 파일을 잃어버리면 어떻게 되나요?</summary>

서버는 계속 돌고 요금도 나가지만, 저는 그 키로 들어갈 수 없습니다. AWS도 개인키를 보관하지 않아서 다시 받을 수 없습니다.

</details>

<details>
<summary>직접 만들지 않았는데 생긴 것도 있나요?</summary>

디스크(EBS 볼륨)와 공인 IP 주소입니다. 서버를 만들 때 함께 생겼고 요금도 나가서, 지울 때 함께 챙겨야 합니다.

</details>

<details>
<summary>서버를 껐다 켜면 무엇이 바뀌나요?</summary>

공인 IP 주소, /tmp 파일, 환경변수가 바뀌거나 사라졌습니다. 홈 폴더의 파일과 웹 서버는 그대로였습니다. [비교표](docs/run-log.md#6-보너스-껐다-켜기-전후-비교)에 기록했습니다.

</details>

## 파일 안내

| 파일 | 내용 |
|---|---|
| [docs/run-log.md](docs/run-log.md) | IAM 사용자 확인, 인스턴스 접속, 웹 서버 응답, AI API 호출 기록 |
| [docs/cleanup-checklist.md](docs/cleanup-checklist.md) | 자원 목록, 정리 후 조회 결과, CloudTrail 이벤트, 과금 설명 |
| [docs/troubleshooting.md](docs/troubleshooting.md) | 오류 메시지 원문과 조치 |
| [call_once.py](call_once.py) | AI API를 한 번 호출하는 파이썬 코드 (표준 라이브러리만 사용) |

- 실습 위치는 AWS 서울 리전(ap-northeast-2)입니다.
- 모든 출력은 직접 실행해 얻은 원문을 코드 블록에 붙였습니다.
- API 키, 비밀번호, 키 파일은 이 저장소에 없습니다. 키는 환경변수 `AI_API_KEY` 로만 다뤘습니다.

## AI에 맡긴 것 / 직접 판단한 것 / 검증 방법

- AI에 맡긴 것: 명령어와 call_once.py 초안, 문서 틀과 출력 옮겨 적기, 문장 다듬기, 모르는 개념 설명, AI 사전평가에서 부족하다고 나온 설명(루트와 IAM, 키 분실, 직접/부수 생성, 200 OK의 한계)의 초안, README의 구성과 그림, 설명 문장, 예상 질문의 답
- 직접 판단한 것: 무료 플랜이 안 되는 것을 확인하고 유료 플랜으로 진행하기로 정했다. 서버를 오래 켜 둔다면 보안을 가장 먼저 확인하기로 했다.
- 검증 방법: 명령을 내 AWS 계정에서 직접 실행했다. 웹 서버와 AI API는 200 응답으로, 정리는 삭제 후 다시 조회한 결과와 CloudTrail 기록으로 확인했다.

# 클라우드 인스턴스 및 AI API 실행 기록

- 실습 날짜: 2027-01-01
- 리전: 아시아 태평양(서울) ap-northeast-2
- 요금 플랜: 유료 (월 1달러 예산 알림 설정)
- 예상 비용: 2시간 실습 기준 100원 안팎 (서버, 디스크, 공인 IPv4 주소를 합친 어림값)
- 선택한 AI API 서비스: Google Gemini API (gemini-3.5-flash-lite)
- 데이터 사용 정책에서 확인한 내용: 무료로 쓰면 내가 보낸 글이 구글 서비스 개선에 쓰이고 사람이 읽을 수도 있어서 노출될 수 있다. 그래서 개인정보는 보내지 않았다. (https://ai.google.dev/gemini-api/terms)

## 1. 실습용 IAM 사용자로 접속 확인

콘솔 화면에 보인 글자를 옮겨 적는다.

```
계정 메뉴
  codyssey-practice (389899184796)
  practice-user
리전 선택
  아시아 태평양(서울)
```

CloudShell 출력 원문:

```
~ $ aws sts get-caller-identity
{
    "UserId": "AIDAVVR6NNKOIRBVYYLLQ",
    "Account": "389899184796",
    "Arn": "arn:aws:iam::389899184796:user/practice-user"
}
```

루트 계정이 아니라 IAM 사용자로 접속했다는 근거: `Arn` 끝이 `user/practice-user` 이다. 루트 계정이면 끝이 `root` 로 나온다.

IAM 사용자로 바꿔서 실습한 이유: 루트 계정은 결제와 계정 해지까지 모든 일을 할 수 있어서, 비밀번호가 새어 나가면 피해가 가장 크다. 그래서 루트 계정에는 MFA(로그인할 때 휴대폰 번호를 한 번 더 확인하는 기능)를 걸어 두고, 실습은 필요한 권한만 준 practice-user 로 했다.

## 2. 키페어

| 항목 | 값 |
|---|---|
| 키페어 이름 | practice-key |
| 키페어 ID | key-048782583abfaafac |
| 생성 시각 | 2027-01-01T03:04:55Z (한국 시간 12:04:55) |
| 보관 위치 | CloudShell 홈 폴더 /home/cloudshell-user/practice-key.pem |

```
~ $ aws ec2 create-key-pair --key-name practice-key --key-type ed25519 --query KeyMaterial --output text > ~/practice-key.pem
~ $ chmod 400 ~/practice-key.pem
~ $ aws ec2 describe-key-pairs --key-names practice-key --query 'KeyPairs[0].[KeyName,KeyPairId,CreateTime]' --output text
practice-key    key-048782583abfaafac   2027-01-01T03:04:55.082000+00:00
```

개인키 파일(practice-key.pem)을 잃어버리면 생기는 일:

- 그 키로는 서버에 SSH 접속을 더 할 수 없다. AWS는 개인키를 보관하지 않아서 다시 내려받을 수도 없다.
- 서버가 꺼지거나 지워지는 것은 아니다. 웹 서버는 계속 돌고 요금도 계속 나가는데, 나만 SSH로 못 들어가는 상태가 된다.
- 다시 들어가려면 다른 접속 방법(예: EC2 Instance Connect)으로 새 공개키를 등록하거나, 서버를 새로 만들어야 한다.
- 반대로 다른 사람이 이 파일을 가져가면 내 서버에 접속을 시도할 수 있다. 그래서 `chmod 400` 으로 나만 읽게 했고, 깃허브에는 올리지 않았다.

## 3. 인스턴스 생성과 접속

| 항목 | 값 |
|---|---|
| 인스턴스 ID | i-027b335dbd17fce68 |
| 생성 시각 | 2027-01-01T03:16:00Z (한국 시간 12:16:00) |
| 유형 / 운영체제 | t3.micro / Ubuntu 24.04.5 LTS |
| 공인 IPv4 주소 (처음 값) | 13.209.87.32 |
| EBS 볼륨 | vol-049e119506216fdab (8GiB) |

운영체제와 웹 서버의 연결: Ubuntu는 `apt` 명령으로 프로그램을 설치한다. 그래서 웹 서버 nginx도 4번에서 `apt install` 한 줄로 설치했다.

직접 만든 자원과 함께 생긴 자원:

| 자원 | 구분 | 어떻게 생겼나 |
|---|---|---|
| 키페어 practice-key | 직접 생성 | `create-key-pair` 명령 |
| 보안 그룹 practice-sg | 직접 생성 | `create-security-group` 명령 |
| EC2 인스턴스 | 직접 생성 | `run-instances` 명령 |
| EBS 볼륨 8GiB | 부수 생성 | 인스턴스를 만들 때 서버의 디스크로 함께 생김 |
| 공인 IPv4 주소 | 부수 생성 | 인스턴스를 켤 때 자동으로 받음 |

부수 생성 자원은 내가 만드는 명령을 따로 치지 않아도 생기고 요금도 나간다. 그래서 정리할 때 인스턴스만 보지 않고 볼륨도 따로 조회했다.

인스턴스를 만든 명령과 출력 (CloudShell):

```
~ $ echo $AMI
ami-0989d715481214803
~ $ IID=$(aws ec2 run-instances --image-id $AMI --instance-type t3.micro --key-name practice-key --security-group-ids $SG --credit-specification CpuCredits=standard --query 'Instances[0].InstanceId' --output text)
~ $ echo $IID
i-027b335dbd17fce68
~ $ aws ec2 wait instance-running --instance-ids $IID
~ $ aws ec2 describe-instances --instance-ids $IID --query 'Reservations[0].Instances[0].[InstanceId,LaunchTime,PublicIpAddress,BlockDeviceMappings[0].Ebs.VolumeId]' --output text
i-027b335dbd17fce68     2027-01-01T03:16:00+00:00       13.209.87.32    vol-049e119506216fdab
~ $ aws ec2 describe-volumes --filters Name=attachment.instance-id,Values=$IID --query 'Volumes[0].[VolumeId,Size,CreateTime]' --output text
vol-049e119506216fdab   8       2027-01-01T03:16:00.941000+00:00
```

접속 전 확인 (키 파일 권한, 보안 그룹의 22번 허용 출처):

```
~ $ ls -l ~/practice-key.pem
-r--------. 1 cloudshell-user cloudshell-user 388 Jan  1 03:04 /home/cloudshell-user/practice-key.pem
~ $ MYIP=$(curl -s https://checkip.amazonaws.com)
~ $ echo $MYIP
43.201.40.179
~ $ SG=$(aws ec2 create-security-group --group-name practice-sg --description "practice ssh only" --query GroupId --output text)
~ $ echo $SG
sg-0458cb0eb73e2e8ce
~ $ aws ec2 describe-security-groups --group-ids $SG --query 'SecurityGroups[0].IpPermissions[].[IpProtocol,FromPort,ToPort,IpRanges[0].CidrIp]' --output text
tcp     22      22      43.201.40.179/32
```

접속과 인스턴스 안에서 실행한 명령 (ssh 줄까지는 CloudShell, 그 뒤는 인스턴스 안):

```
~ $ ssh -i ~/practice-key.pem ubuntu@13.209.87.32
ubuntu@ip-172-31-43-37:~$ hostname
ip-172-31-43-37
ubuntu@ip-172-31-43-37:~$ whoami
ubuntu
```

## 4. 웹 서버 응답 확인

요청한 명령과 대상: `curl -I http://localhost` (인스턴스 안에서 같은 인스턴스의 80번 포트로 보낸 요청)

```
ubuntu@ip-172-31-43-37:~$ sudo apt update
ubuntu@ip-172-31-43-37:~$ sudo apt install -y nginx
ubuntu@ip-172-31-43-37:~$ echo '<h1>hello from my instance</h1>' | sudo tee /var/www/html/index.html
<h1>hello from my instance</h1>
ubuntu@ip-172-31-43-37:~$ curl -I http://localhost
HTTP/1.1 200 OK
Server: nginx/1.24.0 (Ubuntu)
Date: Fri, 01 Jan 2027 03:20:13 GMT
Content-Type: text/html
Content-Length: 32
Last-Modified: Fri, 01 Jan 2027 03:20:10 GMT
Connection: keep-alive
ETag: "6b371b6a-20"
Accept-Ranges: bytes
```

이 200 OK로 확인된 것: nginx가 켜져 있고, 서버 안에서 보낸 요청에 정상으로 응답했다.

이 200 OK로 확인되지 않은 것:

- 인터넷(서버 밖)에서도 이 웹 페이지가 열리는지. 서버 안에서만 요청했고, 보안 그룹은 내 주소의 22번 포트만 열고 80번 포트는 열지 않았다.
- 화면에 나오는 내용이 맞는지. `-I` 는 본문을 빼고 응답 머리말만 받아 온다.
- https(암호화 접속)가 되는지, 사람이 많이 와도 버티는지.

## 5. AI API 호출과 키 관리

환경변수 설정 방법: `read -s AI_API_KEY` 로 화면에 안 보이게 입력받은 뒤 `export AI_API_KEY`.

이 방법을 선택한 이유와 키가 저장될 수 있는 곳: 코드에 키를 적으면 키가 노출되기 때문에 환경변수를 썼다. 키는 서버에(명령 기록이나 파일) 남을 수 있어서, 끝나고 확인하고 지웠다.

| 키가 남을 수 있는 곳 | 막은 방법 | 확인한 방법 |
|---|---|---|
| 화면 | `read -s` 는 입력한 글자를 화면에 보여 주지 않는다 | 아래 기록의 `read -s` 줄 다음에 키가 보이지 않음 |
| 명령 기록 (~/.bash_history) | 명령 줄에 키를 직접 적지 않음 | `grep -cF` 결과 0 |
| 홈 폴더의 파일 | 코드와 파일에 키를 적지 않음 | `grep -rlF` 결과 없음 |
| 환경변수 | 끝나고 `unset` | `printenv` 결과 0 |

```
ubuntu@ip-172-31-43-37:~$ curl -O https://raw.githubusercontent.com/SeungA-Ye/cloud-ai-practice/main/call_once.py
ubuntu@ip-172-31-43-37:~$ read -s AI_API_KEY
ubuntu@ip-172-31-43-37:~$ export AI_API_KEY
ubuntu@ip-172-31-43-37:~$ printenv | grep -c AI_API_KEY
1
ubuntu@ip-172-31-43-37:~$ python3 call_once.py
[모델] gemini-3.5-flash-lite
[요청] 한 문장으로 자기소개를 써 주세요
[상태 코드] 200
[응답 본문 원문]
{
  "candidates": [
    {
      "content": {
        "parts": [
          {
            "text": "끊임없이 배우고 성장하며, 사람들에게 유용한 가치를 더하는 인공지능 어시스턴트입니다.",
            "thoughtSignature": "EqQBCqEBAVjVB3sPizq42BHwQNeIVkbXUc/G0OHj9HLAT+W8Oa2TwVaALvWh32T2cZwUsbor4mQFiOwijvzGZVqUw8Jgdt+DjYGlK5LEH8eSoH+gIZnUWgA2UeAAch8+Kj5ZDlsRiPb4O1/eg6gxwH+ItuBgQf3gHVdWmcYr6jbA6OEIGdE/C8VBaqh4uDI5oxAN+ODDD/6ib4UqYUjWUovOSNRaXgM="
          }
        ],
        "role": "model"
      },
      "finishReason": "STOP",
      "index": 0
    }
  ],
  "usageMetadata": {
    "promptTokenCount": 9,
    "candidatesTokenCount": 27,
    "totalTokenCount": 36,
    "promptTokensDetails": [
      {
        "modality": "TEXT",
        "tokenCount": 9
      }
    ],
    "serviceTier": "standard"
  },
  "modelVersion": "gemini-3.5-flash-lite",
  "responseId": "yBs3a6_eJIH81e8PtMWikAM"
}
```

실습 후 남은 키 확인과 제거:

```
ubuntu@ip-172-31-43-37:~$ history -a
ubuntu@ip-172-31-43-37:~$ grep -cF "$AI_API_KEY" ~/.bash_history
0
ubuntu@ip-172-31-43-37:~$ grep -rlF "$AI_API_KEY" ~
ubuntu@ip-172-31-43-37:~$ unset AI_API_KEY
ubuntu@ip-172-31-43-37:~$ printenv | grep -c AI_API_KEY
0
```

## 6. (보너스) 껐다 켜기 전후 비교

| 확인한 것 | 끄기 전 | 다시 켠 뒤 | 결과 |
|---|---|---|---|
| 인스턴스 ID | i-027b335dbd17fce68 | i-027b335dbd17fce68 | 남음 |
| 공인 IPv4 주소 | 13.209.87.32 | 다른 주소로 바뀜 (새 값은 cleanup-checklist.md에 기록) | 사라짐 |
| 사설 IP 주소 (hostname) | ip-172-31-43-37 | ip-172-31-43-37 | 남음 |
| 홈 폴더 파일 ~/keep.txt | keep | keep | 남음 |
| /tmp 파일 /tmp/temp.txt | temp | No such file or directory | 사라짐 |
| 환경변수 MEMO | hello | 출력 없음 | 사라짐 |
| nginx 실행 상태 | active | active (자동으로 다시 켜짐) | 남음 |
| 웹 페이지 응답 | 200 OK | 200 OK | 남음 |
| 가동 시간 (uptime) | up 7 min | up 0 min | 처음부터 다시 셈 |

서버를 오래 켜 두게 될 때 먼저 확인할 것: 나는 보안을 가장 먼저 확인하겠다. 보안이 중요하기 때문이다.

끄기 전 출력:

```
ubuntu@ip-172-31-43-37:~$ cat ~/keep.txt /tmp/temp.txt
keep
temp
ubuntu@ip-172-31-43-37:~$ printenv MEMO
hello
ubuntu@ip-172-31-43-37:~$ hostname; uptime; systemctl is-active nginx
ip-172-31-43-37
 03:24:00 up 7 min,  1 user,  load average: 0.00, 0.06, 0.04
active
```

끄고 다시 켠 명령 (CloudShell):

```
~ $ aws ec2 stop-instances --instance-ids $IID --output text
STOPPINGINSTANCES       i-027b335dbd17fce68
CURRENTSTATE    64      stopping
PREVIOUSSTATE   16      running
~ $ aws ec2 wait instance-stopped --instance-ids $IID
~ $ aws ec2 start-instances --instance-ids $IID --output text
STARTINGINSTANCES       i-027b335dbd17fce68
CURRENTSTATE    0       pending
PREVIOUSSTATE   80      stopped
~ $ aws ec2 wait instance-running --instance-ids $IID
```

다시 켠 뒤 출력:

```
ubuntu@ip-172-31-43-37:~$ hostname; uptime; systemctl is-active nginx
ip-172-31-43-37
 03:26:22 up 0 min,  1 user,  load average: 0.08, 0.03, 0.01
active
ubuntu@ip-172-31-43-37:~$ cat ~/keep.txt
keep
ubuntu@ip-172-31-43-37:~$ cat /tmp/temp.txt
cat: /tmp/temp.txt: No such file or directory
ubuntu@ip-172-31-43-37:~$ printenv MEMO
ubuntu@ip-172-31-43-37:~$ curl -I http://localhost
HTTP/1.1 200 OK
Server: nginx/1.24.0 (Ubuntu)
Date: Fri, 01 Jan 2027 03:26:24 GMT
```

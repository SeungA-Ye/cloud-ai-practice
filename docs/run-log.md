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

## 3. 인스턴스 생성과 접속

| 항목 | 값 |
|---|---|
| 인스턴스 ID | i-027b335dbd17fce68 |
| 생성 시각 | 2027-01-01T03:16:00Z (한국 시간 12:16:00) |
| 유형 / 운영체제 | t3.micro / Ubuntu 24.04.5 LTS |
| 공인 IPv4 주소 (처음 값) | 13.209.87.32 |
| EBS 볼륨 | vol-049e119506216fdab (8GiB) |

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

## 5. AI API 호출과 키 관리

환경변수 설정 방법: `read -s AI_API_KEY` 로 화면에 안 보이게 입력받은 뒤 `export AI_API_KEY`.

이 방법을 선택한 이유와 키가 저장될 수 있는 곳: 코드에 키를 적으면 키가 노출되기 때문에 환경변수를 썼다. 키는 서버에(명령 기록이나 파일) 남을 수 있어서, 끝나고 확인하고 지웠다.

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

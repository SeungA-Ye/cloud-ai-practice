# 클라우드 자원 점검 및 정리 체크리스트

## 자원 목록

| 자원 | 식별자 | 생성 시각 | 과금 시작 시점 | 정리 후 조회 결과 |
|---|---|---|---|---|
| EC2 인스턴스 | i-027b335dbd17fce68 | 2027-01-01T03:16:00Z | 실행(running) 상태가 된 때부터, 켜져 있는 동안 | terminated (종료됨) |
| 키페어 | key-048782583abfaafac (practice-key) | 2027-01-01T03:04:55Z | 비용 없음 | 키페어 개수 0 |
| EBS 볼륨 | vol-049e119506216fdab | 2027-01-01T03:16:00Z | 만든 때부터 지울 때까지 | 볼륨 개수 0 |
| 보안 그룹 | sg-0458cb0eb73e2e8ce (practice-sg) | 해당 없음 | 비용 없음 | 목록에 default 만 있고 practice-sg 없음 |
| 공인 IPv4 주소 | 13.125.224.28 | 해당 없음 | 주소를 받은 때부터, 가지고 있는 동안 | 인스턴스가 terminated 상태인 것으로 대신 확인 |

## 삭제한 명령

```
~ $ aws ec2 terminate-instances --instance-ids i-027b335dbd17fce68 --output text
TERMINATINGINSTANCES    i-027b335dbd17fce68
CURRENTSTATE    32      shutting-down
PREVIOUSSTATE   16      running
~ $ aws ec2 wait instance-terminated --instance-ids i-027b335dbd17fce68
~ $ aws ec2 delete-key-pair --key-name practice-key
{
    "Return": true,
    "KeyPairId": "key-048782583abfaafac"
}
~ $ aws ec2 delete-security-group --group-id sg-0458cb0eb73e2e8ce
{
    "Return": true,
    "GroupId": "sg-0458cb0eb73e2e8ce"
}
~ $ rm -f ~/practice-key.pem
```

## 정리 후 다시 조회한 출력

```
~ $ aws ec2 describe-instances --instance-ids i-027b335dbd17fce68 --query 'Reservations[].Instances[].[InstanceId,State.Name]' --output text
i-027b335dbd17fce68     terminated
~ $ aws ec2 describe-volumes --query 'length(Volumes)'
0
~ $ aws ec2 describe-key-pairs --query 'length(KeyPairs)'
0
~ $ aws ec2 describe-security-groups --query 'SecurityGroups[].GroupName' --output text
default
~ $ ls ~/practice-key.pem
ls: cannot access '/home/cloudshell-user/practice-key.pem': No such file or directory
```

요약: 직접 만든 자원(인스턴스, 키페어, 보안 그룹)과 함께 생긴 디스크(EBS 볼륨)가 남아 있지 않은 것을 조회로 확인했다. 공인 IPv4 주소는 따로 조회하지 않았다. 자동으로 받은 주소라서 인스턴스가 종료되면 함께 반납된다. 고정 주소(탄력적 IP)는 만들지 않았다.

## CloudTrail 이벤트 2건

```
~ $ aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue=i-027b335dbd17fce68 --query 'Events[].[EventTime,EventName,Username]' --output text
2027-01-01T03:27:23+00:00       TerminateInstances      practice-user
2027-01-01T03:25:19+00:00       StartInstances  practice-user
2027-01-01T03:25:02+00:00       StopInstances   practice-user
2027-01-01T03:16:00+00:00       RunInstances    practice-user
```

| 시각 | 이벤트 | 사용자 | 인스턴스 ID |
|---|---|---|---|
| 2027-01-01T03:16:00Z (한국 시간 12:16:00) | RunInstances | practice-user | i-027b335dbd17fce68 |
| 2027-01-01T03:27:23Z (한국 시간 12:27:23) | TerminateInstances | practice-user | i-027b335dbd17fce68 |

## 자원별 과금 설명

- EC2 인스턴스: 서버는 켜져 있는 동안 돈이 나간다.
- EBS 볼륨: 디스크는 서버를 꺼도 돈이 계속 나간다. 서버를 지워야 멈춘다. (이번 실습의 디스크는 서버를 지울 때 함께 지워졌고, 볼륨 개수 0으로 확인했다.)
- 공인 IPv4 주소: 가지고 있는 동안 돈이 나간다. (1시간에 0.005달러)
- 키페어: 공짜다.
- 보안 그룹: 공짜다.

참고한 문서: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html , https://aws.amazon.com/vpc/pricing/

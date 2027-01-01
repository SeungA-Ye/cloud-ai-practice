# 오류 및 조치 기록

실습 중 실제로 만난 오류만 적는다. 메시지 원문과 조치를 짝으로 남긴다.

## 1. 루트 계정 MFA 등록

오류 메시지 원문:

```
오류가 발생함
요청에 문제가 있습니다. 다음 세부 정보를 확인하세요.
Authentication code for device is not valid.
```

- 원인을 어떻게 좁혔는지: 번호를 입력하는 방법을 몰라서 틀렸다. 오류 메시지가 인증 코드가 올바르지 않다는 뜻이었다.
- 한 조치: 입력하는 방법을 AI에게 다시 묻고, 등록을 취소한 뒤 새 QR 코드로 다시 시도했다.
- 조치 후 결과: "MFA 디바이스 할당됨" 메시지가 나오고 MFA 목록에 my-phone2 가 표시됨 (2027-01-01)

## 2. IAM 사용자로 콘솔 로그인

오류 메시지 원문:

```
Unauthorized
An error occurred when we tried to process your request.
Try again in a few minutes or sign in below.
```

- 원인을 어떻게 좁혔는지: 비밀번호가 틀린 줄 알았는데, 다시 로그인하지 않아도 접속된 것을 보고 비밀번호 문제는 아니라고 생각했다.
- 한 조치: AI의 도움을 받아 주소창에서 콘솔 주소를 다시 열었더니 들어가졌다.
- 조치 후 결과: practice-user 로 콘솔 홈이 정상으로 열림 (2027-01-01)

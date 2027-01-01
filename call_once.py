"""AI API를 딱 한 번 호출하고, 상태 코드와 응답 본문 원문을 그대로 출력한다.

사용법:
    python3 call_once.py            # 질문 1건 보내기
    python3 call_once.py --models   # 내 키로 쓸 수 있는 모델 이름 보기

API 키는 코드에 적지 않는다. 환경변수 AI_API_KEY 에서만 읽는다.
표준 라이브러리만 사용한다. (Python 3.10 이상)
"""

import json
import os
import sys
import urllib.error
import urllib.request

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
PROMPT = "한 문장으로 자기소개를 써 주세요"
TIMEOUT_SECONDS = 30


def read_key() -> str:
    """환경변수에서 키를 읽는다. 없으면 이유를 알려 주고 끝낸다."""
    key = os.environ.get("AI_API_KEY", "")
    if not key:
        print("[오류] 환경변수 AI_API_KEY 가 비어 있습니다. 먼저 키를 설정하세요.")
        sys.exit(1)
    return key


def send(url: str, key: str, body: dict | None = None) -> tuple[int, str]:
    """요청을 한 번 보내고 (상태 코드, 본문 원문)을 돌려준다."""
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data)
    request.add_header("x-goog-api-key", key)
    request.add_header("Content-Type", "application/json")
    request.add_header("User-Agent", "call-once-practice/1.0")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        # 401, 403, 429 같은 실패도 본문을 읽어 그대로 보여 준다.
        return error.code, error.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"[오류] 응답을 받지 못했습니다(네트워크 또는 타임아웃): {error}")
        sys.exit(2)


def main() -> None:
    key = read_key()

    if "--models" in sys.argv:
        status, text = send(f"{BASE_URL}/models", key)
        print(f"[상태 코드] {status}")
        if status == 200:
            for model in json.loads(text).get("models", []):
                if "generateContent" in model.get("supportedGenerationMethods", []):
                    print(model["name"].removeprefix("models/"))
        else:
            print(text)
        return

    model = os.environ.get("AI_MODEL", DEFAULT_MODEL)
    body = {"contents": [{"parts": [{"text": PROMPT}]}]}
    status, text = send(f"{BASE_URL}/models/{model}:generateContent", key, body)

    print(f"[모델] {model}")
    print(f"[요청] {PROMPT}")
    print(f"[상태 코드] {status}")
    print("[응답 본문 원문]")
    print(text)

    if status != 200:
        sys.exit(3)


if __name__ == "__main__":
    main()

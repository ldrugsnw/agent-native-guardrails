from agent_native_guardrails import SemanticValidator


if __name__ == "__main__":
    validator = SemanticValidator(threshold=0.8)

    text = (
    "TCP와 UDP는 데이터를 전송하는 프로토콜이다. "
    "TCP는 데이터를 보내기 전에 서로 연결을 설정하고 "
    "데이터가 제대로 도착했는지 확인한다. "
    "반면 UDP는 연결 설정 없이 데이터를 전송하며, "
    "전송 성공을 자체적으로 보장하지 않는다.")


    results = validator.validate_many(
        text=text,
        rules={
            "accuracy": "주어진 설명이 사실에 부합하는가?",
            "language": "한국어로 작성된 문장인가?",
            "udp": "UDP의 특성을 설명하는 문장인가?",
            "comparison": "TCP와 UDP의 연결 방식 및 전송 신뢰성 차이를 설명하는가?",
            "clarity": "TCP와 UDP의 연결 방식 차이를 전문 지식이 없는 사람도 이해할 수 있도록 설명하는가?",
        },
    )

    print(f"검증 대상: {text}\n")

    for name, result in results.items():
        print(
            f"{name:12} | "
            f"PASS: {str(result.valid):5} | "
            f"Probability: {result.probability:.2f}"
        )
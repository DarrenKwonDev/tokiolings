# Chapter 14. Streams, WebSocket & Async Testing

실시간 시세 수신 시스템은 "비동기 스트림을 소비하고, 네트워크 프로토콜을 프레이밍하고, 실패를 시간 통제 하에 테스트하는" 세 가지가 맞물린다. 이 챕터는 앞 챕터의 Future/Task/Select/I/O를 트레이딩 도메인에 바로 붙여 본다.

- **Stream**: `Stream`은 `Future`의 비동기 반복 버전이다. `futures_util::StreamExt`의 `filter`, `fold`, `collect`, `next`로 시세/체결 스트림을 변환하고 집계한다.
- **Staleness와 WebSocket**: 로컬 mock 거래소 서버를 `tokio-tungstenite`로 띄우고, 클라이언트가 JSON tick을 구독하며 `select!` + `sleep`으로 "시세가 너무 오래 안 오면 stale"을 판정한다.
- **Async Testing**: `#[tokio::test(start_paused = true)]` 가상 시간과 `tokio::time::timeout`을 사용하면 재시도/백오프 같은 시간 의존 로직을 sleep 없이 결정적으로 검증할 수 있다. 네트워크 테스트는 `127.0.0.1:0` 임시 포트와 outer timeout을 사용한다.

모든 가격/수량은 mock 데이터이며 외부 거래소에 연결하지 않는다. 공식 문서를 기준으로 API를 확인하고, 막히면 해당 문제의 힌트와 `docs`를 본다.

## 학습 목표

- futures_util::StreamExt로 시세/체결 시퀀스를 필터링하고 fold/collect로 집계한다.
- tokio::select!와 sleep/timeout으로 시세 갱신 지연(staleness)을 판정한다.
- tokio-tungstenite로 WebSocket 핸드셰이크, Text 메시지 송수신, 연결 종료를 처리한다.
- WebSocket으로 실시간 tick JSON 피드를 구독해 심볼 필터링과 조기 종료 오류를 처리한다.
- start_paused 가상 시간으로 재시도/지수 백오프의 지연 시간을 결정적으로 테스트한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 101 | StreamExt로 큰 체결만 필터링 | Beginner | Implementation | 6분 |
| 102 | Stream fold로 VWAP 계산 | Beginner | Implementation | 8분 |
| 103 | select!로 시세 지연(stale) 감지 | Intermediate | Implementation | 9분 |
| 104 | WebSocket 에코 클라이언트 | Intermediate | Implementation | 10분 |
| 105 | 실시간 시세 WebSocket 구독 | Advanced | Implementation | 15분 |
| 106 | 지수 백오프 주문 재시도와 가상 시간 테스트 | Intermediate | Implementation | 10분 |
| 107 | Integration Quiz: 시세 수집 루프 | Advanced | Integration Quiz | 12분 |

## 참고

101, 102는 futures-util, 104, 105는 tokio-tungstenite(+serde/serde_json)을 사용한다. 각 문제의 Cargo.toml은 생성기가 pack의 `deps`로부터 만든다. WebSocket 테스트는 localhost 임시 포트와 5초 timeout을 사용한다.

## 공식 문서

- [futures_util::StreamExt](https://docs.rs/futures/latest/futures/stream/trait.StreamExt.html)
- [tokio-stream](https://docs.rs/tokio-stream/latest/tokio_stream/)
- [tokio-tungstenite](https://docs.rs/tokio-tungstenite/latest/tokio_tungstenite/)
- [tokio::test macro](https://docs.rs/tokio/latest/tokio/attr.test.html)
- [tokio::time::pause / advance](https://docs.rs/tokio/latest/tokio/time/fn.pause.html)

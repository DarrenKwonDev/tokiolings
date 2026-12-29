# Chapter 08. Message Passing

공유 메모리 대신 **메시지 패싱(message passing)** 으로 상태를 다루면 데이터 소유권이 명확해지고, 상태를 소유한 태스크가 모든 변경을 직렬화한다. Tokio는 이 패턴에 필요한 채널들을 제공한다.

- `oneshot`: 한 번만 값을 보내는 1회용 채널. 요청에 대한 응답에 적합하다.
- `mpsc`: 여러 생산자가 하나의 소유 태스크로 명령을 보낸다.
- `broadcast`: 하나의 생산자가 여러 구독자에게 같은 값을 복사해 보낸다.
- `watch`: 마지막 값 하나만 유지하고 구독자에게 변경을 알린다.

`enum Command`로 명령을 정의하면 채널 메시지가 타입 안전한 프로토콜이 된다. 모든 상태 변경은 소유 태스크 안에서 일어나므로 Mutex 없이도 데이터 레이스가 없다.

## 학습 목표

- oneshot으로 한 번의 응답을 주고받는다.
- mpsc 요청 + oneshot 응답으로 request-response 패턴을 구현한다.
- enum Command로 여러 종류의 명령을 하나의 채널로 보낸다.
- 상태를 소유한 manager/actor 태스크와 핸들 API를 설계한다.
- broadcast와 watch의 전달 의미 차이를 설명한다.
- select!로 여러 채널을 동시에 기다리고, actor-style KV store를 완성한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 060 | oneshot | Beginner | Implementation | 5분 |
| 061 | Request-Response | Intermediate | Implementation | 9분 |
| 062 | enum 기반 Command | Intermediate | Implementation | 10분 |
| 063 | Manager Task | Intermediate | Implementation | 10분 |
| 064 | broadcast | Intermediate | Implementation | 8분 |
| 065 | watch | Intermediate | Implementation | 8분 |
| 066 | Channel Selection | Intermediate | Implementation | 10분 |
| 067 | Actor-style Key-Value Store | Advanced | Mini Project | 18분 |

## 참고

mpsc + oneshot 조합은 Tokio에서 가장 흔한 actor 패턴이다. 명령을 보낸 쪽이 응답이 필요 없으면 oneshot을 생략할 수 있다.

## 공식 문서

- [tokio::sync::oneshot](https://docs.rs/tokio/latest/tokio/sync/oneshot/index.html)
- [tokio::sync::broadcast](https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html)
- [tokio::sync::watch](https://docs.rs/tokio/latest/tokio/sync/watch/index.html)
- [Tokio Tutorial - Channels](https://tokio.rs/tokio/tutorial/channels)

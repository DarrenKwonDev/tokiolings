# Chapter 07. MPSC Channels

`tokio::sync::mpsc`는 다중 생산자, 단일 소비자(multi-producer, single-consumer) 비동기 채널이다. 생산자는 `Sender<T>`로 값을 보내고, 소비자는 `Receiver<T>`로 받는다. 모든 `Sender`가 drop되면 채널이 닫히고 `recv()`는 `None`을 반환한다.

`mpsc::channel(capacity)`는 bounded 채널이다. 버퍼가 가득 차면 `send().await`가 소비자가 공간을 만들 때까지 기다린다. 이 **backpressure**가 무한 메모리 증가를 막아 준다. `unbounded_channel()`은 capacity 제한이 없지만 생산자가 소비자보다 빠르면 메모리가 무한정 늘어날 수 있다. 이 챕터에서는 bounded 채널을 기본으로 사용하고, 채널 종료 조건과 backpressure를 실험으로 확인한다.

## 학습 목표

- mpsc::channel로 Sender/Receiver를 만들고 send/recv로 값을 주고받는다.
- Sender를 clone해 여러 생산자가 하나의 Receiver로 보내게 한다.
- 모든 Sender가 drop되어야 Receiver가 종료된다는 것을 이해한다.
- bounded channel이 가득 차면 send가 대기하는 backpressure를 관찰한다.
- bounded channel로 producer-consumer pipeline을 구성하고 각 단계에서 Sender를 적절히 drop한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 052 | Sender와 Receiver | Beginner | Implementation | 4분 |
| 053 | send와 recv | Beginner | Implementation | 6분 |
| 054 | Multiple Producers | Intermediate | Implementation | 7분 |
| 055 | Sender clone | Intermediate | Implementation | 7분 |
| 056 | 채널 종료와 Drop | Intermediate | Implementation | 7분 |
| 057 | Bounded Channel | Intermediate | Behavioral Experiment | 7분 |
| 058 | Backpressure | Intermediate | Behavioral Experiment | 8분 |
| 059 | Producer-Consumer 시스템 | Advanced | Mini Project | 15분 |

## 참고

Sender를 어딘가에 남겨 두면 채널이 닫히지 않아 Receiver의 recv 루프가 끝나지 않는다. 테스트는 paused 런타임의 timeout을 사용해 이런 종료 실패를 빠르고 결정적으로 검출한다.

## 공식 문서

- [tokio::sync::mpsc](https://docs.rs/tokio/latest/tokio/sync/mpsc/index.html)
- [mpsc::channel](https://docs.rs/tokio/latest/tokio/sync/mpsc/fn.channel.html)
- [Tokio Tutorial - Channels](https://tokio.rs/tokio/tutorial/channels)

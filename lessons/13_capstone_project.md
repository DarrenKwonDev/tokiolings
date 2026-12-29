# Chapter 13. Capstone Project

앞의 12개 챕터에서 배운 개념을 하나의 비동기 거래 시스템으로 통합한다. 실제 거래소 API나 실제 자금은 사용하지 않으며, 모든 데이터는 로컬에서 결정적으로 생성된다. 가격과 수량은 정수(`i64`, `u64`)로만 다룬다.

최종 시스템은 다음 태스크와 채널로 구성된다.

```
MarketDataProducer
   │ broadcast<MarketTick> (market_capacity)
   ├──────────────► RecorderSubscriber
   └──────────────► StrategyTask ── mpsc<Order> (order_capacity, backpressure) ──► OmsTask
                                                                                     │  ▲
                                                         EngineCommand (mpsc)        │  │ EngineEvent (mpsc)
                                                                                     ▼  │
                                                                                MatchingEngineTask
OmsTask ── mpsc<ExecutionReport> ──► ReportCollector
```

- Strategy는 기준가에서 threshold 이상 벗어난 가격에만 주문을 낸다: `price >= ref + threshold`이면 Buy, `price <= ref - threshold`이면 Sell, 둘 다 아니면 관망. 주문 가격은 tick 가격, 수량은 `order_qty`, 주문 id는 1부터 순서대로다.
- OMS는 `price <= 0`, `qty == 0`, 중복 id를 Rejected로 거부하고, 유효한 주문은 Accepted를 낸 뒤 Matching Engine에 제출한다.
- Matching Engine은 price-time priority로 체결하고, 체결마다 Fill 보고를, 남은 수량이 있으면 Rested 보고를 OMS가 내게 한다.
- Order 채널은 bounded mpsc이며 Strategy는 `send().await`로 backpressure를 받아들이므로 주문을 잃지 않는다.
- 종료는 채널 닫힘의 연쇄로 이루어진다: market Sender drop → Strategy/Recorder 종료 → order Sender drop → OMS가 큐를 다 처리한 뒤 Engine에 Shutdown 전송 → Engine이 최종 호수를 reply로 반환 → OMS/Collector 종료. 전체는 10초 timeout으로 보호된다.

이 프로젝트의 목적은 금융 지식이 아니라 **비동기 시스템과 소유권 설계**를 종합적으로 연습하는 것이다.

## 학습 목표

- 결정적인 Mock Market Data 생성기를 구현하고 불변식을 테스트한다.
- broadcast 기반 market data fan-out에서 느린 구독자(Lagged)와 정상 종료를 처리한다.
- bounded order channel과 send().await로 backpressure를 전파해 주문 손실을 막는다.
- OMS와 Matching Engine을 별도 태스크로 분리하고 mpsc/oneshot 프로토콜을 설계한다.
- ExecutionReport 스트림에서 체결을 재구성하고, 채널 닫힘의 연쇄로 graceful shutdown을 구현한다.

## 문제 목록

| ID | 제목 | 난이도 | 유형 | 예상 시간 |
|---|---|---|---|---|
| 096 | Mock Market Data Generator | Intermediate | Implementation | 12분 |
| 097 | Market Data Distribution | Advanced | Mini Project | 18분 |
| 098 | Order Management Task | Advanced | Mini Project | 15분 |
| 099 | Simplified Matching Engine | Challenge | Mini Project | 25분 |
| 100 | Integrated Async Trading System | Capstone | Capstone | 60분 |

## 참고

이 챕터의 테스트는 모두 start_paused 가상 시간과 timeout을 사용한다. 최종 시스템은 외부 네트워크를 전혀 사용하지 않는다.

## 공식 문서

- [Tokio Tutorial - Channels](https://tokio.rs/tokio/tutorial/channels)
- [Tokio Tutorial - Graceful Shutdown](https://tokio.rs/tokio/tutorial/graceful-shutdown)
- [tokio::sync::broadcast](https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html)
- [tokio::sync::mpsc](https://docs.rs/tokio/latest/tokio/sync/mpsc/index.html)

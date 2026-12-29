from ._base import ex

CHAPTER = {
    "code": "13",
    "title": "Capstone Project",
    "dir": "13_capstone_project",
    "summary": "Mock Market Data → Distribution → Strategy → OMS → Matching Engine → Execution Report → Backpressure → Graceful Shutdown",
    "intro": """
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
""",
    "goals": [
        "결정적인 Mock Market Data 생성기를 구현하고 불변식을 테스트한다.",
        "broadcast 기반 market data fan-out에서 느린 구독자(Lagged)와 정상 종료를 처리한다.",
        "bounded order channel과 send().await로 backpressure를 전파해 주문 손실을 막는다.",
        "OMS와 Matching Engine을 별도 태스크로 분리하고 mpsc/oneshot 프로토콜을 설계한다.",
        "ExecutionReport 스트림에서 체결을 재구성하고, 채널 닫힘의 연쇄로 graceful shutdown을 구현한다.",
    ],
    "notes": "이 챕터의 테스트는 모두 start_paused 가상 시간과 timeout을 사용한다. 최종 시스템은 외부 네트워크를 전혀 사용하지 않는다.",
    "docs": [
        ("Tokio Tutorial - Channels", "https://tokio.rs/tokio/tutorial/channels"),
        ("Tokio Tutorial - Graceful Shutdown", "https://tokio.rs/tokio/tutorial/graceful-shutdown"),
        ("tokio::sync::broadcast", "https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html"),
        ("tokio::sync::mpsc", "https://docs.rs/tokio/latest/tokio/sync/mpsc/index.html"),
    ],
}

EXERCISES = [
    ex(
        id="096", slug="mock_market_data_generator", title="Mock Market Data Generator", difficulty="Intermediate", kind="Implementation", time_minutes=12,
        objective="seed 기반 LCG로 결정적인 MarketTick 시퀀스를 생성하고 가격/수량/spread 불변식을 지킨다.",
        theory="시드(seed) 하나로 완전히 재현 가능한 시세를 만들면 테스트와 백테스트가 결정적이 된다. LCG(선형 합동 생성기) state = state * 6364136223846793005 + 1442695040888963407 (wrapping u64)로 난수를 만들고, 각 tick마다 3개의 값을 뽑아 drift(-2..=2), spread(1..=3), qty(1..=1000)를 만든다. mid 가격은 이전 mid에 drift를 더하되 100 아래로 내려가지 않게 clamp한다. bid = mid, ask = mid + spread다. seq는 0부터 시작한다.",
        apis=["wrapping_mul / wrapping_add (LCG)", "i64/u64 정수 연산", "invariants"],
        requirements=["state는 seed에서 시작해 각 호출마다 state = state * 6364136223846793005 + 1442695040888963407 (wrapping)로 갱신하시오.", "초기 mid는 start_price.max(100)이고, 각 tick의 price는 mid + ((r1 % 5) as i64 - 2)를 100 이상으로 clamp한 값이시오.", "bid = price, spread = (r2 % 3) + 1, ask = bid + spread로 두시오.", "qty = ((r3 >> 32) % 1000) + 1로 두시오.", "seq는 0부터 count-1까지 증가시키시오."],
        constraints=["함수 시그니처와 MarketTick 필드를 변경하지 마시오.", "외부 난수 라이브러리나 시각을 사용하지 마시오."],
        tests=["generates_requested_count_and_sequence", "same_seed_is_deterministic", "invariants_hold_for_many_ticks", "handles_zero_count"],
        stub="""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
    pub bid: i64,
    pub ask: i64,
}

pub fn generate_ticks(seed: u64, count: usize, start_price: i64) -> Vec<MarketTick> {
    let _ = (seed, count, start_price);
    todo!()
}
""",
        solution=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
    pub bid: i64,
    pub ask: i64,
}

fn next(state: &mut u64) -> u64 {
    *state = state
        .wrapping_mul(6_364_136_223_846_793_005)
        .wrapping_add(1_442_695_040_888_963_407);
    *state
}

pub fn generate_ticks(seed: u64, count: usize, start_price: i64) -> Vec<MarketTick> {
    let mut state = seed;
    let mut mid = start_price.max(100);
    let mut ticks = Vec::with_capacity(count);
    for seq in 0..count {
        let r1 = next(&mut state);
        let drift = (r1 % 5) as i64 - 2;
        mid = (mid + drift).max(100);

        let r2 = next(&mut state);
        let spread = (r2 % 3) as i64 + 1;

        let r3 = next(&mut state);
        let qty = ((r3 >> 32) % 1000) + 1;

        ticks.push(MarketTick {
            seq: seq as u64,
            price: mid,
            qty,
            bid: mid,
            ask: mid + spread,
        });
    }
    ticks
}
""",
        wrong=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
    pub bid: i64,
    pub ask: i64,
}

fn next(state: &mut u64) -> u64 {
    *state = state
        .wrapping_mul(6_364_136_223_846_793_005)
        .wrapping_add(1_442_695_040_888_963_407);
    *state
}

pub fn generate_ticks(seed: u64, count: usize, start_price: i64) -> Vec<MarketTick> {
    // Wrong: no floor at 100 and spread can exceed 3.
    let mut state = seed;
    let mut mid = start_price;
    let mut ticks = Vec::with_capacity(count);
    for seq in 0..count {
        let r1 = next(&mut state);
        mid += (r1 % 5) as i64 - 2;
        let r2 = next(&mut state);
        let spread = (r2 % 5) as i64 + 1;
        let r3 = next(&mut state);
        let qty = ((r3 >> 32) % 1000) + 1;
        ticks.push(MarketTick {
            seq: seq as u64,
            price: mid,
            qty,
            bid: mid,
            ask: mid + spread,
        });
    }
    ticks
}
""",
        test=r"""
use exercise::{generate_ticks, MarketTick};

fn assert_invariants(ticks: &[MarketTick], count: usize) {
    assert_eq!(ticks.len(), count);
    let mut previous_price = None;
    for (index, tick) in ticks.iter().enumerate() {
        assert_eq!(tick.seq, index as u64);
        assert!(tick.price >= 100, "price below floor: {tick:?}");
        assert!(tick.bid >= 100, "bid below floor: {tick:?}");
        assert!(tick.qty >= 1 && tick.qty <= 1000, "qty out of range: {tick:?}");
        assert_eq!(tick.bid, tick.price);
        let spread = tick.ask - tick.bid;
        assert!((1..=3).contains(&spread), "spread out of range: {tick:?}");
        if let Some(previous) = previous_price {
            let change: i64 = tick.price - previous;
            assert!(change.abs() <= 2, "price moved too far: {change}");
        }
        previous_price = Some(tick.price);
    }
}

#[test]
fn generates_requested_count_and_sequence() {
    let ticks = generate_ticks(7, 5, 250);
    assert_invariants(&ticks, 5);
    let tick = MarketTick { seq: 0, price: 0, qty: 0, bid: 0, ask: 0 };
    let _ = tick; // keep the imported type used
}

#[test]
fn same_seed_is_deterministic() {
    let first = generate_ticks(42, 50, 500);
    let second = generate_ticks(42, 50, 500);
    assert_eq!(first, second);
    assert_ne!(first, generate_ticks(43, 50, 500));
}

#[test]
fn invariants_hold_for_many_ticks() {
    assert_invariants(&generate_ticks(1, 1_000, 100), 1_000);
    assert_invariants(&generate_ticks(999, 1_000, 0), 1_000);
    assert_invariants(&generate_ticks(123, 500, 5), 500);
}

#[test]
fn handles_zero_count() {
    assert!(generate_ticks(1, 0, 100).is_empty());
}
""",
        hints=[
            "LCG는 state = state * A + C (wrapping)로 다음 난수를 만든다. tick마다 r1, r2, r3 세 값을 뽑아 drift/spread/qty를 만든다.",
            "fn next(state: &mut u64) -> u64 { *state = state.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); *state } mid = (mid + ((r1%5) as i64 - 2)).max(100); spread = (r2%3) as i64 + 1; qty = ((r3>>32)%1000)+1.",
            "1) state=seed, mid=start_price.max(100) 2) seq 0..count 반복 3) r1→drift→mid clamp 4) r2→spread 5) r3→qty 6) MarketTick{seq,price:mid,bid:mid,ask:mid+spread,qty} push.",
        ],
        learned="시드 기반 LCG로 재현 가능한 시세를 만들고, 가격 하한·스프레드 범위·수량 범위·연속 가격 변동 폭 같은 불변식을 코드와 테스트로 고정했다.",
        why="같은 seed는 같은 state 시퀀스를 만들고, 각 tick은 이전 mid에 -2..=2 drift를 더한 뒤 100으로 clamp한다. 이 연속성 덕분에 |price_t - price_{t-1}| <= 2가 항상 성립하고, spread는 1..=3, qty는 1..=1000이 된다.",
        compiler="wrapping_mul/add는 디버그 빌드에서도 overflow panic 없이 u64 모듈러 연산을 수행한다. i64로의 변환은 % 결과가 5 미만이므로 안전하다.",
        runtime="순수 함수이므로 런타임이 필요 없다. 실제 시스템에서는 이 함수가 일정 간격으로 호출되어 broadcast 채널로 흘러간다.",
        mistakes=["clamp를 빼서 가격이 100 아래로 내려가는 경우", "sequence를 1부터 시작하는 경우", "spread를 0으로 허용하거나 qty가 0이 되게 하는 경우", "r1/r2/r3를 같은 값으로 재사용해 상관관계를 만드는 경우"],
        real_world="백테스트/시뮬레이션에서 결정적 시세 생성기는 재현성의 기초다. 실제 거래 시스템에서는 이 자리를 거래소 WebSocket 피드가 대신하지만, 테스트 환경에서는 mock generator가 필수다.",
    ),
    ex(
        id="097", slug="market_data_distribution", title="Market Data Distribution", difficulty="Advanced", kind="Mini Project", time_minutes=18,
        objective="broadcast 채널로 빠른 구독자와 느린 구독자에게 시세를 fan-out하고, Lagged/Closed를 정확히 보고한다.",
        theory="broadcast 채널은 fan-out에 적합하지만 느린 구독자는 capacity를 초과하면 오래된 메시지를 잃고 RecvError::Lagged(n)을 받는다. 좋은 구독자는 Lagged를 만나도 중단하지 않고 n을 누적한 뒤 계속 receive한다. Sender가 drop되면 남은 메시지를 모두 읽은 뒤 Closed를 받는다. SubscriberReport에서 received + lagged_messages는 전달된 총 메시지 수와 같아야 한다. 구독자 0은 보낼 수 없으므로 빈 보고서 Vec을 반환한다. subscriber_id 0은 빠른 구독자, 1 이상은 메시지마다 slow_delay_ms만큼 sleep하는 느린 구독자로 모델링한다(가상 시간).",
        apis=["broadcast::channel", "Sender::subscribe", "Receiver::recv", "RecvError::Lagged", "RecvError::Closed", "paused time"],
        requirements=["subscriber_count가 0이면 Ok(vec![])를 반환하시오.", "capacity가 0이면 1로 간주하시오.", "구독자 id 0은 지연 없이, id >= 1은 메시지를 받을 때마다 slow_delay_ms만큼 sleep하시오.", "publisher는 각 quote를 보낸 뒤 publish_interval_ms만큼 sleep하고, 모두 보내면 Sender를 drop하시오.", "구독자는 Ok면 received/last_seq 갱신, Lagged(n)이면 lagged_messages += n 후 계속, Closed면 closed_cleanly=true로 종료하시오.", "모든 구독자 보고서를 subscriber_id 순서로 반환하시오."],
        constraints=["함수 시그니처와 Quote/SubscriberReport 타입을 변경하지 마시오.", "broadcast 채널을 사용하시오."],
        manual_review=["느린 구독자가 Lagged를 받아도 중단하지 않고 누적한 뒤 계속 receive하는지 확인한다."],
        tests=["slow_subscriber_lags_without_losing_accounting", "all_subscribers_keep_up_with_large_buffer", "empty_inputs"],
        stub="""
use std::time::Duration;
use tokio::sync::broadcast;
use tokio::time::sleep;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub seq: u64,
    pub price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriberReport {
    pub subscriber_id: usize,
    pub received: usize,
    pub lagged_messages: u64,
    pub last_seq: Option<u64>,
    pub closed_cleanly: bool,
}

pub async fn distribute(
    quotes: Vec<Quote>,
    subscriber_count: usize,
    capacity: usize,
    publish_interval_ms: u64,
    slow_delay_ms: u64,
) -> Result<Vec<SubscriberReport>, String> {
    let _ = (quotes, subscriber_count, capacity, publish_interval_ms, slow_delay_ms);
    todo!()
}
""",
        solution=r"""
use std::time::Duration;
use tokio::sync::broadcast;
use tokio::time::sleep;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub seq: u64,
    pub price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriberReport {
    pub subscriber_id: usize,
    pub received: usize,
    pub lagged_messages: u64,
    pub last_seq: Option<u64>,
    pub closed_cleanly: bool,
}

pub async fn distribute(
    quotes: Vec<Quote>,
    subscriber_count: usize,
    capacity: usize,
    publish_interval_ms: u64,
    slow_delay_ms: u64,
) -> Result<Vec<SubscriberReport>, String> {
    if subscriber_count == 0 {
        return Ok(Vec::new());
    }
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<Quote>(capacity);

    let mut handles = Vec::with_capacity(subscriber_count);
    for subscriber_id in 0..subscriber_count {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut report = SubscriberReport {
                subscriber_id,
                received: 0,
                lagged_messages: 0,
                last_seq: None,
                closed_cleanly: false,
            };
            loop {
                match rx.recv().await {
                    Ok(quote) => {
                        report.received += 1;
                        report.last_seq = Some(quote.seq);
                        if subscriber_id > 0 && slow_delay_ms > 0 {
                            sleep(Duration::from_millis(slow_delay_ms)).await;
                        }
                    }
                    Err(broadcast::error::RecvError::Lagged(skipped)) => {
                        // Slow subscriber: account for lost messages and keep going.
                        report.lagged_messages += skipped;
                    }
                    Err(broadcast::error::RecvError::Closed) => {
                        report.closed_cleanly = true;
                        break;
                    }
                }
            }
            report
        }));
    }

    for quote in quotes {
        tx.send(quote).map_err(|e| format!("broadcast send failed: {e}"))?;
        if publish_interval_ms > 0 {
            sleep(Duration::from_millis(publish_interval_ms)).await;
        }
    }
    drop(tx);

    let mut reports = Vec::with_capacity(subscriber_count);
    for handle in handles {
        reports.push(handle.await.map_err(|e| format!("subscriber task failed: {e}"))?);
    }
    Ok(reports)
}
""",
        wrong=r"""
use std::time::Duration;
use tokio::sync::broadcast;
use tokio::time::sleep;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub seq: u64,
    pub price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriberReport {
    pub subscriber_id: usize,
    pub received: usize,
    pub lagged_messages: u64,
    pub last_seq: Option<u64>,
    pub closed_cleanly: bool,
}

pub async fn distribute(
    quotes: Vec<Quote>,
    subscriber_count: usize,
    capacity: usize,
    publish_interval_ms: u64,
    slow_delay_ms: u64,
) -> Result<Vec<SubscriberReport>, String> {
    if subscriber_count == 0 {
        return Ok(Vec::new());
    }
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<Quote>(capacity);
    let mut handles = Vec::with_capacity(subscriber_count);
    for subscriber_id in 0..subscriber_count {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut report = SubscriberReport {
                subscriber_id,
                received: 0,
                lagged_messages: 0,
                last_seq: None,
                closed_cleanly: false,
            };
            loop {
                match rx.recv().await {
                    Ok(quote) => {
                        report.received += 1;
                        report.last_seq = Some(quote.seq);
                        if subscriber_id > 0 && slow_delay_ms > 0 {
                            sleep(Duration::from_millis(slow_delay_ms)).await;
                        }
                    }
                    // Wrong: treats lag as fatal and abandons the subscription.
                    Err(broadcast::error::RecvError::Lagged(skipped)) => {
                        report.lagged_messages += skipped;
                        break;
                    }
                    Err(broadcast::error::RecvError::Closed) => {
                        report.closed_cleanly = true;
                        break;
                    }
                }
            }
            report
        }));
    }
    for quote in quotes {
        tx.send(quote).map_err(|e| format!("broadcast send failed: {e}"))?;
        if publish_interval_ms > 0 {
            sleep(Duration::from_millis(publish_interval_ms)).await;
        }
    }
    drop(tx);
    let mut reports = Vec::with_capacity(subscriber_count);
    for handle in handles {
        reports.push(handle.await.map_err(|e| format!("subscriber task failed: {e}"))?);
    }
    Ok(reports)
}
""",
        test=r"""
use exercise::{distribute, Quote};
use std::time::Duration;

fn quotes(count: usize) -> Vec<Quote> {
    (0..count).map(|i| Quote { seq: i as u64, price: 100 + i as i64 }).collect()
}

#[tokio::test(start_paused = true)]
async fn slow_subscriber_lags_without_losing_accounting() {
    let result = tokio::time::timeout(
        Duration::from_secs(5),
        distribute(quotes(10), 2, 2, 10, 100),
    )
    .await
    .expect("distribute timed out")
    .unwrap();
    assert_eq!(result.len(), 2);

    let fast = &result[0];
    assert_eq!(fast.subscriber_id, 0);
    assert_eq!(fast.received, 10);
    assert_eq!(fast.lagged_messages, 0);
    assert_eq!(fast.last_seq, Some(9));
    assert!(fast.closed_cleanly);

    let slow = &result[1];
    assert_eq!(slow.subscriber_id, 1);
    assert!(slow.lagged_messages > 0, "slow subscriber should lag: {slow:?}");
    assert!(slow.received < 10, "slow subscriber cannot have received everything: {slow:?}");
    assert_eq!(
        slow.received as u64 + slow.lagged_messages,
        10,
        "every sent quote must be either received or accounted as lagged: {slow:?}"
    );
    assert_eq!(slow.last_seq, Some(9));
    assert!(slow.closed_cleanly, "subscriber must finish by observing Closed");
}

#[tokio::test(start_paused = true)]
async fn all_subscribers_keep_up_with_large_buffer() {
    let result = tokio::time::timeout(
        Duration::from_secs(5),
        distribute(quotes(5), 3, 64, 5, 0),
    )
    .await
    .expect("distribute timed out")
    .unwrap();
    assert_eq!(result.len(), 3);
    for (id, report) in result.iter().enumerate() {
        assert_eq!(report.subscriber_id, id);
        assert_eq!(report.received, 5);
        assert_eq!(report.lagged_messages, 0);
        assert_eq!(report.last_seq, Some(4));
        assert!(report.closed_cleanly);
    }
}

#[tokio::test(start_paused = true)]
async fn empty_inputs() {
    let no_quotes = tokio::time::timeout(
        Duration::from_secs(5),
        distribute(vec![], 2, 2, 10, 100),
    )
    .await
    .expect("distribute timed out")
    .unwrap();
    assert_eq!(no_quotes.len(), 2);
    for (id, report) in no_quotes.iter().enumerate() {
        assert_eq!(report.subscriber_id, id);
        assert_eq!(report.received, 0);
        assert_eq!(report.lagged_messages, 0);
        assert_eq!(report.last_seq, None);
        assert!(report.closed_cleanly);
    }

    let no_subscribers = tokio::time::timeout(
        Duration::from_secs(5),
        distribute(quotes(3), 0, 2, 10, 10),
    )
    .await
    .expect("distribute timed out")
    .unwrap();
    assert!(no_subscribers.is_empty());
}
""",
        hints=[
            "broadcast Sender의 subscribe()로 구독자별 Receiver를 만들고 각각 태스크로 돌린다. publisher는 보낸 뒤 interval만큼 sleep하고, 모두 보내면 tx를 drop한다.",
            "구독자 루프: match rx.recv().await { Ok(q)=>received+=1,last_seq=Some(q.seq); if id>0 { sleep(slow_delay).await; }, Err(Lagged(n))=>lagged+=n (continue!), Err(Closed)=>{closed=true; break;} }",
            "1) subscriber_count==0 → Ok(vec![]) 2) broadcast::channel(cap.max(1)) 3) 구독자 태스크 spawn 4) publisher: send → sleep(interval) 5) drop(tx) 6) handle await해 reports 반환.",
        ],
        learned="broadcast fan-out에서 느린 구독자는 Lagged(n)을 받지만 중단하지 않고 n을 누적하며 계속 받아야 하며, received + lagged == 전체 메시지 수라는 회계 불변식을 지켜야 한다는 것을 익혔다.",
        why="capacity 2, 발행 간격 10ms, 느린 구독자 지연 100ms이면 느린 구독자는 첫 메시지를 받고 100ms 자는 동안 나머지 메시지가 덮어써져 Lagged(7)을 받는다. 그래도 루프를 계속해 최신 두 메시지를 받고 Closed로 종료한다. received(3)+lagged(7)=10이며 last_seq는 마지막 메시지 9다. 빠른 구독자는 lag 없이 10개를 모두 받는다.",
        compiler="broadcast::Receiver는 Clone이 아니므로 각 태스크에 move한다. RecvError::Lagged(u64)의 값을 누적해야 회계가 맞는다. 태스크 반환 타입 SubscriberReport는 Send다.",
        runtime="broadcast는 capacity 크기의 링 버퍼다. 느린 구독자의 읽기 위치가 덮어써진 만큼 뒤처지면 다음 recv가 Lagged(n)을 반환하고 읽기 위치를 최신으로 당긴다. Sender가 drop되고 버퍼를 다 소비하면 Closed다.",
        mistakes=["Lagged를 받으면 구독을 포기해 closed_cleanly=false가 되는 경우", "Lagged(n)을 무시하고 누적하지 않아 received만 보고하는 경우", "subscriber_count==0일 때 send를 호출해 에러가 나는 경우", "capacity를 작게 두고 느린 구독자를 별도로 두지 않아 테스트가 우연히 통과하는 경우"],
        real_world="시세 fan-out에서 전략/리스크/기록 구독자의 속도가 다를 수 있다. 느린 구독자가 Lagged를 받았을 때 (1) 스냅샷을 다시 받아 재동기화하거나 (2) 연결을 끊거나 (3) 기록만 남기고 계속하는 정책을 명시해야 한다. Chapter 13 최종 시스템에서는 구독자가 뒤처지지 않도록 capacity를 충분히 잡는다.",
    ),
    ex(
        id="098", slug="order_management_task", title="Order Management Task", difficulty="Advanced", kind="Mini Project", time_minutes=15,
        objective="주문 명령 채널을 소유한 OMS 태스크가 신규 주문을 검증하고, OpenOrders/Cancel 명령을 처리하며 ExecutionReport를 발행한다.",
        theory="OMS(Order Management System)는 주문의 수명주기를 관리하는 상태 소유 태스크다. New(Order)를 받으면 가격 > 0, 수량 > 0, id 중복 없음 세 가지를 검증한다. 실패하면 Rejected { order_id, reason }을 발행하고, 성공하면 open 주문 맵에 저장하고 Accepted를 발행한다. Cancel은 해당 id가 열려 있으면 제거하고 reply로 true를 보낸 뒤 Cancelled 보고를 발행한다. 없는 id면 false만 reply하고 아무 보고도 내지 않는다. OpenOrders는 현재 열린 주문을 id 오름차순 Vec으로 reply한다. reports Sender가 닫히면 에러를 반환하고, commands Sender가 모두 drop되면 Ok(())로 종료한다.",
        apis=["mpsc::Receiver<OrderCommand>", "mpsc::Sender<ExecutionReport>", "oneshot::Sender", "BTreeMap", "enum command dispatch"],
        requirements=["New(Order): price <= 0이면 Rejected(reason=\"invalid price\"), qty == 0이면 Rejected(reason=\"invalid qty\"), 이미 열린 id이면 Rejected(reason=\"duplicate id\")를 보내시오.", "유효한 New는 open 맵에 저장하고 Accepted { order_id }를 보내시오.", "Cancel { id, reply }: open에 있으면 제거하고 reply.send(true), Cancelled { order_id }를 보내시오. 없으면 reply.send(false)만 하시오.", "OpenOrders { reply }: open 주문을 id 오름차순 Vec으로 reply.send 하시오.", "commands가 닫히면 Ok(())를 반환하시오. reports 전송 실패는 Err로 반환하시오."],
        constraints=["함수 시그니처와 공개 타입을 변경하지 마시오.", "open 주문은 BTreeMap으로 id 순서를 유지하시오."],
        tests=["valid_orders_and_open_orders", "rejects_invalid_and_duplicate_orders", "cancels_existing_and_missing_orders"],
        stub="""
use std::collections::BTreeMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Cancelled { order_id: u64 },
}

pub enum OrderCommand {
    New(Order),
    Cancel { id: u64, reply: oneshot::Sender<bool> },
    OpenOrders { reply: oneshot::Sender<Vec<Order>> },
}

pub async fn run_oms(
    mut commands: mpsc::Receiver<OrderCommand>,
    reports: mpsc::Sender<ExecutionReport>,
) -> Result<(), String> {
    let _ = (&mut commands, &reports);
    let _: Option<BTreeMap<u64, Order>> = None;
    todo!()
}
""",
        solution=r"""
use std::collections::BTreeMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Cancelled { order_id: u64 },
}

pub enum OrderCommand {
    New(Order),
    Cancel { id: u64, reply: oneshot::Sender<bool> },
    OpenOrders { reply: oneshot::Sender<Vec<Order>> },
}

async fn emit(
    reports: &mpsc::Sender<ExecutionReport>,
    report: ExecutionReport,
) -> Result<(), String> {
    reports
        .send(report)
        .await
        .map_err(|_| "report receiver dropped".to_string())
}

pub async fn run_oms(
    mut commands: mpsc::Receiver<OrderCommand>,
    reports: mpsc::Sender<ExecutionReport>,
) -> Result<(), String> {
    let mut open: BTreeMap<u64, Order> = BTreeMap::new();
    while let Some(command) = commands.recv().await {
        match command {
            OrderCommand::New(order) => {
                let rejection = if order.price <= 0 {
                    Some("invalid price")
                } else if order.qty == 0 {
                    Some("invalid qty")
                } else if open.contains_key(&order.id) {
                    Some("duplicate id")
                } else {
                    None
                };
                if let Some(reason) = rejection {
                    emit(
                        &reports,
                        ExecutionReport::Rejected {
                            order_id: order.id,
                            reason: reason.to_string(),
                        },
                    )
                    .await?;
                    continue;
                }
                let order_id = order.id;
                open.insert(order_id, order);
                emit(&reports, ExecutionReport::Accepted { order_id }).await?;
            }
            OrderCommand::Cancel { id, reply } => {
                let removed = open.remove(&id).is_some();
                let _ = reply.send(removed);
                if removed {
                    emit(&reports, ExecutionReport::Cancelled { order_id: id }).await?;
                }
            }
            OrderCommand::OpenOrders { reply } => {
                let orders: Vec<Order> = open.values().cloned().collect();
                let _ = reply.send(orders);
            }
        }
    }
    Ok(())
}
""",
        wrong=r"""
use std::collections::BTreeMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Cancelled { order_id: u64 },
}

pub enum OrderCommand {
    New(Order),
    Cancel { id: u64, reply: oneshot::Sender<bool> },
    OpenOrders { reply: oneshot::Sender<Vec<Order>> },
}

async fn emit(reports: &mpsc::Sender<ExecutionReport>, report: ExecutionReport) -> Result<(), String> {
    reports.send(report).await.map_err(|_| "report receiver dropped".to_string())
}

pub async fn run_oms(
    mut commands: mpsc::Receiver<OrderCommand>,
    reports: mpsc::Sender<ExecutionReport>,
) -> Result<(), String> {
    let mut open: BTreeMap<u64, Order> = BTreeMap::new();
    while let Some(command) = commands.recv().await {
        match command {
            OrderCommand::New(order) => {
                // Wrong: only checks duplicate ids, accepting non-positive prices and zero qty.
                if open.contains_key(&order.id) {
                    emit(
                        &reports,
                        ExecutionReport::Rejected {
                            order_id: order.id,
                            reason: "duplicate id".to_string(),
                        },
                    )
                    .await?;
                    continue;
                }
                let order_id = order.id;
                open.insert(order_id, order);
                emit(&reports, ExecutionReport::Accepted { order_id }).await?;
            }
            OrderCommand::Cancel { id, reply } => {
                let removed = open.remove(&id).is_some();
                let _ = reply.send(removed);
                if removed {
                    emit(&reports, ExecutionReport::Cancelled { order_id: id }).await?;
                }
            }
            OrderCommand::OpenOrders { reply } => {
                let _ = reply.send(open.values().cloned().collect());
            }
        }
    }
    Ok(())
}
""",
        test=r"""
use exercise::{run_oms, ExecutionReport, Order, OrderCommand, Side};
use std::time::Duration;
use tokio::sync::{mpsc, oneshot};

fn order(id: u64, side: Side, price: i64, qty: u64) -> Order {
    Order { id, side, price, qty }
}

async fn open_orders(tx: &mpsc::Sender<OrderCommand>) -> Vec<Order> {
    let (reply, reply_rx) = oneshot::channel();
    tx.send(OrderCommand::OpenOrders { reply }).await.unwrap();
    reply_rx.await.unwrap()
}

async fn cancel(tx: &mpsc::Sender<OrderCommand>, id: u64) -> bool {
    let (reply, reply_rx) = oneshot::channel();
    tx.send(OrderCommand::Cancel { id, reply }).await.unwrap();
    reply_rx.await.unwrap()
}

async fn finish(
    tx: mpsc::Sender<OrderCommand>,
    task: tokio::task::JoinHandle<Result<(), String>>,
    mut report_rx: mpsc::Receiver<ExecutionReport>,
) -> Vec<ExecutionReport> {
    drop(tx);
    task.await.unwrap().unwrap();
    let mut reports = Vec::new();
    while let Ok(report) = report_rx.try_recv() {
        reports.push(report);
    }
    reports
}

#[tokio::test(start_paused = true)]
async fn valid_orders_and_open_orders() {
    tokio::time::timeout(Duration::from_secs(5), async {
        let (tx, rx) = mpsc::channel(8);
        let (report_tx, report_rx) = mpsc::channel(16);
        let task = tokio::spawn(run_oms(rx, report_tx));
        tx.send(OrderCommand::New(order(2, Side::Buy, 100, 5))).await.unwrap();
        tx.send(OrderCommand::New(order(1, Side::Sell, 101, 3))).await.unwrap();
        let open = open_orders(&tx).await;
        assert_eq!(open, vec![order(1, Side::Sell, 101, 3), order(2, Side::Buy, 100, 5)]);
        let reports = finish(tx, task, report_rx).await;
        assert_eq!(
            reports,
            vec![
                ExecutionReport::Accepted { order_id: 2 },
                ExecutionReport::Accepted { order_id: 1 },
            ]
        );
    })
    .await
    .expect("OMS timed out");
}

#[tokio::test(start_paused = true)]
async fn rejects_invalid_and_duplicate_orders() {
    tokio::time::timeout(Duration::from_secs(5), async {
        let (tx, rx) = mpsc::channel(8);
        let (report_tx, report_rx) = mpsc::channel(16);
        let task = tokio::spawn(run_oms(rx, report_tx));

        tx.send(OrderCommand::New(order(1, Side::Buy, 0, 5))).await.unwrap();
        tx.send(OrderCommand::New(order(1, Side::Buy, 100, 0))).await.unwrap();
        tx.send(OrderCommand::New(order(1, Side::Buy, 100, 5))).await.unwrap();
        tx.send(OrderCommand::New(order(1, Side::Sell, 99, 1))).await.unwrap();

        let open = open_orders(&tx).await;
        assert_eq!(open, vec![order(1, Side::Buy, 100, 5)]);

        let reports = finish(tx, task, report_rx).await;
        assert_eq!(
            reports,
            vec![
                ExecutionReport::Rejected { order_id: 1, reason: "invalid price".to_string() },
                ExecutionReport::Rejected { order_id: 1, reason: "invalid qty".to_string() },
                ExecutionReport::Accepted { order_id: 1 },
                ExecutionReport::Rejected { order_id: 1, reason: "duplicate id".to_string() },
            ]
        );
    })
    .await
    .expect("OMS timed out");
}

#[tokio::test(start_paused = true)]
async fn cancels_existing_and_missing_orders() {
    tokio::time::timeout(Duration::from_secs(5), async {
        let (tx, rx) = mpsc::channel(8);
        let (report_tx, report_rx) = mpsc::channel(16);
        let task = tokio::spawn(run_oms(rx, report_tx));

        tx.send(OrderCommand::New(order(1, Side::Buy, 100, 5))).await.unwrap();
        tx.send(OrderCommand::New(order(2, Side::Sell, 105, 7))).await.unwrap();
        assert!(cancel(&tx, 1).await);
        assert!(!cancel(&tx, 1).await, "second cancel of the same id must return false");
        assert!(!cancel(&tx, 99).await);
        assert_eq!(open_orders(&tx).await, vec![order(2, Side::Sell, 105, 7)]);

        let reports = finish(tx, task, report_rx).await;
        assert_eq!(
            reports,
            vec![
                ExecutionReport::Accepted { order_id: 1 },
                ExecutionReport::Accepted { order_id: 2 },
                ExecutionReport::Cancelled { order_id: 1 },
            ]
        );
    })
    .await
    .expect("OMS timed out");
}
""",
        hints=[
            "open 주문은 BTreeMap<u64, Order>로 두면 OpenOrders에서 values()가 id 오름차순이 된다. New는 가격/수량/중복을 순서대로 검사한다.",
            "New 처리: rejection reason을 Option<&str>로 정한 뒤 Some이면 Rejected 보고 후 continue, None이면 open.insert 후 Accepted. Cancel은 open.remove(&id).is_some()을 reply로 보내고 true일 때만 Cancelled를 보낸다.",
            "1) open = BTreeMap::new() 2) while let Some(cmd) = commands.recv().await 3) New: price<=0→invalid price / qty==0→invalid qty / contains_key→duplicate id / else insert+Accepted 4) Cancel: remove→reply→if removed Cancelled 5) OpenOrders: values cloned reply 6) 루프 종료 시 Ok(()).",
        ],
        learned="OMS 태스크가 명령 채널을 소유하고 주문 검증·상태 저장·보고 발행을 한 곳에서 순차 처리하면, 공유 상태 없이도 주문 수명주기를 일관되게 관리할 수 있다는 것을 익혔다.",
        why="모든 명령이 하나의 mpsc Receiver로 들어오므로 New와 Cancel이 경쟁하지 않는다. BTreeMap은 id 순서를 유지하므로 OpenOrders 응답이 결정적이다. reports Sender를 통해 Accepted/Rejected/Cancelled가 명령 처리 순서대로 발행되고, commands가 닫히면 루프가 끝나 Ok(())가 된다.",
        compiler="OrderCommand는 oneshot::Sender를 포함하므로 Send이며 mpsc로 보낼 수 있다. emit 헬퍼가 reports.send 오류를 String으로 변환해 ?로 전파한다.",
        runtime="명령이 없으면 commands.recv().await에서 Pending으로 기다린다. 보고 채널이 가득 차면 reports.send().await가 backpressure를 걸어 소비자를 기다린다.",
        mistakes=["가격/수량 검증을 빠뜨려 잘못된 주문을 Accepted하는 경우", "중복 id를 검사하지 않아 기존 주문을 덮어쓰는 경우", "Cancel이 실패한 경우에도 Cancelled 보고를 내는 경우", "OpenOrders 응답 순서를 정렬하지 않아 호출자가 순서에 의존하게 되는 경우"],
        real_world="실제 OMS는 여기에 주문 상태 전이(New→Ack→PartiallyFilled→Filled/Cancelled/Rejected), 리스크 한도 검사, 거래소 어댑터 연동이 추가된다. 하지만 그 중심에는 이 문제의 '단일 소유 태스크 + 명령/보고 채널' 구조가 그대로 있다.",
    ),
    ex(
        id="099", slug="simplified_matching_engine", title="Simplified Matching Engine", difficulty="Challenge", kind="Mini Project", time_minutes=25,
        objective="BTreeMap 가격 레벨과 VecDeque 시간 우선순위로 limit order book을 구현하고, maker 가격 체결·부분 체결·취소를 정확히 처리한다.",
        theory="지정가 주문장은 가격 우선, 같은 가격에서는 시간 우선(price-time priority)으로 매칭한다. 매수 호가(bids)는 가장 높은 가격, 매도 호가(asks)는 가장 낮은 가격이 최우선이다. BTreeMap<i64, VecDeque<Order>>를 사용하면 bids는 next_back(), asks는 next()로 최우선 가격을 O(log n)에 찾고, VecDeque 앞쪽이 가장 먼저 들어온 주문이다. 새 주문(taker)이 반대편 최우선 가격과 교차하면(maker 가격 <= buy limit 또는 maker 가격 >= sell limit) 체결한다. 체결 가격은 항상 maker의 가격이고, 수량은 둘 중 작은 쪽이다. maker가 부분 체결되면 남은 수량으로 가격 레벨 맨 앞에 남고, taker가 부분 체결되면 남은 수량이 자신의 limit 가격으로 호가에 들어간다. 수량 0인 주문은 아무것도 하지 않는다.",
        apis=["BTreeMap<i64, VecDeque<Order>>", "BTreeMap::keys().next_back()", "VecDeque::pop_front/push_front/push_back", "price-time priority", "maker price execution"],
        requirements=["OrderBook::new, submit, best_bid, best_ask, open_orders, cancel을 구현하시오.", "submit은 교차하는 반대편 최우선 호가부터 price-time 우선순위로 체결하고, 체결 가격은 maker의 가격으로 기록하시오.", "체결 후 남은 taker 수량은 자신의 limit 가격으로 호가에 추가하시오.", "체결된 maker가 부분 수량을 남기면 같은 가격 레벨의 맨 앞에 남기시오.", "qty == 0인 주문은 체결/호가 등록 없이 MatchResult { trades: [], remaining_qty: 0 }을 반환하시오.", "cancel(id)은 해당 주문을 찾아 제거해 Some(order)를 반환하고, 없으면 None을 반환하시오."],
        constraints=["공개 타입과 메서드 시그니처를 변경하지 마시오.", "unsafe를 사용하지 마시오."],
        tests=["rests_non_crossing_orders", "matches_at_maker_price_and_rests_remainder", "respects_price_time_priority", "handles_sell_side_cancel_and_zero_qty"],
        stub="""
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MatchResult {
    pub trades: Vec<Trade>,
    pub remaining_qty: u64,
}

pub struct OrderBook {
    _private: (),
}

impl OrderBook {
    pub fn new() -> Self {
        todo!()
    }

    pub fn submit(&mut self, order: Order) -> MatchResult {
        let _ = order;
        todo!()
    }

    pub fn best_bid(&self) -> Option<i64> {
        todo!()
    }

    pub fn best_ask(&self) -> Option<i64> {
        todo!()
    }

    pub fn open_orders(&self) -> usize {
        todo!()
    }

    pub fn cancel(&mut self, id: u64) -> Option<Order> {
        let _ = id;
        todo!()
    }
}
""",
        solution=r"""
use std::collections::{BTreeMap, VecDeque};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MatchResult {
    pub trades: Vec<Trade>,
    pub remaining_qty: u64,
}

#[derive(Default)]
pub struct OrderBook {
    bids: BTreeMap<i64, VecDeque<Order>>,
    asks: BTreeMap<i64, VecDeque<Order>>,
}

impl OrderBook {
    pub fn new() -> Self {
        Self::default()
    }

    fn book_mut(&mut self, side: Side) -> &mut BTreeMap<i64, VecDeque<Order>> {
        match side {
            Side::Buy => &mut self.bids,
            Side::Sell => &mut self.asks,
        }
    }

    fn best_price(&self, side: Side) -> Option<i64> {
        match side {
            // Highest bid wins.
            Side::Buy => self.bids.keys().next_back().copied(),
            // Lowest ask wins.
            Side::Sell => self.asks.keys().next().copied(),
        }
    }

    fn crosses(taker_side: Side, taker_limit: i64, maker_price: i64) -> bool {
        match taker_side {
            Side::Buy => taker_limit >= maker_price,
            Side::Sell => taker_limit <= maker_price,
        }
    }

    pub fn submit(&mut self, order: Order) -> MatchResult {
        let mut remaining = order.qty;
        let mut trades = Vec::new();
        if remaining == 0 {
            return MatchResult { trades, remaining_qty: 0 };
        }

        let resting_side = match order.side {
            Side::Buy => Side::Sell,
            Side::Sell => Side::Buy,
        };

        while remaining > 0 {
            let Some(best_price) = self.best_price(resting_side) else {
                break;
            };
            if !Self::crosses(order.side, order.price, best_price) {
                break;
            }

            let maker = {
                let book = self.book_mut(resting_side);
                let level = book
                    .get_mut(&best_price)
                    .expect("best price level must exist");
                let maker = level.pop_front().expect("price level must be non-empty");
                if level.is_empty() {
                    book.remove(&best_price);
                }
                maker
            };

            let fill_qty = remaining.min(maker.qty);
            trades.push(Trade {
                taker_id: order.id,
                maker_id: maker.id,
                // Execution happens at the resting maker's price, not the taker's limit.
                price: maker.price,
                qty: fill_qty,
            });
            remaining -= fill_qty;

            let maker_leftover = maker.qty - fill_qty;
            if maker_leftover > 0 {
                let mut resting = maker;
                resting.qty = maker_leftover;
                // Time priority: the partially filled maker stays at the front.
                self.book_mut(resting_side)
                    .entry(best_price)
                    .or_default()
                    .push_front(resting);
            }
        }

        if remaining > 0 {
            let resting = Order {
                id: order.id,
                side: order.side,
                price: order.price,
                qty: remaining,
            };
            self.book_mut(order.side)
                .entry(order.price)
                .or_default()
                .push_back(resting);
        }

        MatchResult {
            trades,
            remaining_qty: remaining,
        }
    }

    pub fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    pub fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    pub fn open_orders(&self) -> usize {
        self.bids.values().map(VecDeque::len).sum::<usize>()
            + self.asks.values().map(VecDeque::len).sum::<usize>()
    }

    pub fn cancel(&mut self, id: u64) -> Option<Order> {
        for side in [Side::Buy, Side::Sell] {
            let book = self.book_mut(side);
            let mut removed = None;
            let mut empty_price = None;
            for (price, level) in book.iter_mut() {
                if let Some(position) = level.iter().position(|order| order.id == id) {
                    removed = level.remove(position);
                    if level.is_empty() {
                        empty_price = Some(*price);
                    }
                    break;
                }
            }
            if let Some(price) = empty_price {
                book.remove(&price);
            }
            if removed.is_some() {
                return removed;
            }
        }
        None
    }
}
""",
        wrong=r"""
use std::collections::{BTreeMap, VecDeque};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MatchResult {
    pub trades: Vec<Trade>,
    pub remaining_qty: u64,
}

#[derive(Default)]
pub struct OrderBook {
    bids: BTreeMap<i64, VecDeque<Order>>,
    asks: BTreeMap<i64, VecDeque<Order>>,
}

impl OrderBook {
    pub fn new() -> Self {
        Self::default()
    }

    fn book_mut(&mut self, side: Side) -> &mut BTreeMap<i64, VecDeque<Order>> {
        match side {
            Side::Buy => &mut self.bids,
            Side::Sell => &mut self.asks,
        }
    }

    fn best_price(&self, side: Side) -> Option<i64> {
        match side {
            Side::Buy => self.bids.keys().next_back().copied(),
            Side::Sell => self.asks.keys().next().copied(),
        }
    }

    fn crosses(taker_side: Side, taker_limit: i64, maker_price: i64) -> bool {
        match taker_side {
            Side::Buy => taker_limit >= maker_price,
            Side::Sell => taker_limit <= maker_price,
        }
    }

    pub fn submit(&mut self, order: Order) -> MatchResult {
        let mut remaining = order.qty;
        let mut trades = Vec::new();
        if remaining == 0 {
            return MatchResult { trades, remaining_qty: 0 };
        }
        let resting_side = match order.side {
            Side::Buy => Side::Sell,
            Side::Sell => Side::Buy,
        };
        while remaining > 0 {
            let Some(best_price) = self.best_price(resting_side) else {
                break;
            };
            if !Self::crosses(order.side, order.price, best_price) {
                break;
            }
            let maker = {
                let book = self.book_mut(resting_side);
                let level = book.get_mut(&best_price).expect("best price level must exist");
                let maker = level.pop_front().expect("price level must be non-empty");
                if level.is_empty() {
                    book.remove(&best_price);
                }
                maker
            };
            let fill_qty = remaining.min(maker.qty);
            trades.push(Trade {
                taker_id: order.id,
                maker_id: maker.id,
                // Wrong: executes at the taker's limit price instead of the maker's price.
                price: order.price,
                qty: fill_qty,
            });
            remaining -= fill_qty;
            let maker_leftover = maker.qty - fill_qty;
            if maker_leftover > 0 {
                let mut resting = maker;
                resting.qty = maker_leftover;
                self.book_mut(resting_side).entry(best_price).or_default().push_front(resting);
            }
        }
        if remaining > 0 {
            let resting = Order { id: order.id, side: order.side, price: order.price, qty: remaining };
            self.book_mut(order.side).entry(order.price).or_default().push_back(resting);
        }
        MatchResult { trades, remaining_qty: remaining }
    }

    pub fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    pub fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    pub fn open_orders(&self) -> usize {
        self.bids.values().map(VecDeque::len).sum::<usize>()
            + self.asks.values().map(VecDeque::len).sum::<usize>()
    }

    pub fn cancel(&mut self, id: u64) -> Option<Order> {
        for side in [Side::Buy, Side::Sell] {
            let book = self.book_mut(side);
            let mut removed = None;
            let mut empty_price = None;
            for (price, level) in book.iter_mut() {
                if let Some(position) = level.iter().position(|order| order.id == id) {
                    removed = level.remove(position);
                    if level.is_empty() {
                        empty_price = Some(*price);
                    }
                    break;
                }
            }
            if let Some(price) = empty_price {
                book.remove(&price);
            }
            if removed.is_some() {
                return removed;
            }
        }
        None
    }
}
""",
        test=r"""
use exercise::{MatchResult, Order, OrderBook, Side, Trade};

fn order(id: u64, side: Side, price: i64, qty: u64) -> Order {
    Order { id, side, price, qty }
}

fn trade(taker_id: u64, maker_id: u64, price: i64, qty: u64) -> Trade {
    Trade { taker_id, maker_id, price, qty }
}

#[test]
fn rests_non_crossing_orders() {
    let mut book = OrderBook::new();
    assert_eq!(book.best_bid(), None);
    assert_eq!(book.best_ask(), None);
    assert_eq!(book.open_orders(), 0);

    let result = book.submit(order(1, Side::Buy, 100, 10));
    assert_eq!(result, MatchResult { trades: vec![], remaining_qty: 10 });
    let result = book.submit(order(2, Side::Sell, 101, 10));
    assert_eq!(result, MatchResult { trades: vec![], remaining_qty: 10 });
    assert_eq!(book.best_bid(), Some(100));
    assert_eq!(book.best_ask(), Some(101));
    assert_eq!(book.open_orders(), 2);
}

#[test]
fn matches_at_maker_price_and_rests_remainder() {
    let mut book = OrderBook::new();
    book.submit(order(1, Side::Sell, 99, 4));
    let result = book.submit(order(2, Side::Buy, 101, 10));
    assert_eq!(
        result,
        MatchResult { trades: vec![trade(2, 1, 99, 4)], remaining_qty: 6 }
    );
    assert_eq!(book.best_ask(), None);
    assert_eq!(book.best_bid(), Some(101), "remaining buy should rest at its limit");
    assert_eq!(book.open_orders(), 1);

    let cancelled = book.cancel(2).expect("resting remainder should be cancellable");
    assert_eq!(cancelled.qty, 6);
    assert_eq!(book.best_bid(), None);
    assert_eq!(book.open_orders(), 0);
}

#[test]
fn respects_price_time_priority() {
    let mut book = OrderBook::new();
    book.submit(order(1, Side::Sell, 100, 2)); // earlier at 100
    book.submit(order(2, Side::Sell, 100, 3)); // later at 100
    book.submit(order(3, Side::Sell, 99, 1)); // better price

    let result = book.submit(order(4, Side::Buy, 100, 5));
    assert_eq!(
        result,
        MatchResult {
            trades: vec![trade(4, 3, 99, 1), trade(4, 1, 100, 2), trade(4, 2, 100, 2)],
            remaining_qty: 0,
        }
    );
    assert_eq!(book.best_ask(), Some(100));
    assert_eq!(book.open_orders(), 1, "maker 2 has 1 unit left");
    let remaining = book.cancel(2).unwrap();
    assert_eq!(remaining.qty, 1);
    assert_eq!(book.best_ask(), None);
}

#[test]
fn handles_sell_side_cancel_and_zero_qty() {
    let mut book = OrderBook::new();
    let zero = book.submit(order(10, Side::Buy, 100, 0));
    assert_eq!(zero, MatchResult { trades: vec![], remaining_qty: 0 });
    assert_eq!(book.open_orders(), 0);

    book.submit(order(1, Side::Buy, 100, 2));
    book.submit(order(2, Side::Buy, 100, 2));
    book.submit(order(3, Side::Buy, 99, 1));

    let result = book.submit(order(4, Side::Sell, 98, 4));
    assert_eq!(
        result,
        MatchResult {
            trades: vec![trade(4, 1, 100, 2), trade(4, 2, 100, 2)],
            remaining_qty: 0,
        }
    );
    assert_eq!(book.best_bid(), Some(99));
    assert_eq!(book.open_orders(), 1);
    assert_eq!(book.best_ask(), None);

    let removed = book.cancel(3).expect("third bid should still be open");
    assert_eq!(removed.id, 3);
    assert_eq!(book.best_bid(), None);
    assert!(book.cancel(999).is_none());
}
""",
        hints=[
            "bids는 BTreeMap<i64, VecDeque<Order>>에서 next_back()이 최고가, asks는 next()가 최저가다. taker가 반대편 최우선 가격과 교차하면 VecDeque 앞의 maker를 꺼내 체결한다.",
            "체결 수량 = min(remaining, maker.qty), 체결 가격 = maker.price. maker가 남으면 같은 가격 레벨 맨 앞에 push_front, taker가 남으면 루프 종료 후 자신의 side/price에 push_back한다. 레벨이 비면 BTreeMap에서 제거한다.",
            "1) remaining=order.qty, trades=vec![] 2) 반대편 best_price가 교차하는 동안: maker pop_front → Trade{taker_id, maker_id, price: maker.price, qty: fill} → remaining/fill 갱신 → maker leftover면 push_front 3) remaining>0이면 자기 호가에 push_back 4) MatchResult 반환.",
        ],
        learned="BTreeMap과 VecDeque로 가격 우선·시간 우선 order book을 구현하고, maker 가격 체결·부분 체결 잔량 처리·취소가 정확히 맞물려야 한다는 것을 익혔다.",
        why="asks의 next()는 최저 매도가, bids의 next_back()은 최고 매수가를 준다. VecDeque pop_front는 같은 가격에서 가장 먼저 들어온 주문을 꺼낸다. 체결 가격은 maker.price이므로 매수자가 101을 제시해도 99에 팔려는 maker와는 99에 체결된다. 남은 taker 수량은 자신의 limit 가격으로 호가에 남고, 부분 체결된 maker는 시간 우선순위를 유지해 맨 앞에 남는다.",
        compiler="book_mut으로 side에 따라 &mut BTreeMap을 고르고, 레벨을 pop한 뒤 borrow가 끝난 다음 BTreeMap에서 빈 레벨을 제거한다. cancel은 iter_mut로 위치를 찾은 뒤 루프 밖에서 빈 가격 레벨을 제거한다.",
        runtime="순수 동기 자료구조이므로 런타임이 필요 없다. 실제 매칭 엔진 태스크 안에서 이 OrderBook을 소유하고 명령 채널로 submit/cancel을 호출한다.",
        mistakes=["체결 가격을 taker의 limit 가격으로 기록하는 경우", "같은 가격에서 나중에 들어온 주문을 먼저 체결하는 경우(LIFO)", "maker 부분 체결 잔량을 push_back해 시간 우선순위를 잃는 경우", "빈 가격 레벨을 BTreeMap에 남겨 best_bid/best_ask가 잘못된 가격을 가리키는 경우", "qty 0 주문을 호가에 넣어 open_orders가 늘어나는 경우"],
        real_world="실제 거래소 매칭 엔진은 여기에 시장가/조건부 주문, self-trade prevention, IOC/FOK, 체결 통보, 스냅샷/복구, 결정적 지연 모델 등이 추가된다. 하지만 핵심인 price-time priority order book은 이 구조와 동일하다.",
    ),
]


# ---------------------------------------------------------------------------
# Exercise 100: Integrated Async Trading System
# The solution is written once and the wrong variant is derived by replacing the
# two lines that implement the backpressure policy (drop instead of await).
# ---------------------------------------------------------------------------

SOLUTION_100 = r"""
use std::collections::{BTreeMap, HashSet, VecDeque};
use tokio::sync::{broadcast, mpsc, oneshot};
use tokio::time::{timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Fill { order_id: u64, maker_order_id: u64, price: i64, qty: u64 },
    Rested { order_id: u64, remaining: u64 },
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SystemConfig {
    pub reference_price: i64,
    pub threshold: i64,
    pub order_qty: u64,
    pub market_capacity: usize,
    pub order_capacity: usize,
}

#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct TradingSummary {
    pub ticks_processed: usize,
    pub market_prices: Vec<i64>,
    pub orders_submitted: usize,
    pub orders_rejected: usize,
    pub reports: Vec<ExecutionReport>,
    pub trades: Vec<Trade>,
    pub final_best_bid: Option<i64>,
    pub final_best_ask: Option<i64>,
    pub open_orders: usize,
    pub subscribers_completed: usize,
}

// ----- internal matching engine -------------------------------------------

struct MatchResult {
    trades: Vec<Trade>,
    remaining_qty: u64,
}

#[derive(Default)]
struct OrderBook {
    bids: BTreeMap<i64, VecDeque<Order>>,
    asks: BTreeMap<i64, VecDeque<Order>>,
}

impl OrderBook {
    fn new() -> Self {
        Self::default()
    }

    fn book_mut(&mut self, side: Side) -> &mut BTreeMap<i64, VecDeque<Order>> {
        match side {
            Side::Buy => &mut self.bids,
            Side::Sell => &mut self.asks,
        }
    }

    fn best_price(&self, side: Side) -> Option<i64> {
        match side {
            Side::Buy => self.bids.keys().next_back().copied(),
            Side::Sell => self.asks.keys().next().copied(),
        }
    }

    fn crosses(taker_side: Side, taker_limit: i64, maker_price: i64) -> bool {
        match taker_side {
            Side::Buy => taker_limit >= maker_price,
            Side::Sell => taker_limit <= maker_price,
        }
    }

    fn submit(&mut self, order: Order) -> MatchResult {
        let mut remaining = order.qty;
        let mut trades = Vec::new();
        if remaining == 0 {
            return MatchResult { trades, remaining_qty: 0 };
        }
        let resting_side = match order.side {
            Side::Buy => Side::Sell,
            Side::Sell => Side::Buy,
        };
        while remaining > 0 {
            let Some(best_price) = self.best_price(resting_side) else {
                break;
            };
            if !Self::crosses(order.side, order.price, best_price) {
                break;
            }
            let maker = {
                let book = self.book_mut(resting_side);
                let level = book.get_mut(&best_price).expect("best level exists");
                let maker = level.pop_front().expect("level is non-empty");
                if level.is_empty() {
                    book.remove(&best_price);
                }
                maker
            };
            let fill_qty = remaining.min(maker.qty);
            trades.push(Trade {
                taker_id: order.id,
                maker_id: maker.id,
                price: maker.price,
                qty: fill_qty,
            });
            remaining -= fill_qty;
            let leftover = maker.qty - fill_qty;
            if leftover > 0 {
                let mut resting = maker;
                resting.qty = leftover;
                self.book_mut(resting_side)
                    .entry(best_price)
                    .or_default()
                    .push_front(resting);
            }
        }
        if remaining > 0 {
            let resting = Order {
                id: order.id,
                side: order.side,
                price: order.price,
                qty: remaining,
            };
            self.book_mut(order.side)
                .entry(order.price)
                .or_default()
                .push_back(resting);
        }
        MatchResult { trades, remaining_qty: remaining }
    }

    fn best_bid(&self) -> Option<i64> {
        self.best_price(Side::Buy)
    }

    fn best_ask(&self) -> Option<i64> {
        self.best_price(Side::Sell)
    }

    fn open_orders(&self) -> usize {
        self.bids.values().map(VecDeque::len).sum::<usize>()
            + self.asks.values().map(VecDeque::len).sum::<usize>()
    }
}

// ----- internal task protocol ---------------------------------------------

#[derive(Debug)]
struct EngineSnapshot {
    best_bid: Option<i64>,
    best_ask: Option<i64>,
    open_orders: usize,
}

enum EngineCommand {
    Submit(Order),
    Shutdown { reply: oneshot::Sender<EngineSnapshot> },
}

struct EngineEvent {
    order_id: u64,
    result: MatchResult,
}

// ----- public entry point --------------------------------------------------

pub async fn run_trading_system(
    ticks: Vec<MarketTick>,
    config: SystemConfig,
) -> Result<TradingSummary, String> {
    timeout(Duration::from_secs(10), run_inner(ticks, config))
        .await
        .map_err(|_| "trading system shutdown timed out".to_string())?
}

async fn run_inner(ticks: Vec<MarketTick>, config: SystemConfig) -> Result<TradingSummary, String> {
    if config.threshold <= 0 {
        return Err("invalid config: threshold must be positive".to_string());
    }
    if config.order_qty == 0 {
        return Err("invalid config: order_qty must be positive".to_string());
    }
    if config.reference_price <= 0 {
        return Err("invalid config: reference_price must be positive".to_string());
    }

    // Keep enough market-data buffer that the strategy never lags in this system.
    let market_capacity = ticks.len().max(config.market_capacity).max(1);
    let order_capacity = config.order_capacity.max(1);

    let (market_tx, _) = broadcast::channel::<MarketTick>(market_capacity);
    let (order_tx, mut order_rx) = mpsc::channel::<Order>(order_capacity);
    let (report_tx, mut report_rx) = mpsc::channel::<ExecutionReport>(order_capacity.max(8));
    let (engine_cmd_tx, mut engine_cmd_rx) = mpsc::channel::<EngineCommand>(1);
    let (engine_event_tx, engine_event_rx) = mpsc::channel::<EngineEvent>(1);

    // Execution report collector: ends when OMS drops report_tx.
    let collector = tokio::spawn(async move {
        let mut reports = Vec::new();
        while let Some(report) = report_rx.recv().await {
            reports.push(report);
        }
        reports
    });

    // Market data subscriber #1: recorder.
    let mut recorder_rx = market_tx.subscribe();
    let recorder = tokio::spawn(async move {
        let mut prices = Vec::new();
        loop {
            match recorder_rx.recv().await {
                Ok(tick) => prices.push(tick.price),
                Err(broadcast::error::RecvError::Lagged(_)) => {}
                Err(broadcast::error::RecvError::Closed) => break,
            }
        }
        prices
    });

    // Market data subscriber #2: strategy. It owns the only order Sender.
    let mut strategy_rx = market_tx.subscribe();
    let strategy_config = config.clone();
    let strategy = tokio::spawn(async move {
        let mut next_id = 1u64;
        let mut submitted = 0usize;
        loop {
            match strategy_rx.recv().await {
                Ok(tick) => {
                    let side = if tick.price
                        >= strategy_config.reference_price + strategy_config.threshold
                    {
                        Some(Side::Buy)
                    } else if tick.price
                        <= strategy_config.reference_price - strategy_config.threshold
                    {
                        Some(Side::Sell)
                    } else {
                        None
                    };
                    if let Some(side) = side {
                        let order = Order {
                            id: next_id,
                            side,
                            price: tick.price,
                            qty: strategy_config.order_qty,
                        };
                        next_id += 1;
                        // Backpressure: if OMS is behind, wait for queue capacity.
                        order_tx
                            .send(order)
                            .await
                            .map_err(|_| "OMS stopped".to_string())?;
                        submitted += 1;
                    }
                }
                Err(broadcast::error::RecvError::Lagged(_)) => {
                    return Err("strategy market data subscriber lagged".to_string());
                }
                Err(broadcast::error::RecvError::Closed) => break,
            }
        }
        // order_tx drops here, closing the OMS input channel.
        Ok::<usize, String>(submitted)
    });

    // Matching engine task: owns the order book.
    let engine_task = tokio::spawn(async move {
        let mut book = OrderBook::new();
        while let Some(command) = engine_cmd_rx.recv().await {
            match command {
                EngineCommand::Submit(order) => {
                    let order_id = order.id;
                    let result = book.submit(order);
                    if engine_event_tx
                        .send(EngineEvent { order_id, result })
                        .await
                        .is_err()
                    {
                        break;
                    }
                }
                EngineCommand::Shutdown { reply } => {
                    let _ = reply.send(EngineSnapshot {
                        best_bid: book.best_bid(),
                        best_ask: book.best_ask(),
                        open_orders: book.open_orders(),
                    });
                    break;
                }
            }
        }
    });

    // OMS task: validates orders, talks to the engine, emits reports.
    let oms = tokio::spawn(async move {
        let mut seen_ids = HashSet::new();
        let mut rejected = 0usize;
        let mut engine_event_rx = engine_event_rx;
        while let Some(order) = order_rx.recv().await {
            let order_id = order.id;
            let rejection = if order.price <= 0 {
                Some("invalid price")
            } else if order.qty == 0 {
                Some("invalid qty")
            } else if !seen_ids.insert(order_id) {
                Some("duplicate id")
            } else {
                None
            };
            if let Some(reason) = rejection {
                rejected += 1;
                report_tx
                    .send(ExecutionReport::Rejected {
                        order_id,
                        reason: reason.to_string(),
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
                continue;
            }

            report_tx
                .send(ExecutionReport::Accepted { order_id })
                .await
                .map_err(|_| "report collector stopped".to_string())?;

            engine_cmd_tx
                .send(EngineCommand::Submit(order))
                .await
                .map_err(|_| "engine stopped".to_string())?;
            let event = engine_event_rx
                .recv()
                .await
                .ok_or_else(|| "engine stopped before sending result".to_string())?;
            if event.order_id != order_id {
                return Err("engine event order mismatch".to_string());
            }
            for trade in &event.result.trades {
                report_tx
                    .send(ExecutionReport::Fill {
                        order_id,
                        maker_order_id: trade.maker_id,
                        price: trade.price,
                        qty: trade.qty,
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
            }
            if event.result.remaining_qty > 0 {
                report_tx
                    .send(ExecutionReport::Rested {
                        order_id,
                        remaining: event.result.remaining_qty,
                    })
                    .await
                    .map_err(|_| "report collector stopped".to_string())?;
            }
        }

        // All order senders are gone. Ask the engine for a final snapshot, then exit.
        let (reply_tx, reply_rx) = oneshot::channel();
        engine_cmd_tx
            .send(EngineCommand::Shutdown { reply: reply_tx })
            .await
            .map_err(|_| "engine stopped before shutdown".to_string())?;
        drop(engine_cmd_tx);
        let snapshot = reply_rx
            .await
            .map_err(|_| "engine dropped shutdown reply".to_string())?;
        // report_tx drops here, closing the collector.
        Ok::<(usize, EngineSnapshot), String>((rejected, snapshot))
    });

    // Market data producer. Yielding between ticks lets subscribers run as data arrives.
    for tick in ticks {
        if market_tx.send(tick).is_err() {
            break;
        }
        tokio::task::yield_now().await;
    }
    drop(market_tx);

    let submitted = strategy
        .await
        .map_err(|e| format!("strategy task failed: {e}"))??;
    let (rejected, snapshot) = oms.await.map_err(|e| format!("OMS task failed: {e}"))??;
    engine_task
        .await
        .map_err(|e| format!("engine task failed: {e}"))?;
    let market_prices = recorder
        .await
        .map_err(|e| format!("recorder task failed: {e}"))?;
    let reports = collector
        .await
        .map_err(|e| format!("collector task failed: {e}"))?;

    let trades: Vec<Trade> = reports
        .iter()
        .filter_map(|report| match report {
            ExecutionReport::Fill {
                order_id,
                maker_order_id,
                price,
                qty,
            } => Some(Trade {
                taker_id: *order_id,
                maker_id: *maker_order_id,
                price: *price,
                qty: *qty,
            }),
            _ => None,
        })
        .collect();

    Ok(TradingSummary {
        ticks_processed: market_prices.len(),
        market_prices,
        orders_submitted: submitted,
        orders_rejected: rejected,
        reports,
        trades,
        final_best_bid: snapshot.best_bid,
        final_best_ask: snapshot.best_ask,
        open_orders: snapshot.open_orders,
        // Recorder and strategy both observed a clean Closed after draining.
        subscribers_completed: 2,
    })
}
""".strip()

_SEND_BLOCK = '''                        order_tx
                            .send(order)
                            .await
                            .map_err(|_| "OMS stopped".to_string())?;
                        submitted += 1;'''
_WRONG_SEND_BLOCK = '''                        // Wrong overload policy: drop the order if the bounded
                        // queue is full instead of awaiting capacity.
                        if order_tx.try_send(order).is_ok() {
                            submitted += 1;
                        }'''
_YIELD_LINE = "        tokio::task::yield_now().await;\n"

assert _SEND_BLOCK in SOLUTION_100
assert _YIELD_LINE in SOLUTION_100
WRONG_100 = SOLUTION_100.replace(_SEND_BLOCK, _WRONG_SEND_BLOCK).replace(_YIELD_LINE, "")
assert WRONG_100 != SOLUTION_100

EXERCISES.append(
    ex(
        id="100", slug="integrated_async_trading_system", title="Integrated Async Trading System", difficulty="Capstone", kind="Capstone", time_minutes=60,
        objective="Market Data Producer부터 Strategy, OMS, Matching Engine, Execution Report, Backpressure, Graceful Shutdown까지 하나의 비동기 거래 시스템으로 통합한다.",
        theory="최종 시스템은 다섯 개의 장기 실행 태스크(recorder, strategy, OMS, matching engine, report collector)와 데이터 생성 루프로 구성된다. 시세는 broadcast로 fan-out되고, 전략은 기준가 대비 threshold를 벗어난 tick에만 주문을 낸다(위로 벗어나면 Buy, 아래로 벗어나면 Sell). 주문은 capacity가 제한된 mpsc로 OMS에 전달되며, 전략은 send().await로 backpressure를 받아 주문을 잃지 않는다. OMS는 가격/수량/중복 id를 검증하고 engine command 채널과 engine event 채널로 matching engine과 대화하며 Fill/Rested 보고를 report collector로 보낸다. 종료는 명시적 shutdown 메시지가 아니라 Sender drop의 연쇄다: market_tx drop → strategy가 order_tx를 drop → OMS가 남은 주문을 모두 처리한 뒤 Engine에 Shutdown을 보내 최종 호수 스냅샷을 받음 → report_tx drop → collector 종료. 전체는 run_trading_system의 10초 timeout으로 감싸 deadlock을 Err로 바꾼다.",
        apis=["broadcast::channel", "mpsc::channel + send().await backpressure", "tokio::spawn", "oneshot reply", "tokio::select! (내부 select 아님, 채널 종료의 연쇄)", "tokio::time::timeout", "graceful shutdown via Sender drop"],
        requirements=["SystemConfig의 threshold, order_qty, reference_price가 0 이하이면 Err를 반환하시오.", "MarketTick을 broadcast로 fan-out하고, recorder와 strategy 두 구독자가 모두 정상 종료해야 하시오.", "Strategy: price >= reference_price + threshold이면 Buy, price <= reference_price - threshold이면 Sell 주문을 id 1부터 순서대로 생성해 bounded order 채널에 send().await로 보내시오. 주문 가격은 tick.price, 수량은 order_qty다.", "OMS: price <= 0, qty == 0, 중복 id를 Rejected로 거부하고, 유효 주문은 Accepted 후 engine에 제출해 Fill/Rested 보고를 내시오.", "Matching Engine: price-time priority로 체결하고 체결 가격은 maker 가격, 남은 taker 수량은 호가에 rest시키시오.", "종료 시 order 채널이 닫히면 OMS가 engine에 Shutdown을 보내 최종 best_bid/best_ask/open_orders를 받아 summary에 포함하시오.", "TradingSummary의 ticks_processed, market_prices, orders_submitted, orders_rejected, reports, trades, final_best_bid, final_best_ask, open_orders, subscribers_completed를 정확히 채우시오."],
        constraints=["공개 타입과 함수 시그니처를 변경하지 마시오.", "외부 네트워크, 실제 거래소 API, 실제 자금을 사용하지 마시오.", "bounded order channel에서 주문을 버리지 마시오."],
        manual_review=["Strategy가 order_tx.send(order).await로 backpressure를 받는지 확인한다. try_send로 버리면 단일 슬롯 큐 테스트에서 주문이 사라진다.", "종료가 Sender drop의 연쇄와 Engine Shutdown reply로 이루어지는지 확인한다."],
        tests=["end_to_end_scenario", "single_slot_order_queue_preserves_all_orders", "invalid_tick_price_is_rejected", "quiet_and_empty_markets", "invalid_config_is_rejected"],
        stub="""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Trade {
    pub taker_id: u64,
    pub maker_id: u64,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Fill { order_id: u64, maker_order_id: u64, price: i64, qty: u64 },
    Rested { order_id: u64, remaining: u64 },
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SystemConfig {
    pub reference_price: i64,
    pub threshold: i64,
    pub order_qty: u64,
    pub market_capacity: usize,
    pub order_capacity: usize,
}

#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct TradingSummary {
    pub ticks_processed: usize,
    pub market_prices: Vec<i64>,
    pub orders_submitted: usize,
    pub orders_rejected: usize,
    pub reports: Vec<ExecutionReport>,
    pub trades: Vec<Trade>,
    pub final_best_bid: Option<i64>,
    pub final_best_ask: Option<i64>,
    pub open_orders: usize,
    pub subscribers_completed: usize,
}

pub async fn run_trading_system(
    ticks: Vec<MarketTick>,
    config: SystemConfig,
) -> Result<TradingSummary, String> {
    let _ = (ticks, config);
    todo!()
}
""",
        solution=SOLUTION_100,
        wrong=WRONG_100,
        test=r"""
use exercise::{
    run_trading_system, ExecutionReport, MarketTick, Side, SystemConfig, Trade, TradingSummary,
};
use std::time::Duration;

fn tick(seq: u64, price: i64) -> MarketTick {
    MarketTick { seq, price, qty: 10 }
}

fn config(order_capacity: usize) -> SystemConfig {
    SystemConfig {
        reference_price: 100,
        threshold: 5,
        order_qty: 10,
        market_capacity: 4,
        order_capacity,
    }
}

fn accepted(order_id: u64) -> ExecutionReport {
    ExecutionReport::Accepted { order_id }
}

fn rejected(order_id: u64, reason: &str) -> ExecutionReport {
    ExecutionReport::Rejected { order_id, reason: reason.to_string() }
}

fn fill(order_id: u64, maker_order_id: u64, price: i64, qty: u64) -> ExecutionReport {
    ExecutionReport::Fill { order_id, maker_order_id, price, qty }
}

fn rested(order_id: u64, remaining: u64) -> ExecutionReport {
    ExecutionReport::Rested { order_id, remaining }
}

fn trade(taker_id: u64, maker_id: u64, price: i64, qty: u64) -> Trade {
    Trade { taker_id, maker_id, price, qty }
}

async fn run_with_timeout(
    ticks: Vec<MarketTick>,
    cfg: SystemConfig,
) -> TradingSummary {
    tokio::time::timeout(Duration::from_secs(5), run_trading_system(ticks, cfg))
        .await
        .expect("run_trading_system timed out")
        .expect("run_trading_system returned Err")
}

#[tokio::test(start_paused = true)]
async fn end_to_end_scenario() {
    let ticks = vec![
        tick(0, 100),
        tick(1, 106), // Buy id 1 @106 -> rests
        tick(2, 107), // Buy id 2 @107 -> rests
        tick(3, 95),  // Sell id 3 @95 -> fills against bid 107 (id 2)
        tick(4, 94),  // Sell id 4 @94 -> fills against bid 106 (id 1)
        tick(5, 95),  // Sell id 5 @95 -> rests (no bids left)
        tick(6, 104), // inside band -> no order
        tick(7, 106), // Buy id 6 @106 -> fills against ask 95 (id 5)
        tick(8, 108), // Buy id 7 @108 -> rests
    ];
    let summary = run_with_timeout(ticks.clone(), config(4)).await;

    assert_eq!(
        summary,
        TradingSummary {
            ticks_processed: 9,
            market_prices: vec![100, 106, 107, 95, 94, 95, 104, 106, 108],
            orders_submitted: 7,
            orders_rejected: 0,
            reports: vec![
                accepted(1),
                rested(1, 10),
                accepted(2),
                rested(2, 10),
                accepted(3),
                fill(3, 2, 107, 10),
                accepted(4),
                fill(4, 1, 106, 10),
                accepted(5),
                rested(5, 10),
                accepted(6),
                fill(6, 5, 95, 10),
                accepted(7),
                rested(7, 10),
            ],
            trades: vec![
                trade(3, 2, 107, 10),
                trade(4, 1, 106, 10),
                trade(6, 5, 95, 10),
            ],
            final_best_bid: Some(108),
            final_best_ask: None,
            open_orders: 1,
            subscribers_completed: 2,
        }
    );
}

#[tokio::test(start_paused = true)]
async fn single_slot_order_queue_preserves_all_orders() {
    // Four signals with a one-slot queue: send().await must wait for OMS instead of
    // dropping orders. The two sells fully fill the two resting buys.
    let ticks = vec![tick(0, 106), tick(1, 95), tick(2, 107), tick(3, 94)];
    let summary = run_with_timeout(ticks, SystemConfig {
        market_capacity: 2,
        order_capacity: 1,
        ..config(1)
    })
    .await;

    assert_eq!(
        summary,
        TradingSummary {
            ticks_processed: 4,
            market_prices: vec![106, 95, 107, 94],
            orders_submitted: 4,
            orders_rejected: 0,
            reports: vec![
                accepted(1),
                rested(1, 10),
                accepted(2),
                fill(2, 1, 106, 10),
                accepted(3),
                rested(3, 10),
                accepted(4),
                fill(4, 3, 107, 10),
            ],
            trades: vec![trade(2, 1, 106, 10), trade(4, 3, 107, 10)],
            final_best_bid: None,
            final_best_ask: None,
            open_orders: 0,
            subscribers_completed: 2,
        }
    );
}

#[tokio::test(start_paused = true)]
async fn invalid_tick_price_is_rejected() {
    let ticks = vec![tick(0, 0), tick(1, 106)];
    let summary = run_with_timeout(ticks, config(2)).await;

    assert_eq!(
        summary,
        TradingSummary {
            ticks_processed: 2,
            market_prices: vec![0, 106],
            orders_submitted: 2,
            orders_rejected: 1,
            reports: vec![
                rejected(1, "invalid price"),
                accepted(2),
                rested(2, 10),
            ],
            trades: vec![],
            final_best_bid: Some(106),
            final_best_ask: None,
            open_orders: 1,
            subscribers_completed: 2,
        }
    );
}

#[tokio::test(start_paused = true)]
async fn quiet_and_empty_markets() {
    let quiet = run_with_timeout(vec![tick(0, 100), tick(1, 104), tick(2, 96)], config(2)).await;
    assert_eq!(
        quiet,
        TradingSummary {
            ticks_processed: 3,
            market_prices: vec![100, 104, 96],
            orders_submitted: 0,
            orders_rejected: 0,
            reports: vec![],
            trades: vec![],
            final_best_bid: None,
            final_best_ask: None,
            open_orders: 0,
            subscribers_completed: 2,
        }
    );

    let empty = run_with_timeout(vec![], config(2)).await;
    assert_eq!(
        empty,
        TradingSummary {
            ticks_processed: 0,
            market_prices: vec![],
            orders_submitted: 0,
            orders_rejected: 0,
            reports: vec![],
            trades: vec![],
            final_best_bid: None,
            final_best_ask: None,
            open_orders: 0,
            subscribers_completed: 2,
        }
    );
}

#[tokio::test(start_paused = true)]
async fn invalid_config_is_rejected() {
    let mut bad_threshold = config(2);
    bad_threshold.threshold = 0;
    assert!(tokio::time::timeout(
        Duration::from_secs(5),
        run_trading_system(vec![], bad_threshold)
    )
    .await
    .expect("outer timeout")
    .is_err());

    let mut bad_qty = config(2);
    bad_qty.order_qty = 0;
    assert!(tokio::time::timeout(
        Duration::from_secs(5),
        run_trading_system(vec![], bad_qty)
    )
    .await
    .expect("outer timeout")
    .is_err());

    let mut bad_reference = config(2);
    bad_reference.reference_price = 0;
    assert!(tokio::time::timeout(
        Duration::from_secs(5),
        run_trading_system(vec![], bad_reference)
    )
    .await
    .expect("outer timeout")
    .is_err());
}
""",
        hints=[
            "시스템을 다섯 태스크로 나눈다: recorder, strategy, OMS, matching engine, report collector. market 데이터는 broadcast, 주문은 bounded mpsc, 엔진 명령/결과는 mpsc, 응답은 oneshot을 사용한다.",
            "Strategy는 order_tx.send(order).await로 backpressure를 받고, market_tx가 drop되어 broadcast가 Closed되면 order_tx를 drop한다. OMS는 order_rx가 None을 반환하면 engine_cmd_tx로 Shutdown{reply}을 보내 snapshot을 받고 report_tx를 drop한다. Collector는 report_rx가 None이면 끝난다.",
            "1) config 검증 2) market/order/report/engine 채널 생성 3) collector, recorder, strategy, engine, OMS 순으로 spawn 4) producer: tick마다 broadcast.send + yield 후 market_tx drop 5) strategy await → OMS await → engine await → recorder await → collector await 6) reports에서 trades를 재구성하고 snapshot과 함께 TradingSummary 반환.",
        ],
        learned="시세 fan-out, 전략, bounded 주문 채널의 backpressure, OMS 검증, price-time matching engine, report 수집, Sender drop 기반 graceful shutdown을 하나의 결정적 비동기 시스템으로 통합했다.",
        why="producer가 tick을 broadcast하면 recorder와 strategy가 각자 받는다. 전략은 threshold 신호마다 주문을 만들어 bounded order 채널에 send().await로 넣으므로 OMS가 바쁘면 자연스럽게 기다린다. OMS는 주문을 검증하고 엔진에 제출해 체결 결과를 Fill/Rested 보고로 바꾼다. market_tx가 drop되면 전략이 order_tx를 drop하고, OMS가 큐를 비운 뒤 엔진에 Shutdown을 보내 최종 호수를 받는다. 이 연쇄로 모든 태스크가 유실 없이 종료한다.",
        compiler="모든 채널 메시지 타입은 Send다. order_tx는 strategy 태스크로만 이동하므로 그 태스크가 끝나면 자동으로 drop되어 OMS 채널이 닫힌다. oneshot reply와 engine_event_rx는 OMS가 소유해 엔진 응답을 순서대로 기다린다.",
        runtime="모든 태스크는 같은 Tokio 런타임에서 협력적으로 실행된다. bounded order 채널이 가득 차면 전략이 Pending이 되고 OMS가 소비하면 재개된다. 엔진은 한 번에 하나의 주문만 처리하므로 OMS가 보낸 순서와 체결 순서가 일치한다. 전체 10초 timeout은 paused 테스트에서 deadlock을 빠른 Err로 바꾼다.",
        mistakes=["Strategy에서 try_send를 써서 큐가 가득 차면 주문을 버리는 경우(backpressure 테스트 실패)", "market_tx나 order_tx를 다른 곳에 남겨 두어 채널이 닫히지 않고 shutdown이 멈추는 경우", "OMS가 engine_event를 기다리지 않고 다음 주문을 보내 이벤트 순서가 어긋나는 경우", "Fill 보고에서 maker 가격이 아니라 taker 가격을 쓰는 경우", "report collector가 report_tx drop 전에 끝나 OMS의 send가 실패하는 경우"],
        real_world="이 구조는 소규모 트레이딩 시스템, 이벤트 기반 주문 라우터, 액터 기반 거래 플랫폼의 축소판이다. 실제 시스템에서는 여기에 영속화, 리스크 체크, 재시도, 재연결, 관측성, 스냅샷 복구가 추가되지만, bounded 채널로 backpressure를 전파하고 Sender drop으로 graceful shutdown을 조정하는 뼈대는 동일하다.",
    ),
)

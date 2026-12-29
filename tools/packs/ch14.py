from ._base import ex

CHAPTER = {
    "code": "14",
    "title": "Streams, WebSocket & Async Testing",
    "dir": "14_streams_websocket_testing",
    "summary": "StreamExt 필터·VWAP 집계, timeout 기반 staleness, WebSocket 에코, 실시간 시세 구독, start_paused 결정적 테스트",
    "intro": """
실시간 시세 수신 시스템은 "비동기 스트림을 소비하고, 네트워크 프로토콜을 프레이밍하고, 실패를 시간 통제 하에 테스트하는" 세 가지가 맞물린다. 이 챕터는 앞 챕터의 Future/Task/Select/I/O를 트레이딩 도메인에 바로 붙여 본다.

- **Stream**: `Stream`은 `Future`의 비동기 반복 버전이다. `futures_util::StreamExt`의 `filter`, `fold`, `collect`, `next`로 시세/체결 스트림을 변환하고 집계한다.
- **Staleness와 WebSocket**: 로컬 mock 거래소 서버를 `tokio-tungstenite`로 띄우고, 클라이언트가 JSON tick을 구독하며 `select!` + `sleep`으로 "시세가 너무 오래 안 오면 stale"을 판정한다.
- **Async Testing**: `#[tokio::test(start_paused = true)]` 가상 시간과 `tokio::time::timeout`을 사용하면 재시도/백오프 같은 시간 의존 로직을 sleep 없이 결정적으로 검증할 수 있다. 네트워크 테스트는 `127.0.0.1:0` 임시 포트와 outer timeout을 사용한다.

모든 가격/수량은 mock 데이터이며 외부 거래소에 연결하지 않는다. 공식 문서를 기준으로 API를 확인하고, 막히면 해당 문제의 힌트와 `docs`를 본다.
""",
    "goals": [
        "futures_util::StreamExt로 시세/체결 시퀀스를 필터링하고 fold/collect로 집계한다.",
        "tokio::select!와 sleep/timeout으로 시세 갱신 지연(staleness)을 판정한다.",
        "tokio-tungstenite로 WebSocket 핸드셰이크, Text 메시지 송수신, 연결 종료를 처리한다.",
        "WebSocket으로 실시간 tick JSON 피드를 구독해 심볼 필터링과 조기 종료 오류를 처리한다.",
        "start_paused 가상 시간으로 재시도/지수 백오프의 지연 시간을 결정적으로 테스트한다.",
    ],
    "notes": "101, 102는 futures-util, 104, 105는 tokio-tungstenite(+serde/serde_json)을 사용한다. 각 문제의 Cargo.toml은 생성기가 pack의 `deps`로부터 만든다. WebSocket 테스트는 localhost 임시 포트와 5초 timeout을 사용한다.",
    "docs": [
        ("futures_util::StreamExt", "https://docs.rs/futures/latest/futures/stream/trait.StreamExt.html"),
        ("tokio-stream", "https://docs.rs/tokio-stream/latest/tokio_stream/"),
        ("tokio-tungstenite", "https://docs.rs/tokio-tungstenite/latest/tokio_tungstenite/"),
        ("tokio::test macro", "https://docs.rs/tokio/latest/tokio/attr.test.html"),
        ("tokio::time::pause / advance", "https://docs.rs/tokio/latest/tokio/time/fn.pause.html"),
    ],
}

EXERCISES = [
    ex(
        id="101", slug="stream_filter_trades", title="StreamExt로 큰 체결만 필터링", difficulty="Beginner", kind="Implementation", time_minutes=6,
        deps=["futures-util"],
        objective="체결 리스트 (price, qty)를 Stream으로 바꿔 min_qty 이상인 체결만 순서를 유지해 async로 반환한다.",
        theory="futures_util::stream::iter(vec)는 Vec을 Stream으로 바꾼다. StreamExt::filter는 각 아이템을 비동기 predicate(FnMut(&Item) -> Future<Output = bool>)로 걸러내고, collect().await는 남은 아이템을 Vec으로 모은다. filter의 클로저는 &Item을 받으므로 qty를 비교할 때 역참조가 필요하다. tokio-stream 없이 futures-util만으로도 futures::Stream을 다룰 수 있다.",
        apis=["futures_util::stream::iter", "StreamExt::filter", "futures_util::future::ready", "StreamExt::collect"],
        requirements=["입력 trades의 순서를 유지하시오.", "qty >= min_qty인 체결만 반환하시오.", "빈 입력은 빈 Vec을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "입력을 정렬하거나 중복을 제거하지 마시오."],
        tests=["filters_below_threshold", "keeps_order_and_duplicates", "includes_exact_threshold", "handles_empty_input"],
        stub="""
use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    let _ = (trades, min_qty);
    todo!()
}
""",
        solution=r"""
use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty >= min_qty))
        .collect()
        .await
}
""",
        wrong=r"""
use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    // Wrong: strict comparison drops trades exactly at min_qty.
    futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > min_qty))
        .collect()
        .await
}
""",
        test=r"""
use exercise::*;
use std::time::Duration;
use tokio::time::timeout;

#[tokio::test]
async fn filters_below_threshold() {
    let trades = vec![(100, 10), (101, 50), (99, 60), (102, 20)];
    let out = timeout(
        Duration::from_secs(2),
        filter_large_trades(trades, 50),
    )
    .await
    .expect("must not hang");
    assert_eq!(out, vec![(101, 50), (99, 60)]);
}

#[tokio::test]
async fn keeps_order_and_duplicates() {
    let trades = vec![(10, 5), (11, 5), (12, 1), (11, 5)];
    let out = timeout(
        Duration::from_secs(2),
        filter_large_trades(trades, 1),
    )
    .await
    .expect("must not hang");
    assert_eq!(out, vec![(10, 5), (11, 5), (12, 1), (11, 5)]);
}

#[tokio::test]
async fn includes_exact_threshold() {
    let out = timeout(
        Duration::from_secs(2),
        filter_large_trades(vec![(100, 49), (101, 50), (102, 51)], 50),
    )
    .await
    .expect("must not hang");
    assert_eq!(out, vec![(101, 50), (102, 51)]);
}

#[tokio::test]
async fn handles_empty_input() {
    let out = timeout(
        Duration::from_secs(2),
        filter_large_trades(Vec::new(), 100),
    )
    .await
    .expect("must not hang");
    assert!(out.is_empty());
}
""",
        hints=[
            "Vec을 futures_util::stream::iter로 Stream으로 바꾼 뒤 StreamExt 메서드를 체이닝한다.",
            "filter의 predicate는 &(i64, u64)를 받는다. futures_util::future::ready(*qty >= min_qty)를 돌려주면 된다.",
            "stream::iter(trades).filter(...).collect().await를 반환하면 반환 타입 Vec<(i64, u64)>가 추론된다.",
        ],
        learned="Vec을 Stream으로 바꿔 비동기 필터를 적용하고 collect로 다시 모으는 기본 변환을 익혔다.",
        why="StreamExt::filter는 동기 Iterator::filter와 달리 비동기 predicate를 받는다. 각 아이템에 대해 Future<bool>이 완료돼야 다음 아이템으로 넘어가므로 I/O나 sleep이 섞인 조건도 같은 체인에서 표현할 수 있다.",
        compiler="카레 체인에서 반환 타입이 정해져 있으므로 collect()의 타입은 반환 타입 Vec<(i64, u64)>에서 추론된다. filter 클로저가 &Item을 받는다는 점을 모르면 역참조 오류가 난다.",
        runtime="iter 스트림은 즉시 Ready를 반환한다. collect().await는 하나의 Future로 폴링되며, 모든 아이템이 준비돼 있으면 한 번의 폴링 흐름에서 Vec을 완성한다.",
        mistakes=[
            "filter 클로저에서 qty를 역참조하지 않아 &u64와 u64를 비교하다 컴파일 오류가 난다.",
            "collect()에 turbofish를 붙이지 않아도 되지만, 중간 변수에 담을 때는 타입 어노테이션이 필요할 수 있다.",
            "min_qty 경계값을 strict(>)로 비교해 기준 수량과 같은 체결을 누락한다.",
        ],
        real_world="체결 테이프(tape)에서 대량 체결만 골라내거나, 시세 업데이트 중 특정 가격대만 전략으로 흘려보낼 때 같은 Stream 파이프라인을 쓴다.",
    ),
    ex(
        id="102", slug="stream_vwap", title="Stream fold로 VWAP 계산", difficulty="Beginner", kind="Implementation", time_minutes=8,
        deps=["futures-util"],
        objective="체결 스트림의 거래량 가중 평균 가격(VWAP)을 StreamExt::fold로 계산한다. 수량 0인 체결은 무시하고 거래량이 없으면 None을 반환한다.",
        theory="VWAP = sum(price * qty) / sum(qty)다. 단순 가격 평균과 달리 거래량이 큰 체결에 더 큰 가중치를 준다. StreamExt::fold(init, f)는 스트림을 하나의 값으로 접는다. f는 (누적값, 아이템)을 받아 Future<Output = 누적값>을 반환하므로 async 블록으로도 누적할 수 있다. 금액 합은 i128, 수량 합은 u128로 두면 i64/u64 체결에서도 넘침을 피할 수 있다.",
        apis=["StreamExt::fold", "stream::iter", "StreamExt::filter", "f64 변환"],
        requirements=["qty == 0인 체결은 합계에서 제외하시오.", "notional = sum(price as i128 * qty as i128), volume = sum(qty as u128)을 구하시오.", "volume이 0이면 None, 아니면 Some(notional as f64 / volume as f64)을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "중간 합을 f64로 누적하지 말고 정수로 합산한 뒤 마지막에 나누시오."],
        tests=["weighted_average_respects_quantity", "ignores_zero_quantity", "returns_none_without_volume", "computes_mid_price"],
        stub="""
use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    let _ = trades;
    todo!()
}
""",
        solution=r"""
use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    let (notional, volume): (i128, u128) = futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > 0))
        .fold((0i128, 0u128), |(notional, volume), (price, qty)| async move {
            (
                notional + price as i128 * qty as i128,
                volume + qty as u128,
            )
        })
        .await;
    if volume == 0 {
        None
    } else {
        Some(notional as f64 / volume as f64)
    }
}
""",
        wrong=r"""
use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    // Wrong: plain arithmetic mean of prices, ignoring quantity weights.
    let prices: Vec<f64> = futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > 0))
        .map(|(price, _)| price as f64)
        .collect()
        .await;
    if prices.is_empty() {
        None
    } else {
        Some(prices.iter().sum::<f64>() / prices.len() as f64)
    }
}
""",
        test=r"""
use exercise::*;
use std::time::Duration;
use tokio::time::timeout;

fn approx(a: f64, b: f64) -> bool {
    (a - b).abs() < 1e-9
}

#[tokio::test]
async fn weighted_average_respects_quantity() {
    let out = timeout(
        Duration::from_secs(2),
        vwap(vec![(100, 2), (110, 1)]),
    )
    .await
    .expect("must not hang")
    .expect("has volume");
    assert!(approx(out, 310.0 / 3.0), "got {out}");
}

#[tokio::test]
async fn ignores_zero_quantity() {
    let out = timeout(
        Duration::from_secs(2),
        vwap(vec![(999, 0), (100, 5), (500, 0)]),
    )
    .await
    .expect("must not hang")
    .expect("has volume");
    assert!(approx(out, 100.0), "got {out}");
}

#[tokio::test]
async fn returns_none_without_volume() {
    let out = timeout(
        Duration::from_secs(2),
        vwap(vec![(100, 0), (101, 0)]),
    )
    .await
    .expect("must not hang");
    assert_eq!(out, None);
}

#[tokio::test]
async fn computes_mid_price() {
    let out = timeout(
        Duration::from_secs(2),
        vwap(vec![(100, 10), (200, 10)]),
    )
    .await
    .expect("must not hang")
    .expect("has volume");
    assert!(approx(out, 150.0), "got {out}");
}
""",
        hints=[
            "StreamExt::filter로 qty > 0만 남긴 뒤 fold로 (notional, volume) 튜플을 누적한다.",
            "fold의 누적 함수는 async move 블록을 반환해도 된다. (notional + price as i128 * qty as i128, volume + qty as u128)",
            "마지막에 volume == 0이면 None, 아니면 Some(notional as f64 / volume as f64)를 반환한다.",
        ],
        learned="스트림을 (금액 합, 수량 합)으로 fold하고 마지막에 나누는 VWAP 계산을 익혔다.",
        why="StreamExt::fold는 스트림을 소비하며 상태를 누적하는 범용 도구다. 정수 누적으로 합산한 뒤 마지막에 한 번만 f64로 나누면 부동소수점 오차 누적을 줄이고 큰 체결에서도 중간값 정밀도를 유지한다.",
        compiler="fold의 초기값 (0i128, 0u128)이 누적 타입을 결정한다. 클로저가 async move 블록을 반환하므로 price/qty(복사 가능한 값)가 Future 안으로 이동한다. collect/map의 타입 추론도 반환 타입과 맞물린다.",
        runtime="fold는 각 아이템마다 클로저가 돌려준 Future를 poll한 뒤 다음 아이템으로 넘어간다. ready 기반 iter 스트림에서는 모든 누적이 즉시 완료된다.",
        mistakes=[
            "단순 산술 평균(prices.iter().sum()/len)을 계산하면 VWAP과 달라진다.",
            "수량 0인 체결을 포함하면 없는 거래가 가격 평균을 왜곡한다.",
            "f64로 중간 합을 누적해 큰 수량에서 정밀도가 떨어질 수 있다.",
        ],
        real_world="체결/호가 스트림에서 일중 VWAP, 심볼별 평균 체결가, 슬리피지 기준가를 계산할 때 사용한다. 실제 시스템에서는 시간 구간(예: 5분 봉) 단위로 fold 결과를 리셋한다.",
    ),
    ex(
        id="103", slug="tick_staleness_select", title="select!로 시세 지연(stale) 감지", difficulty="Intermediate", kind="Implementation", time_minutes=9,
        objective="mpsc 시세 채널에서 max_gap 안에 다음 tick이 오면 Ok(price), 채널이 닫히면 Err(\"closed\"), 시간이 지나면 Err(\"stale\")을 반환한다.",
        theory="시세 피드는 데이터가 오지 않는 것과 연결이 끊기는 것을 구분해야 한다. tokio::select!는 여러 Future를 동시에 poll하다 먼저 완료되는 branch를 선택하고 나머지는 drop(취소)한다. rx.recv()는 채널이 닫히면 None을 반환하고, tokio::time::sleep(max_gap)은 시간이 지나면 완료된다. sleep은 select!에서 패배하면 drop되어 타이머가 취소되므로 다음 호출 때 새 타이머가 시작된다. select!의 branch 순서는 공정성(fairness)을 위해 무작위화되지만, 이 문제에서는 두 branch의 결과가 서로 배타적이라 결과가 결정적이다.",
        apis=["tokio::select!", "mpsc::Receiver::recv", "tokio::time::sleep", "tokio::time::timeout"],
        requirements=["Ok(tick)이면 Ok(price)를 반환하시오.", "채널이 닫혀 recv가 None이면 Err(\"closed\")를 반환하시오.", "max_gap이 지나면 Err(\"stale\")을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "tokio::time::timeout 없이 select!로 구현하시오."],
        tests=["delivers_next_tick", "returns_stale_after_max_gap", "reports_closed_channel"],
        stub="""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    let _ = (rx, max_gap);
    todo!()
}
""",
        solution=r"""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    tokio::select! {
        tick = rx.recv() => tick.ok_or("closed"),
        _ = tokio::time::sleep(max_gap) => Err("stale"),
    }
}
""",
        wrong=r"""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    // Wrong: waits forever for a tick and never applies max_gap.
    let _ = max_gap;
    rx.recv().await.ok_or("closed")
}
""",
        test=r"""
use exercise::*;
use std::time::Duration;
use tokio::sync::mpsc;
use tokio::time::{timeout, Instant};

#[tokio::test(start_paused = true)]
async fn delivers_next_tick() {
    let (tx, mut rx) = mpsc::channel(4);
    tx.send(101).await.unwrap();
    let got = timeout(
        Duration::from_secs(2),
        next_tick_or_stale(&mut rx, Duration::from_millis(250)),
    )
    .await
    .expect("must not hang");
    assert_eq!(got, Ok(101));
}

#[tokio::test(start_paused = true)]
async fn returns_stale_after_max_gap() {
    let (_tx, mut rx) = mpsc::channel::<i64>(4);
    let start = Instant::now();
    let got = timeout(
        Duration::from_secs(2),
        next_tick_or_stale(&mut rx, Duration::from_millis(250)),
    )
    .await
    .expect("must not hang");
    assert_eq!(got, Err("stale"));
    assert_eq!(Instant::now() - start, Duration::from_millis(250));
}

#[tokio::test(start_paused = true)]
async fn reports_closed_channel() {
    let (tx, mut rx) = mpsc::channel::<i64>(4);
    drop(tx);
    let got = timeout(
        Duration::from_secs(2),
        next_tick_or_stale(&mut rx, Duration::from_millis(250)),
    )
    .await
    .expect("must not hang");
    assert_eq!(got, Err("closed"));
}
""",
        hints=[
            "rx.recv()와 tokio::time::sleep(max_gap)을 tokio::select!의 두 branch로 경쟁시킨다.",
            "recv branch의 결과는 Option<i64>이므로 Some(price)는 Ok(price), None은 Err(\"closed\")로 바꾼다.",
            "select!에서 진 branch의 sleep Future는 drop되어 취소된다. timeout 크레이트나 timeout() 없이도 staleness를 표현할 수 있다.",
        ],
        learned="select!로 데이터 도착과 deadline을 경쟁시키고, 패배한 Future가 취소된다는 점을 익혔다.",
        why="select!는 두 Future를 같은 태스크에서 poll한다. 시세가 오면 sleep 타이머는 drop되어 취소되고, 시세가 없으면 sleep이 완료되어 stale을 반환한다. 이 패턴은 heartbeat watchdog, 주문 타임아웃, quote staleness 판정의 기본형이다.",
        compiler="recv가 &mut self를 빌리므로 select! 동안 rx가 독점적으로 빌려진다. tick.ok_or(\"closed\")는 Option<i64>를 Result<i64, &str>로 바꾼다. branch 결과 타입이 모두 Result<i64, &'static str>이어야 한다.",
        runtime="start_paused 런타임에서는 대기 중인 타이머가 있으면 시간이 자동으로 그 타이머까지 진행된다. sleep이 select에서 drop되면 타이머도 취소되어 다음 호출의 max_gap은 새로 시작한다.",
        mistakes=[
            "rx.recv().await만 쓰고 deadline을 두지 않으면 시세가 끊긴 피드를 영원히 기다린다.",
            "채널이 닫힌 경우(None)와 timeout을 같은 오류로 처리하면 재연결 여부를 결정할 수 없다.",
            "timeout(max_gap, rx.recv()).await를 써도 동작은 같지만, select!는 여러 이벤트와 함께 확장하기 쉽다.",
        ],
        real_world="거래소 WebSocket에서 1초 이상 새 tick/하트비트가 없으면 stale로 표시하고 재구독하거나 전략 주문을 중단한다. select!는 이 watchdog을 주문 응답 대기, 종료 신호 등 다른 이벤트와 함께 처리할 때 유용하다.",
    ),
    ex(
        id="104", slug="websocket_echo", title="WebSocket 에코 클라이언트", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        deps=["tokio-tungstenite", "futures-util"],
        objective="tokio-tungstenite로 ws://addr에 접속해 Text 메시지를 보내고, 서버가 돌려준 첫 Text 메시지를 반환한다.",
        theory="WebSocket은 HTTP Upgrade 핸드셰이크 후 양방향 프레임(Text/Binary/Ping/Pong/Close)을 주고받는 프로토콜이다. tokio-tungstenite의 connect_async(url)이 TCP 연결과 핸드셰이크를 처리하고 WebSocketStream을 돌려준다. WebSocketStream은 Stream(next)과 Sink(send)를 모두 구현하므로 futures_util의 StreamExt::next와 SinkExt::send를 사용한다. Text 메시지는 UTF-8 문자열이며 tungstenite 0.30에서는 Utf8Bytes로 표현된다.",
        apis=["tokio_tungstenite::connect_async", "SinkExt::send", "StreamExt::next", "tungstenite::Message::Text"],
        requirements=["ws://{addr} 형식의 URL로 접속하시오.", "payload를 Text 메시지로 보내시오.", "서버가 보낸 첫 Text 메시지 내용을 String으로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "연결/송신/수신 오류는 Err(String)으로 반환하시오."],
        tests=["echoes_text_message", "echoes_unicode_payload", "separate_connections_work"],
        stub="""
use std::net::SocketAddr;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    let _ = (addr, payload);
    todo!()
}
""",
        solution=r"""
use futures_util::{SinkExt, StreamExt};
use std::net::SocketAddr;
use tokio_tungstenite::tungstenite::Message;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    let url = format!("ws://{addr}");
    let (mut ws, _response) = tokio_tungstenite::connect_async(url)
        .await
        .map_err(|e| e.to_string())?;
    ws.send(Message::Text(payload.to_owned().into()))
        .await
        .map_err(|e| e.to_string())?;
    loop {
        match ws.next().await {
            Some(Ok(Message::Text(text))) => return Ok(text.to_string()),
            Some(Ok(_)) => continue,
            Some(Err(e)) => return Err(e.to_string()),
            None => return Err("connection closed".to_string()),
        }
    }
}
""",
        wrong=r"""
use std::net::SocketAddr;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    // Wrong: never connects to the server; just upper-cases the input.
    let _ = addr;
    Ok(payload.to_uppercase())
}
""",
        test=r"""
use exercise::*;
use futures_util::{SinkExt, StreamExt};
use std::time::Duration;
use tokio::net::TcpListener;
use tokio::time::timeout;
use tokio_tungstenite::tungstenite::Message;

async fn spawn_echo_server() -> std::net::SocketAddr {
    let listener = TcpListener::bind("127.0.0.1:0").await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(async move {
        while let Ok((stream, _)) = listener.accept().await {
            tokio::spawn(async move {
                let mut ws = match tokio_tungstenite::accept_async(stream).await {
                    Ok(ws) => ws,
                    Err(_) => return,
                };
                while let Some(Ok(msg)) = ws.next().await {
                    match msg {
                        Message::Text(text) => {
                            if ws.send(Message::Text(text)).await.is_err() {
                                break;
                            }
                        }
                        Message::Close(_) => break,
                        _ => {}
                    }
                }
            });
        }
    });
    addr
}

#[tokio::test]
async fn echoes_text_message() {
    let addr = spawn_echo_server().await;
    let got = timeout(Duration::from_secs(5), echo_once(addr, "sub btcusdt"))
        .await
        .expect("must not hang")
        .expect("echo succeeds");
    assert_eq!(got, "sub btcusdt");
}

#[tokio::test]
async fn echoes_unicode_payload() {
    let addr = spawn_echo_server().await;
    let got = timeout(Duration::from_secs(5), echo_once(addr, "시세 구독 ✓"))
        .await
        .expect("must not hang")
        .expect("echo succeeds");
    assert_eq!(got, "시세 구독 ✓");
}

#[tokio::test]
async fn separate_connections_work() {
    let addr = spawn_echo_server().await;
    let a = timeout(Duration::from_secs(5), echo_once(addr, "first"))
        .await
        .expect("must not hang")
        .expect("first echo");
    let b = timeout(Duration::from_secs(5), echo_once(addr, "second"))
        .await
        .expect("must not hang")
        .expect("second echo");
    assert_eq!(a, "first");
    assert_eq!(b, "second");
}
""",
        hints=[
            "tokio_tungstenite::connect_async(format!(\"ws://{addr}\")).await는 (WebSocketStream, Response)를 반환한다.",
            "futures_util::{SinkExt, StreamExt}를 가져와 ws.send(Message::Text(...)).await, ws.next().await를 사용한다.",
            "Text 외의 프레임(Ping/Close 등)은 건너뛰고 첫 Text 메시지를 반환한다. 연결이 먼저 끊기면 Err를 반환한다.",
        ],
        learned="WebSocket 핸드셰이크를 connect_async로 처리하고, Stream+Sink로 메시지를 송수신하는 기본형을 익혔다.",
        why="WebSocketStream은 TCP 위에서 프레임을 읽고 쓰되, Stream과 Sink 두 트레이트를 동시에 구현한다. send().await는 프레임을 쓰고, next().await는 다음 프레임을 꺼낸다. 서버가 돌려준 응답 프레임을 읽어야 에코가 완성된다.",
        compiler="Message::Text는 Utf8Bytes를 요구하므로 String에서 .into()로 변환한다. ws.next()는 Option<Result<Message, Error>>를 반환하므로 Some/Ok를 모두 처리해야 한다. connect_async는 URL 문자열을 ToSocketAddrs가 아닌 tungstenite의 IntoClientRequest로 받는다.",
        runtime="connect_async는 DNS/TCP 연결과 HTTP Upgrade 요청/응답을 비동기로 수행한다. 로컬 테스트에서는 127.0.0.1:0 임시 포트를 사용하므로 병렬 실행에서도 충돌하지 않는다.",
        mistakes=[
            "TCP로 직접 HTTP Upgrade 문자열을 만들어 보내려다 헤더/마스킹 규칙을 틀리게 구현한다. 핸드셰이크는 라이브러리에 맡긴다.",
            "Text 외 프레임을 모두 오류로 처리하면 Ping/Pong 같은 제어 프레임에서 실패한다.",
            "서버가 없을 때 connect_async가 실패하는데 이를 unwrap해 panic한다.",
        ],
        real_world="거래소 공개/사설 WebSocket API의 구독 요청, 인증 응답, 주문 응답을 주고받는 클라이언트의 뼈대다. 실제로는 text가 JSON이고 핸드셰이크 이후 ping/pong과 재연결 정책을 추가한다.",
    ),
    ex(
        id="105", slug="websocket_ticker_feed", title="실시간 시세 WebSocket 구독", difficulty="Advanced", kind="Implementation", time_minutes=15,
        deps=["tokio-tungstenite", "futures-util", "serde", "serde_json"],
        objective="로컬 mock 거래소 WebSocket에 접속해 JSON tick을 실시간으로 받아 요청한 symbol의 tick만 count개 모아 반환한다.",
        theory="실제 거래소 시세 피드는 '\"symbol\":\"BTCUSDT\",\"price\":...,\"qty\":...' 형태의 JSON 메시지가 끊임없이 흐른다. 클라이언트는 관심 심볼만 골라 내부 채널/스트림으로 전달한다. serde_json::from_str으로 Text 프레임을 Tick 구조체로 역직렬화하고, symbol이 일치할 때만 결과 Vec에 push한다. count개를 채우면 연결을 닫는다. 연결이 count보다 먼저 끊기면 오류다. count == 0은 연결조차 하지 않고 빈 Vec을 반환하는 게 안전하다.",
        apis=["tokio_tungstenite::connect_async", "serde::Deserialize", "serde_json::from_str", "Message::Text", "StreamExt::next"],
        requirements=["count == 0이면 연결하지 않고 Ok(Vec::new())를 반환하시오.", "ws://{addr}에 접속해 Text 프레임을 Tick { symbol, price, qty }로 역직렬화하시오.", "tick.symbol == symbol인 tick만 순서대로 모으시오.", "count개를 모으면 반환하고, 연결이 먼저 닫히면 Err를 반환하시오."],
        constraints=["함수 시그니처와 Tick 필드를 변경하지 마시오.", "JSON 파싱 실패나 WebSocket 오류는 Err(String)으로 반환하시오."],
        tests=["collects_only_requested_symbol", "errors_when_feed_closes_early", "zero_count_returns_empty_without_connecting"],
        stub="""
use serde::Deserialize;
use std::net::SocketAddr;

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Tick {
    pub symbol: String,
    pub price: f64,
    pub qty: f64,
}

pub async fn collect_ticks(
    addr: SocketAddr,
    symbol: &str,
    count: usize,
) -> Result<Vec<Tick>, String> {
    let _ = (addr, symbol, count);
    todo!()
}
""",
        solution=r"""
use futures_util::StreamExt;
use serde::Deserialize;
use std::net::SocketAddr;
use tokio_tungstenite::tungstenite::Message;

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Tick {
    pub symbol: String,
    pub price: f64,
    pub qty: f64,
}

pub async fn collect_ticks(
    addr: SocketAddr,
    symbol: &str,
    count: usize,
) -> Result<Vec<Tick>, String> {
    if count == 0 {
        return Ok(Vec::new());
    }
    let (mut ws, _response) = tokio_tungstenite::connect_async(format!("ws://{addr}"))
        .await
        .map_err(|e| e.to_string())?;
    let mut ticks = Vec::with_capacity(count);
    while ticks.len() < count {
        match ws.next().await {
            Some(Ok(Message::Text(text))) => {
                let tick: Tick = serde_json::from_str(text.as_str()).map_err(|e| e.to_string())?;
                if tick.symbol == symbol {
                    ticks.push(tick);
                }
            }
            Some(Ok(Message::Close(_))) | None => {
                return Err("feed closed before enough ticks".to_string());
            }
            Some(Ok(_)) => {}
            Some(Err(e)) => return Err(e.to_string()),
        }
    }
    Ok(ticks)
}
""",
        wrong=r"""
use futures_util::StreamExt;
use serde::Deserialize;
use std::net::SocketAddr;
use tokio_tungstenite::tungstenite::Message;

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Tick {
    pub symbol: String,
    pub price: f64,
    pub qty: f64,
}

pub async fn collect_ticks(
    addr: SocketAddr,
    symbol: &str,
    count: usize,
) -> Result<Vec<Tick>, String> {
    // Wrong: forgets to filter by the requested symbol.
    let _ = symbol;
    if count == 0 {
        return Ok(Vec::new());
    }
    let (mut ws, _response) = tokio_tungstenite::connect_async(format!("ws://{addr}"))
        .await
        .map_err(|e| e.to_string())?;
    let mut ticks = Vec::with_capacity(count);
    while ticks.len() < count {
        match ws.next().await {
            Some(Ok(Message::Text(text))) => {
                let tick: Tick = serde_json::from_str(text.as_str()).map_err(|e| e.to_string())?;
                ticks.push(tick);
            }
            Some(Ok(Message::Close(_))) | None => {
                return Err("feed closed before enough ticks".to_string());
            }
            Some(Ok(_)) => {}
            Some(Err(e)) => return Err(e.to_string()),
        }
    }
    Ok(ticks)
}
""",
        test=r"""
use exercise::*;
use futures_util::SinkExt;
use std::time::Duration;
use tokio::net::TcpListener;
use tokio::time::timeout;
use tokio_tungstenite::tungstenite::Message;

async fn spawn_feed(messages: Vec<String>) -> std::net::SocketAddr {
    let listener = TcpListener::bind("127.0.0.1:0").await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(async move {
        while let Ok((stream, _)) = listener.accept().await {
            let messages = messages.clone();
            tokio::spawn(async move {
                let mut ws = match tokio_tungstenite::accept_async(stream).await {
                    Ok(ws) => ws,
                    Err(_) => return,
                };
                for message in messages {
                    if ws.send(Message::Text(message.into())).await.is_err() {
                        return;
                    }
                }
                let _ = ws.close(None).await;
            });
        }
    });
    addr
}

fn tick_json(symbol: &str, price: f64, qty: f64) -> String {
    format!(r#"{{"symbol":"{symbol}","price":{price},"qty":{qty}}}"#)
}

#[tokio::test]
async fn collects_only_requested_symbol() {
    let addr = spawn_feed(vec![
        tick_json("BTCUSDT", 100.0, 1.0),
        tick_json("ETHUSDT", 2000.0, 2.0),
        tick_json("ETHUSDT", 2010.0, 0.5),
        tick_json("BTCUSDT", 101.0, 1.0),
    ])
    .await;
    let ticks = timeout(
        Duration::from_secs(5),
        collect_ticks(addr, "ETHUSDT", 2),
    )
    .await
    .expect("must not hang")
    .expect("feed works");
    assert_eq!(
        ticks,
        vec![
            Tick { symbol: "ETHUSDT".into(), price: 2000.0, qty: 2.0 },
            Tick { symbol: "ETHUSDT".into(), price: 2010.0, qty: 0.5 },
        ]
    );
}

#[tokio::test]
async fn errors_when_feed_closes_early() {
    let addr = spawn_feed(vec![tick_json("ETHUSDT", 2000.0, 2.0)]).await;
    let result = timeout(
        Duration::from_secs(5),
        collect_ticks(addr, "ETHUSDT", 2),
    )
    .await
    .expect("must not hang");
    assert!(result.is_err(), "expected error, got {result:?}");
}

#[tokio::test]
async fn zero_count_returns_empty_without_connecting() {
    let unused_addr: std::net::SocketAddr = "127.0.0.1:1".parse().unwrap();
    let ticks = timeout(
        Duration::from_secs(2),
        collect_ticks(unused_addr, "ETHUSDT", 0),
    )
    .await
    .expect("must not hang")
    .expect("zero count never connects");
    assert!(ticks.is_empty());
}
""",
        hints=[
            "count == 0을 먼저 처리한 뒤 connect_async(format!(\"ws://{addr}\"))로 연결한다.",
            "Message::Text(text)를 serde_json::from_str::<Tick>(text.as_str())로 파싱하고 symbol이 같을 때만 push한다.",
            "while ticks.len() < count로 반복하고, None 또는 Close를 만나면 Err를 반환한다.",
        ],
        learned="WebSocket JSON 피드에서 심볼을 필터링해 원하는 개수만 수집하고 조기 종료를 오류로 구분하는 법을 익혔다.",
        why="시세 피드에는 여러 심볼이 섞여 오므로 클라이언트가 관심 심볼만 골라야 한다. count개를 채우기 전에 연결이 닫히는 것은 정상 종료가 아니라 오류이므로 호출자가 재연결 여부를 판단할 수 있어야 한다.",
        compiler="serde::Deserialize derive가 Tick을 JSON에서 역직렬화한다. Tick의 f64 필드는 정수 JSON도 받아들인다. text.as_str()는 tungstenite 0.30의 Utf8Bytes를 &str로 빌려온다.",
        runtime="connect_async와 ws.next().await는 모두 비동기이며, 서버가 보낸 메시지를 순서대로 읽는다. 서버가 Close 프레임을 보내면 next()는 Close를 반환하고 그 다음에 None이 온다.",
        mistakes=[
            "심볼 필터를 잊으면 다른 심볼의 가격이 전략으로 섞여 들어간다.",
            "count개를 채웠는데도 계속 읽어 무한 피드에서 종료하지 못한다.",
            "deserialize 오류를 무시하고 다음 메시지로 넘어가면 잘못된 피드를 감지하지 못한다.",
        ],
        real_world="거래소 WebSocket 시세 구독 클라이언트는 보통 구독 메시지를 보낸 뒤 text 프레임을 JSON으로 파싱해 symbol별로 fan-out한다. 그 뒤 broadcast 채널로 전략/기록 태스크에 분배하는 구조(Chapter 13)로 연결된다.",
    ),
    ex(
        id="106", slug="retry_order_backoff", title="지수 백오프 주문 재시도와 가상 시간 테스트", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="주문 시도 결과 슬라이스를 받아 실패 시 base_delay * 2^attempt 만큼 sleep한 뒤 재시도하고, 성공한 시도 인덱스(0-based) 또는 Err(\"exhausted\")를 반환한다.",
        theory="거래소 주문 API는 일시적 오류(rate limit, timeout)가 흔하므로 지수 백오프 재시도가 기본이다. attempt i가 실패하면 다음 시도 전에 base_delay * 2^i 만큼 기다린다. 마지막 시도가 실패하면 더 기다릴 필요가 없다. 이런 시간 의존 로직은 실제 sleep으로 테스트하면 느리고 불안정하므로 #[tokio::test(start_paused = true)]와 tokio::time::Instant를 사용한다. paused 런타임에서는 대기 중인 타이머가 없을 때만 가상 시간이 자동으로 다음 타이머까지 진행되므로, sleep 총합을 정확히 검증할 수 있다.",
        apis=["#[tokio::test(start_paused = true)]", "tokio::time::sleep", "tokio::time::Instant", "Duration * u32"],
        requirements=["outcomes가 비어 있으면 Err(\"exhausted\")를 반환하시오.", "outcomes[i]가 true이면 i를 Ok(i)로 반환하시오.", "i번째 실패 후 다음 시도가 있으면 base_delay * 2^i 만큼 sleep하시오.", "마지막 시도가 실패하면 추가 sleep 없이 Err(\"exhausted\")를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "std::thread::sleep을 사용하지 마시오."],
        tests=["first_try_success_does_not_sleep", "exponential_backoff_until_success", "exhausted_does_not_sleep_after_last_attempt", "empty_outcomes_is_exhausted"],
        stub="""
use std::time::Duration;

pub async fn retry_order(outcomes: &[bool], base_delay: Duration) -> Result<usize, &'static str> {
    let _ = (outcomes, base_delay);
    todo!()
}
""",
        solution=r"""
use std::time::Duration;

pub async fn retry_order(outcomes: &[bool], base_delay: Duration) -> Result<usize, &'static str> {
    if outcomes.is_empty() {
        return Err("exhausted");
    }
    for (i, ok) in outcomes.iter().enumerate() {
        if *ok {
            return Ok(i);
        }
        if i + 1 < outcomes.len() {
            tokio::time::sleep(base_delay * (1u32 << i)).await;
        }
    }
    Err("exhausted")
}
""",
        wrong=r"""
use std::time::Duration;

pub async fn retry_order(outcomes: &[bool], base_delay: Duration) -> Result<usize, &'static str> {
    // Wrong: constant delay instead of exponential backoff.
    if outcomes.is_empty() {
        return Err("exhausted");
    }
    for (i, ok) in outcomes.iter().enumerate() {
        if *ok {
            return Ok(i);
        }
        if i + 1 < outcomes.len() {
            tokio::time::sleep(base_delay).await;
        }
    }
    Err("exhausted")
}
""",
        test=r"""
use exercise::*;
use std::time::Duration;
use tokio::time::Instant;

#[tokio::test(start_paused = true)]
async fn first_try_success_does_not_sleep() {
    let start = Instant::now();
    let result = retry_order(&[true, true], Duration::from_millis(100)).await;
    assert_eq!(result, Ok(0));
    assert_eq!(start.elapsed(), Duration::ZERO);
}

#[tokio::test(start_paused = true)]
async fn exponential_backoff_until_success() {
    let start = Instant::now();
    let result = retry_order(&[false, false, false, true], Duration::from_millis(100)).await;
    assert_eq!(result, Ok(3));
    // Sleeps after attempt 0, 1, 2 failures: 100 + 200 + 400 = 700ms.
    assert_eq!(start.elapsed(), Duration::from_millis(700));
}

#[tokio::test(start_paused = true)]
async fn exhausted_does_not_sleep_after_last_attempt() {
    let start = Instant::now();
    let result = retry_order(&[false, false, false], Duration::from_millis(50)).await;
    assert_eq!(result, Err("exhausted"));
    // Sleeps only before attempts 1 and 2: 50 + 100 = 150ms.
    assert_eq!(start.elapsed(), Duration::from_millis(150));
}

#[tokio::test(start_paused = true)]
async fn empty_outcomes_is_exhausted() {
    let result = retry_order(&[], Duration::from_secs(1)).await;
    assert_eq!(result, Err("exhausted"));
}
""",
        hints=[
            "outcomes를 순회하다 true를 만나면 Ok(i)를 반환한다. 빈 슬라이스는 즉시 Err(\"exhausted\")다.",
            "i번째가 false이고 뒤에 시도가 더 있으면 tokio::time::sleep(base_delay * (1u32 << i)).await를 호출한다.",
            "테스트는 start_paused = true이므로 sleep 시간의 합이 tokio::time::Instant 경과 시간과 정확히 같아진다.",
        ],
        learned="지수 백오프 재시도 루프를 tokio::time::sleep으로 작성하고, start_paused 가상 시간으로 대기 시간을 sleep 없이 검증하는 법을 익혔다.",
        why="타이머 기반 로직을 실제 시간으로 테스트하면 테스트가 느려지고 스케줄링에 따라 불안정해진다. start_paused 런타임은 타이머가 있을 때만 시간을 진행시키므로 sleep 총합을 결정적으로 검증할 수 있다. 마지막 실패 뒤 sleep하지 않는 것도 계약의 일부다.",
        compiler="Duration * u32는 표준 라이브러리에 구현돼 있다. 1u32 << i에서 i는 usize지만 Shift<usize>가 구현돼 있다. test 속성의 start_paused = true는 tokio의 test-util feature가 필요하며 workspace에서 활성화돼 있다.",
        runtime="paused 런타임에서 현재 태스크가 sleep().await로 대기하면 런타임이 가상 시간을 그 타이머의 만료 시각까지 즉시 진행시킨다. 따라서 실제 벽시계 시간은 거의 소요되지 않는다.",
        mistakes=[
            "매 실패마다 같은 delay를 써서 지수 백오프가 되지 않는다.",
            "마지막 시도 실패 후에도 sleep해 불필요한 지연을 추가한다.",
            "std::thread::sleep을 async 함수 안에서 호출해 런타임 워커 스레드를 막는다.",
        ],
        real_world="주문 제출, 취소, 잔고 조회 같은 거래소 REST/WebSocket 요청에서 rate limit이나 일시 오류가 나면 지수 백오프 + 최대 시도 횟수로 재시도한다. CI에서는 start_paused로 타이밍 로직을 ms 단위로 검증한다.",
    ),
    ex(
        id="107", slug="integration_quiz_tick_pipeline", title="Integration Quiz: 시세 수집 루프", difficulty="Advanced", kind="Integration Quiz", time_minutes=12,
        objective="시세 채널에서 tick을 모으되 max_gap 동안 끊기면 stale, 채널이 닫히면 closed, max_ticks개를 채우면 full로 종료해 (수집한 tick, 종료 사유)를 반환한다.",
        theory="앞에서 배운 select!, sleep 취소, 채널 종료 구분, start_paused 가상 시간을 하나의 루프로 조합한다. 각 tick을 기다리는 매 반복에서 recv()와 sleep(max_gap)을 경쟁시키고, 결과에 따라 누적 Vec과 종료 사유를 돌려준다. max_ticks == 0은 기다리지 않고 즉시 full이다. 종료 사유는 'stale' | 'closed' | 'full' 중 하나다.",
        apis=["tokio::select!", "mpsc::Receiver::recv", "tokio::time::sleep", "#[tokio::test(start_paused = true)]"],
        requirements=["max_ticks == 0이면 기다리지 않고 (Vec::new(), \"full\")을 반환하시오.", "tick을 받을 때마다 Vec에 순서대로 push하시오.", "max_ticks개를 모으면 즉시 (ticks, \"full\")을 반환하시오.", "max_ticks개를 모으기 전에 채널이 닫히면 (ticks, \"closed\"), max_gap 동안 tick이 없으면 (ticks, \"stale\")을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "종료 사유 문자열은 정확히 \"full\", \"closed\", \"stale\" 중 하나여야 한다."],
        tests=["collects_until_max_ticks", "stops_on_stale_after_partial_ticks", "reports_closed_channel", "zero_max_ticks_returns_full_immediately"],
        stub="""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    let _ = (rx, max_gap, max_ticks);
    todo!()
}
""",
        solution=r"""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    let mut ticks = Vec::with_capacity(max_ticks);
    while ticks.len() < max_ticks {
        tokio::select! {
            tick = rx.recv() => match tick {
                Some(price) => ticks.push(price),
                None => return (ticks, "closed"),
            },
            _ = tokio::time::sleep(max_gap) => return (ticks, "stale"),
        }
    }
    (ticks, "full")
}
""",
        wrong=r"""
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    // Wrong: reports a stale feed as "closed".
    let mut ticks = Vec::with_capacity(max_ticks);
    while ticks.len() < max_ticks {
        tokio::select! {
            tick = rx.recv() => match tick {
                Some(price) => ticks.push(price),
                None => return (ticks, "closed"),
            },
            _ = tokio::time::sleep(max_gap) => return (ticks, "closed"),
        }
    }
    (ticks, "full")
}
""",
        test=r"""
use exercise::*;
use std::time::Duration;
use tokio::sync::mpsc;
use tokio::time::{timeout, Instant};

#[tokio::test(start_paused = true)]
async fn collects_until_max_ticks() {
    let (tx, mut rx) = mpsc::channel(4);
    for price in [10, 11, 12] {
        tx.send(price).await.unwrap();
    }
    let result = timeout(
        Duration::from_secs(2),
        collect_until_gap(&mut rx, Duration::from_millis(250), 2),
    )
    .await
    .expect("must not hang");
    assert_eq!(result, (vec![10, 11], "full"));
}

#[tokio::test(start_paused = true)]
async fn stops_on_stale_after_partial_ticks() {
    let (tx, mut rx) = mpsc::channel(4);
    tx.send(10).await.unwrap();
    let start = Instant::now();
    let result = timeout(
        Duration::from_secs(2),
        collect_until_gap(&mut rx, Duration::from_millis(250), 3),
    )
    .await
    .expect("must not hang");
    assert_eq!(result, (vec![10], "stale"));
    assert_eq!(Instant::now() - start, Duration::from_millis(250));
}

#[tokio::test(start_paused = true)]
async fn reports_closed_channel() {
    let (tx, mut rx) = mpsc::channel(4);
    tx.send(10).await.unwrap();
    drop(tx);
    let result = timeout(
        Duration::from_secs(2),
        collect_until_gap(&mut rx, Duration::from_millis(250), 3),
    )
    .await
    .expect("must not hang");
    assert_eq!(result, (vec![10], "closed"));
}

#[tokio::test(start_paused = true)]
async fn zero_max_ticks_returns_full_immediately() {
    let (_tx, mut rx) = mpsc::channel::<i64>(4);
    let start = Instant::now();
    let result = timeout(
        Duration::from_secs(2),
        collect_until_gap(&mut rx, Duration::from_secs(1), 0),
    )
    .await
    .expect("must not hang");
    assert_eq!(result, (Vec::new(), "full"));
    assert_eq!(Instant::now() - start, Duration::ZERO);
}
""",
        hints=[
            "103번의 select!(recv, sleep) 패턴을 while ticks.len() < max_ticks 루프 안에 넣는다.",
            "recv 결과가 Some이면 push, None이면 지금까지 모은 ticks와 \"closed\"를 반환한다. sleep이 먼저 완료되면 \"stale\"이다.",
            "max_ticks == 0이면 while 조건이 바로 거짓이므로 루프를 건너뛰고 (ticks, \"full\")이 반환된다.",
        ],
        learned="select! 기반 수집 루프에서 정상 완료(full), 피드 단절(closed), 시세 정체(stale)를 구분하는 종합 패턴을 익혔다.",
        why="각 반복에서 recv와 sleep을 경쟁시키면 시세가 올 때마다 deadline이 새로 시작된다. 루프 종료 조건을 max_ticks와 두 종료 사유로 분리하면 상위 전략 태스크가 재구독 여부를 결정할 수 있다.",
        compiler="while 루프 안의 return이 함수 반환 타입 (Vec<i64>, &'static str)과 일치해야 한다. select! branch 결과를 match로 풀어 제어 흐름을 명확히 하면 타입 추론이 쉬워진다.",
        runtime="start_paused 런타임에서 대기 중인 타이머가 있으면 가상 시간이 자동 진행된다. tick이 즉시 도착한 경우 sleep은 poll되지 않았거나 패배 후 drop되어 시간이 흐르지 않는다.",
        mistakes=[
            "stale과 closed를 같은 사유로 처리하면 재연결/구독 갱신 정책을 구분할 수 없다.",
            "max_ticks개를 채운 뒤에도 계속 recv를 기다려 루프를 빠져나오지 못한다.",
            "sleep Future를 루프 밖에서 한 번만 만들어 재사용하면 deadline이 tick마다 리셋되지 않는다.",
        ],
        real_world="거래소 WebSocket 구독 태스크는 보통 'N개 수집 후 정상 종료', '연결 종료', 'heartbeat/stale 타임아웃'을 구분해 상위 supervisor에 보고하고 재연결 정책을 결정한다.",
    ),
]

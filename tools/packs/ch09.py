from ._base import ex

CHAPTER = {
    "code": "09",
    "title": "Select and Cancellation",
    "dir": "09_select_and_cancellation",
    "summary": "select!, timeout, Future 취소, abort, cancellation safety, CancellationToken, graceful shutdown",
    "intro": """
Tokio에서 Future를 중단하는 기본 메커니즘은 **drop**이다. `select!`에서 선택되지 않은 branch의 Future는 drop되고, `timeout`은 시간이 지나면 안쪽 Future를 drop하며, `JoinHandle::abort()`는 태스크가 다음 poll 지점에서 중단되도록 표시한다. 별도의 강제 중단 신호를 주입하는 것이 아니라 Future를 더 이상 poll하지 않음으로써 취소가 일어난다는 점이 중요하다.

따라서 "취소해도 안전한가(cancellation safety)"는 API마다 다르다. `mpsc::Receiver::recv`처럼 취소해도 메시지를 잃지 않는 연산이 있는 반면, `read_exact`처럼 일부 데이터를 읽은 뒤 취소되면 그 진행 상황을 잃는 연산도 있다. `CancellationToken`은 여러 태스크에 cooperative shutdown 신호를 전파하는 데 사용한다. Graceful shutdown은 새 작업을 받지 않고, 이미 큐에 들어온 작업은 모두 처리한 뒤 종료하는 것이다.
""",
    "goals": [
        "select!로 먼저 완료되는 Future를 기다리고, 선택되지 않은 Future가 drop됨을 이해한다.",
        "timeout으로 작업 시간을 제한하고 Err로 변환한다.",
        "Future를 drop하면 await 지점에서 취소된다는 것을 관찰한다.",
        "JoinHandle::abort와 JoinError::is_cancelled를 사용한다.",
        "주요 Tokio 연산의 cancellation safety를 구분한다.",
        "CancellationToken으로 협력적 취소를 전파하고, 큐에 남은 작업을 drain하는 graceful shutdown을 구현한다.",
    ],
    "notes": "테스트는 paused 시간과 timeout을 사용해 취소가 예상 시점에 일어나는지 확인한다. select!의 동률(tie)은 무작위로 선택되므로 테스트에서 동률을 피하거나 biased를 명시한다.",
    "docs": [
        ("tokio::select!", "https://docs.rs/tokio/latest/tokio/macro.select.html"),
        ("tokio::time::timeout", "https://docs.rs/tokio/latest/tokio/time/fn.timeout.html"),
        ("Tokio Tutorial - Select", "https://tokio.rs/tokio/tutorial/select"),
        ("Tokio Tutorial - Graceful Shutdown", "https://tokio.rs/tokio/tutorial/graceful-shutdown"),
        ("tokio_util::sync::CancellationToken", "https://docs.rs/tokio-util/latest/tokio_util/sync/struct.CancellationToken.html"),
    ],
}

EXERCISES = [
    ex(
        id="068", slug="select_macro", title="tokio::select!", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="tokio::select!로 먼저 끝나는 sleep을 고르고, 선택되지 않은 Future가 drop된다는 것을 확인한다.",
        theory="tokio::select!는 여러 Future를 동시에 poll하다가 가장 먼저 완료된 branch를 실행하고 나머지 Future는 drop한다. 두 sleep의 지연이 다르면 짧은 쪽이 먼저 완료된다. 지연이 같으면 select!는 공정성을 위해 무작위로 branch를 고르므로 동률 결과는 예측하면 안 된다.",
        apis=["tokio::select!", "tokio::time::sleep", "branch pattern `_ = future => value`"],
        requirements=["a_ms와 b_ms 지연의 sleep을 select!로 동시에 기다리시오.", "a가 먼저 끝나면 \"a\", b가 먼저 끝나면 \"b\"를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "두 sleep을 순차적으로 await하지 마시오."],
        tests=["a_finishes_first", "b_finishes_first", "zero_and_large_delays"],
        stub="""
use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, b_ms: u64) -> &'static str {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, b_ms: u64) -> &'static str {
    tokio::select! {
        _ = sleep(Duration::from_millis(a_ms)) => "a",
        _ = sleep(Duration::from_millis(b_ms)) => "b",
    }
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, _b_ms: u64) -> &'static str {
    // Wrong: always waits for a and reports "a".
    sleep(Duration::from_millis(a_ms)).await;
    "a"
}
""",
        test=r"""
use exercise::first_ready;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn a_finishes_first() {
    let result = tokio::time::timeout(Duration::from_secs(5), first_ready(10, 30))
        .await
        .expect("first_ready timed out");
    assert_eq!(result, "a");
    let result = tokio::time::timeout(Duration::from_secs(5), first_ready(0, 50))
        .await
        .expect("first_ready timed out");
    assert_eq!(result, "a");
}

#[tokio::test(start_paused = true)]
async fn b_finishes_first() {
    let result = tokio::time::timeout(Duration::from_secs(5), first_ready(30, 10))
        .await
        .expect("first_ready timed out");
    assert_eq!(result, "b");
    let result = tokio::time::timeout(Duration::from_secs(5), first_ready(50, 0))
        .await
        .expect("first_ready timed out");
    assert_eq!(result, "b");
}

#[tokio::test(start_paused = true)]
async fn zero_and_large_delays() {
    // Avoid equal delays: select! chooses randomly on ties.
    assert_eq!(first_ready(0, 50).await, "a");
    assert_eq!(first_ready(50, 0).await, "b");
    let result = tokio::time::timeout(Duration::from_secs(5), first_ready(10_000, 250))
        .await
        .expect("first_ready timed out");
    assert_eq!(result, "b");
}
""",
        hints=[
            "두 Future를 동시에 기다리다 먼저 완료되는 branch를 실행하려면 select! 매크로를 사용한다.",
            "tokio::select! { _ = sleep(Duration::from_millis(a_ms)) => \"a\", _ = sleep(Duration::from_millis(b_ms)) => \"b\", } 각 branch의 결과 타입이 같아야 한다.",
            "1) select! 시작 2) a sleep branch => \"a\" 3) b sleep branch => \"b\".",
        ],
        learned="select!가 여러 Future 중 먼저 완료된 branch를 선택하고 나머지를 drop한다는 것을 익혔다.",
        why="두 sleep이 동시에 시작되고 더 짧은 지연의 타이머가 먼저 만료되어 해당 branch가 실행된다. 다른 branch의 sleep Future는 select!가 반환되면서 drop되어 타이머가 취소된다.",
        compiler="각 branch는 같은 타입(&'static str)을 반환해야 한다. select!는 모든 branch Future를 하나의 Future로 합성한다.",
        runtime="select!는 매 poll에서 모든 branch를 poll한다. 어느 것도 준비되지 않으면 Pending이 되어 waker를 등록한다. 동률이면 무작위 순서로 branch를 고르므로 동률 결과에 의존하면 안 된다.",
        mistakes=["동률일 때 특정 branch가 이긴다고 가정하는 경우", "select!가 새 스레드를 만든다고 생각하는 경우", "branch 안에서 await를 호출해 다른 branch의 완료를 막는 경우"],
        real_world="여러 거래소 피드 중 먼저 도착한 시세, 요청과 타임아웃 중 먼저 끝나는 쪽, 종료 신호와 작업 완료 중 먼저 오는 쪽을 처리할 때 select!가 기본 도구다.",
    ),
    ex(
        id="069", slug="select_multiple_channels", title="여러 채널 동시 대기", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="select!로 두 oneshot 응답 채널을 동시에 기다리고, 먼저 도착한 메시지의 출처와 값을 반환한다.",
        theory="select!는 서로 다른 타입의 Future도 함께 기다릴 수 있다. 여기서는 두 지연 후 oneshot으로 값을 보내는 태스크를 만들고, select!로 두 Receiver 중 먼저 완료되는 쪽을 고른다. 출처를 구분해야 하므로 각 branch가 (\"a\", value) 또는 (\"b\", value)를 반환하게 한다. 같은 시각에 도착할 수 있는 경우에는 biased를 사용해 우선순위를 명시할 수 있다.",
        apis=["tokio::select!", "oneshot::Receiver", "tokio::spawn", "tokio::time::sleep"],
        requirements=["a_ms 후 a_value를 보내는 태스크와 b_ms 후 b_value를 보내는 태스크를 spawn하시오.", "select!로 먼저 도착한 응답을 기다려 (\"a\", a_value) 또는 (\"b\", b_value)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["first_channel_wins", "second_channel_wins", "preserves_payload"],
        stub="""
use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    todo!()
}
""",
        solution=r"""
use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    let (tx_a, rx_a) = oneshot::channel();
    let (tx_b, rx_b) = oneshot::channel();
    tokio::spawn(async move {
        sleep(Duration::from_millis(a_ms)).await;
        let _ = tx_a.send(a_value);
    });
    tokio::spawn(async move {
        sleep(Duration::from_millis(b_ms)).await;
        let _ = tx_b.send(b_value);
    });

    tokio::select! {
        biased;
        received = rx_a => ("a", received.expect("a sender dropped")),
        received = rx_b => ("b", received.expect("b sender dropped")),
    }
}
""",
        wrong=r"""
use tokio::sync::oneshot;
use tokio::time::{sleep, Duration};

pub async fn first_message(
    a_ms: u64,
    a_value: i32,
    _b_ms: u64,
    b_value: i32,
) -> (&'static str, i32) {
    // Wrong: always waits for channel A and ignores channel B's arrival time.
    let (tx_a, rx_a) = oneshot::channel();
    let (tx_b, rx_b) = oneshot::channel();
    tokio::spawn(async move {
        sleep(Duration::from_millis(a_ms)).await;
        let _ = tx_a.send(a_value);
    });
    tokio::spawn(async move {
        sleep(Duration::from_millis(_b_ms)).await;
        let _ = tx_b.send(b_value);
    });
    drop(rx_b);
    ("a", rx_a.await.unwrap())
}
""",
        test=r"""
use exercise::first_message;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn first_channel_wins() {
    let result = tokio::time::timeout(Duration::from_secs(5), first_message(10, 100, 40, 200))
        .await
        .expect("first_message timed out");
    assert_eq!(result, ("a", 100));
}

#[tokio::test(start_paused = true)]
async fn second_channel_wins() {
    let result = tokio::time::timeout(Duration::from_secs(5), first_message(40, 100, 10, 200))
        .await
        .expect("first_message timed out");
    assert_eq!(result, ("b", 200));
}

#[tokio::test(start_paused = true)]
async fn preserves_payload() {
    let result = tokio::time::timeout(Duration::from_secs(5), first_message(250, -7, 5, 999))
        .await
        .expect("first_message timed out");
    assert_eq!(result, ("b", 999));
}
""",
        hints=[
            "각 지연 뒤 oneshot Sender로 값을 보내는 태스크를 두 개 spawn한다. main에서는 두 Receiver를 select!로 기다린다.",
            "let (tx_a, rx_a) = oneshot::channel(); ... select! { biased; v = rx_a => (\"a\", v.unwrap()), v = rx_b => (\"b\", v.unwrap()), }. 먼저 도착한 쪽이 완료된다.",
            "1) 두 oneshot channel 생성 2) 각각 sleep 후 send하는 태스크 spawn 3) select!로 rx_a/rx_b 대기 4) (출처, 값) 반환.",
        ],
        learned="select!가 서로 다른 Future(oneshot Receiver)를 동시에 기다리고, 먼저 완료된 쪽의 결과와 출처를 반환할 수 있다는 것을 익혔다.",
        why="두 태스크가 각자 sleep 뒤 oneshot으로 값을 보낸다. 더 짧은 지연의 Sender가 먼저 값을 보내 해당 Receiver가 Ready가 되고, select!가 그 branch를 실행한다. 다른 Receiver와 Sender는 drop된다.",
        compiler="두 branch 모두 (&'static str, i32)를 반환하므로 select!의 결과 타입이 일관된다. biased는 동시에 준비된 경우 첫 번째 branch를 우선시킨다.",
        runtime="select!는 두 oneshot Receiver를 poll한다. 값이 아직 없으면 Pending이 되고, Sender가 값을 보내면 waker가 깨운다. 선택되지 않은 Receiver는 drop된다.",
        mistakes=["동률일 때의 승자를 가정하는 경우", "select! branch에서 rx.await를 다시 호출하는 경우(이미 완료된 Future를 다시 await)", "Sender를 drop해 Receiver가 에러를 내게 하고 unwrap하는 경우"],
        real_world="주문 응답과 취소 신호, 두 거래소의 견적 응답, 작업 완료와 타임아웃을 동시에 기다릴 때 사용하는 형태다.",
    ),
    ex(
        id="070", slug="timeout", title="Timeout", difficulty="Intermediate", kind="Implementation", time_minutes=6,
        objective="tokio::time::timeout으로 작업 시간을 제한하고 Ok/Err로 변환한다.",
        theory="tokio::time::timeout(duration, future)는 future가 duration 안에 완료되면 Ok(output)을, 시간이 지나면 Err(Elapsed)를 반환한다. 시간이 지나면 안쪽 future는 drop되어 취소된다. 반환 타입이 Result이므로 호출자는 타임아웃을 명시적으로 처리해야 한다.",
        apis=["tokio::time::timeout", "Elapsed", "Duration", "tokio::time::sleep"],
        requirements=["work_ms만큼 sleep한 뒤 \"done\"을 반환하는 작업을 만드시오.", "limit_ms 안에 끝나면 Ok(\"done\"), 초과하면 Err(\"timeout\")을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["returns_done_within_limit", "returns_timeout_when_exceeded", "zero_work_and_zero_limit"],
        stub="""
use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, limit_ms: u64) -> Result<&'static str, &'static str> {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, limit_ms: u64) -> Result<&'static str, &'static str> {
    let work = async {
        sleep(Duration::from_millis(work_ms)).await;
        "done"
    };
    match tokio::time::timeout(Duration::from_millis(limit_ms), work).await {
        Ok(value) => Ok(value),
        Err(_elapsed) => Err("timeout"),
    }
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration};

pub async fn with_timeout(work_ms: u64, _limit_ms: u64) -> Result<&'static str, &'static str> {
    // Wrong: never enforces the time limit.
    sleep(Duration::from_millis(work_ms)).await;
    Ok("done")
}
""",
        test=r"""
use exercise::with_timeout;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn returns_done_within_limit() {
    let start = tokio::time::Instant::now();
    let result = tokio::time::timeout(Duration::from_secs(5), with_timeout(30, 100))
        .await
        .expect("outer timeout");
    assert_eq!(result, Ok("done"));
    assert_eq!(start.elapsed().as_millis() as u64, 30);
}

#[tokio::test(start_paused = true)]
async fn returns_timeout_when_exceeded() {
    let start = tokio::time::Instant::now();
    let result = tokio::time::timeout(Duration::from_secs(5), with_timeout(150, 50))
        .await
        .expect("outer timeout");
    assert_eq!(result, Err("timeout"));
    assert_eq!(start.elapsed().as_millis() as u64, 50, "timeout should fire at the limit");
}

#[tokio::test(start_paused = true)]
async fn zero_work_and_zero_limit() {
    let result = with_timeout(0, 5).await;
    assert_eq!(result, Ok("done"));
    let result = with_timeout(10, 0).await;
    assert_eq!(result, Err("timeout"));
}
""",
        hints=[
            "Tokio의 timeout 함수는 Future와 Duration을 받아 Result<Output, Elapsed>를 돌려준다. 안쪽 작업을 async 블록으로 만들어 넘긴다.",
            "let work = async { sleep(Duration::from_millis(work_ms)).await; \"done\" }; tokio::time::timeout(Duration::from_millis(limit_ms), work).await를 match로 Ok/Err 변환한다.",
            "1) work async 블록 정의 2) timeout(limit, work).await 3) Ok(v) => Ok(v), Err(_) => Err(\"timeout\").",
        ],
        learned="timeout이 작업을 감싸 Result로 시간 초과를 알리고, 초과 시 안쪽 Future를 drop해 취소한다는 것을 익혔다.",
        why="안쪽 sleep 타이머와 timeout 타이머가 동시에 시작된다. work_ms < limit_ms이면 sleep이 먼저 끝나 Ok(\"done\")이 되고, work_ms > limit_ms이면 timeout 타이머가 먼저 끝나 Err(Elapsed)를 반환하며 work Future가 drop된다.",
        compiler="timeout의 반환 타입은 Result<F::Output, Elapsed>다. match로 두 경우를 처리해야 함수의 Result<&str, &str>과 타입이 맞는다.",
        runtime="timeout은 안쪽 Future를 poll하다가 시간이 지나면 안쪽 Future를 drop하고 Err를 반환한다. drop된 Future의 타이머와 상태는 정리된다.",
        mistakes=["timeout의 Result에서 Elapsed를 무시하고 unwrap하는 경우", "timeout을 중첩해 바깥 timeout이 안쪽 timeout보다 짧아 의도와 다른 에러가 나는 경우", "작업이 취소될 때 부분 상태가 남지 않는지(cancellation safety) 확인하지 않는 경우"],
        real_world="거래소 API 호출, 주문 응답 대기, 헬스 체크, 연결 수립 등 모든 외부 I/O에 타임아웃을 두는 것이 원칙이다. 타임아웃 이후 재시도/취소 정책은 별도로 설계한다.",
    ),
    ex(
        id="071", slug="future_cancellation", title="Future Cancellation", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="Future를 await 중간에 drop하면 그 지점에서 취소되고 이후 코드가 실행되지 않는다는 것을 로그로 확인한다.",
        theory="async 블록은 상태 기계다. sleep().await에서 Pending이 된 상태에서 Future가 drop되면 그 이후의 코드(로그 push, 정리 등)는 실행되지 않는다. 이 문제에서는 timeout으로 10ms 만에 async 블록을 취소해 \"started\"만 기록되고 \"finished\"는 기록되지 않는 것을 확인한다.",
        apis=["Future drop", "tokio::time::timeout", "cancellation point", "Arc<Mutex<Vec<&'static str>>>"],
        requirements=["log에 \"started\"를 push하고 100ms sleep한 뒤 \"finished\"를 push하는 async 블록을 만드시오.", "그 블록을 10ms timeout으로 감싸 취소하시오.", "취소 후 log의 스냅샷을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "async 블록을 끝까지 await하지 마시오."],
        manual_review=["timeout으로 Future를 취소한 뒤 log를 읽는지 확인한다. finished가 기록되면 취소가 일어나지 않은 것이다."],
        tests=["cancels_at_await_point", "records_started_marker", "never_records_finished"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    let task_log = Arc::clone(&log);
    let work = async move {
        task_log.lock().expect("log poisoned").push("started");
        sleep(Duration::from_millis(100)).await;
        task_log.lock().expect("log poisoned").push("finished");
    };
    let _ = tokio::time::timeout(Duration::from_millis(10), work).await;
    let snapshot = log.lock().expect("log poisoned").clone();
    snapshot
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    // Wrong: awaits the work to completion, so "finished" is recorded.
    let task_log = Arc::clone(&log);
    let work = async move {
        task_log.lock().unwrap().push("started");
        sleep(Duration::from_millis(100)).await;
        task_log.lock().unwrap().push("finished");
    };
    work.await;
    let snapshot = log.lock().unwrap().clone();
    snapshot
}
""",
        test=r"""
use exercise::cancel_unfinished;
use std::sync::{Arc, Mutex};
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn cancels_at_await_point() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let start = tokio::time::Instant::now();
    let result = tokio::time::timeout(Duration::from_secs(5), cancel_unfinished(log.clone()))
        .await
        .expect("cancel_unfinished timed out");
    assert_eq!(start.elapsed().as_millis() as u64, 10, "cancellation should happen at 10ms");
    assert_eq!(result, vec!["started"]);
}

#[tokio::test(start_paused = true)]
async fn records_started_marker() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let _ = cancel_unfinished(log.clone()).await;
    assert_eq!(log.lock().unwrap().first().copied(), Some("started"));
}

#[tokio::test(start_paused = true)]
async fn never_records_finished() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let _ = cancel_unfinished(log.clone()).await;
    assert!(!log.lock().unwrap().contains(&"finished"));
    assert_eq!(log.lock().unwrap().len(), 1);
}
""",
        hints=[
            "timeout은 시간이 지나면 안쪽 Future를 drop한다. async 블록이 sleep().await에서 Pending인 동안 drop되면 그 뒤의 코드는 실행되지 않는다.",
            "log를 clone해 async move 블록으로 넘기고, 블록 안에서 push(\"started\") → sleep(100ms).await → push(\"finished\")를 한다. tokio::time::timeout(Duration::from_millis(10), work).await로 감싼다.",
            "1) task_log = Arc::clone(&log) 2) work = async move { push started; sleep(100ms).await; push finished; } 3) timeout(10ms, work).await 4) log 스냅샷 반환.",
        ],
        learned="Future를 중간에 drop하면 await 지점에서 취소되어 이후 코드가 실행되지 않으며, 이것이 Tokio 취소의 기본 메커니즘이라는 것을 확인했다.",
        why="work Future는 첫 poll에서 \"started\"를 push하고 sleep에서 Pending이 된다. 가상 시간 10ms에 timeout이 먼저 완료되어 work를 drop한다. drop된 상태 기계는 다시 poll되지 않으므로 sleep 이후의 push(\"finished\")는 실행되지 않는다.",
        compiler="work Future는 task_log(Arc)를 소유하고 log는 main에 남아 있다. await가 취소되어도 소유권 규칙은 그대로 적용되어 log를 안전하게 읽을 수 있다.",
        runtime="취소는 별도의 스레드나 신호가 아니라 Future를 drop하는 것이다. sleep Future의 Drop 구현이 타이머 등록을 해제한다. Drop 구현이 없는 일반 async 블록은 남은 상태를 그냥 버린다.",
        mistakes=["취소 시 정리 코드가 자동 실행될 것이라 기대하는 경우(Rust에는 async Drop이 없다)", "중요한 정리 작업을 async 블록 뒤에 두고 취소되면 실행된다고 생각하는 경우", "Future를 drop하지 않고 계속 들고 있어 취소가 안 되는 경우"],
        real_world="요청 타임아웃, 클라이언트 연결 끊김, select!의 패배한 branch에서 취소가 일어난다. 취소 시 부분 쓰기/부분 읽기를 어떻게 처리할지는 cancellation safety 문제로 이어진다(Exercise 073).",
    ),
    ex(
        id="072", slug="join_handle_abort", title="JoinHandle::abort", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="JoinHandle::abort로 실행 중인 태스크를 취소하고, await가 JoinError(is_cancelled)를 반환한다는 것을 확인한다.",
        theory="JoinHandle::abort()는 태스크에 취소를 요청한다. 태스크가 다음에 await 지점에서 poll될 때 취소되어 종료된다. 이미 완료된 태스크에는 효과가 없다. abort 후 JoinHandle.await는 Err(JoinError)를 반환하며 is_cancelled()가 true다. 이 문제에서는 1초 sleep 전에 abort해 \"finished\" 로그가 기록되지 않는 것을 확인한다.",
        apis=["JoinHandle::abort", "JoinHandle::await", "JoinError::is_cancelled", "tokio::task::yield_now"],
        requirements=["\"started\"를 push하고 1초 sleep한 뒤 \"finished\"를 push하는 태스크를 spawn하시오.", "태스크가 시작될 기회를 준 뒤 abort()를 호출하시오.", "JoinHandle.await의 에러에서 is_cancelled()를 확인하고, 로그 스냅샷과 함께 (스냅샷, 취소 여부)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "abort 후 JoinHandle.await를 호출하시오."],
        tests=["aborts_before_completion", "reports_cancelled_join_error", "repeatable"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    let task_log = Arc::clone(&log);
    let handle = tokio::spawn(async move {
        task_log.lock().expect("log poisoned").push("started".to_string());
        sleep(Duration::from_secs(1)).await;
        task_log.lock().expect("log poisoned").push("finished".to_string());
    });

    // Give the task one poll so it records "started" and parks on sleep.
    tokio::task::yield_now().await;
    handle.abort();

    let cancelled = match handle.await {
        Ok(()) => false,
        Err(join_error) => join_error.is_cancelled(),
    };
    let snapshot = log.lock().expect("log poisoned").clone();
    (snapshot, cancelled)
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    // Wrong: never aborts; waits the full second and records "finished".
    let task_log = Arc::clone(&log);
    let handle = tokio::spawn(async move {
        task_log.lock().unwrap().push("started".to_string());
        sleep(Duration::from_secs(1)).await;
        task_log.lock().unwrap().push("finished".to_string());
    });
    let cancelled = handle.await.is_err();
    let snapshot = log.lock().unwrap().clone();
    (snapshot, cancelled)
}
""",
        test=r"""
use exercise::abort_worker;
use std::sync::{Arc, Mutex};
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn aborts_before_completion() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let start = tokio::time::Instant::now();
    let (entries, cancelled) = tokio::time::timeout(Duration::from_secs(5), abort_worker(log.clone()))
        .await
        .expect("abort_worker timed out");
    assert_eq!(entries, vec!["started".to_string()]);
    assert!(cancelled);
    assert_eq!(start.elapsed().as_millis(), 0, "aborted task must not wait for the 1s sleep");
}

#[tokio::test(start_paused = true)]
async fn reports_cancelled_join_error() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let (_entries, cancelled) = abort_worker(log).await;
    assert!(cancelled, "JoinError::is_cancelled() must be true");
}

#[tokio::test(start_paused = true)]
async fn repeatable() {
    for _ in 0..3 {
        let log = Arc::new(Mutex::new(Vec::new()));
        let (entries, cancelled) = abort_worker(log.clone()).await;
        assert_eq!(entries.len(), 1);
        assert_eq!(entries[0], "started");
        assert!(cancelled);
        assert_eq!(*log.lock().unwrap(), entries);
    }
}
""",
        hints=[
            "태스크를 spawn한 뒤 yield_now().await로 한 번 실행되게 해 \"started\"가 기록되고 sleep에서 Pending이 되게 한다. 그다음 handle.abort()를 호출한다.",
            "let result = handle.await; canceled = matches!(result, Err(e) if e.is_cancelled()); log 스냅샷과 함께 반환한다.",
            "1) spawn(async { push started; sleep(1s).await; push finished; }) 2) yield_now().await 3) handle.abort() 4) match handle.await { Ok(_) => false, Err(e) => e.is_cancelled() } 5) (log 스냅샷, cancelled) 반환.",
        ],
        learned="abort가 태스크를 취소하고 JoinHandle.await가 JoinError(is_cancelled)로 이를 보고하며, 취소된 태스크는 sleep 이후 코드를 실행하지 않는다는 것을 확인했다.",
        why="yield_now로 워커가 한 번 poll되어 \"started\"를 기록하고 sleep에서 Pending이 된다. abort()는 태스크에 취소 표시를 하고, 다음 poll에서 태스크를 종료시킨다. JoinHandle.await는 Err(JoinError::Cancelled)를 받는다. sleep 뒤의 push는 실행되지 않는다.",
        compiler="JoinHandle<()>의 await 결과는 Result<(), JoinError>다. match로 Ok/Err를 나눠 is_cancelled()를 검사한다.",
        runtime="이미 완료된 태스크에 abort를 호출하면 아무 효과가 없고 JoinHandle은 Ok를 반환한다. abort 후에도 JoinHandle을 await해야 태스크가 정리되었음을 확인할 수 있다. abort한 JoinHandle을 그냥 drop하면 태스크는 백그라운드에서 취소되지만 완료를 기다리지 않는다.",
        mistakes=["abort만 호출하고 JoinHandle.await를 하지 않아 정리 완료를 기다리지 않는 경우", "이미 완료된 태스크에도 취소 에러가 온다고 생각하는 경우", "abort가 즉시 실행 중인 코드를 중단시킨다고 생각하는 경우(다음 await/poll 지점에서 취소)"],
        real_world="요청 타임아웃 시 핸들러 태스크를 중단하거나, 더 이상 필요 없는 백그라운드 폴링 태스크를 정리할 때 abort를 사용한다. 다만 abort는 정리 코드를 보장하지 않으므로 graceful shutdown에는 CancellationToken이 더 적합하다.",
    ),
    ex(
        id="073", slug="cancellation_safety", title="Cancellation Safety", difficulty="Advanced", kind="Prediction", time_minutes=8,
        objective="Tokio 주요 연산이 select!/timeout에서 취소되었을 때 안전한지 예측한다.",
        theory="Cancellation safety는 select!의 다른 branch가 이기거나 timeout이 발생해 Future가 drop되었을 때, 그 연산의 진행 상황을 잃지 않는지를 뜻한다. mpsc::Receiver::recv는 cancel safe다: 값이 준비되지 않아 Pending인 동안 취소되면 메시지를 잃지 않는다. oneshot Receiver와 Sleep도 Future를 drop해도 부분 상태가 없거나 값이 채널에 남아 있어 cancel safe로 간주된다. 반면 AsyncReadExt::read_exact와 AsyncWriteExt::write_all은 일부 바이트를 이미 읽거나 쓴 뒤 취소될 수 있으므로, 취소된 뒤 다시 호출하면 앞부분을 잃거나 중복될 수 있다. 이 문제는 실행 전에 각 연산의 cancel safety를 예측해 구조체에 채우는 Prediction 유형이다.",
        apis=["mpsc::Receiver::recv", "oneshot::Receiver", "tokio::time::Sleep", "AsyncReadExt::read_exact", "AsyncWriteExt::write_all"],
        requirements=["mpsc_recv: mpsc::Receiver::recv가 cancel safe인가?", "oneshot_receiver: oneshot Receiver를 select!에서 &mut로 기다리다 취소해도 안전한가?", "sleep: tokio::time::Sleep이 cancel safe인가?", "read_exact: AsyncReadExt::read_exact가 cancel safe인가?", "write_all: AsyncWriteExt::write_all이 cancel safe인가?", "각 필드를 bool로 채워 반환하시오."],
        constraints=["answers 함수의 반환 타입과 필드 이름을 변경하지 마시오."],
        tests=["mpsc_recv_is_cancel_safe", "oneshot_and_sleep_are_cancel_safe", "read_exact_and_write_all_are_not_cancel_safe"],
        stub="""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    todo!()
}
""",
        solution=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    CancellationSafetyAnswers {
        mpsc_recv: true,
        oneshot_receiver: true,
        sleep: true,
        read_exact: false,
        write_all: false,
    }
}
""",
        wrong=r"""
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    // Wrong: assumes all I/O helpers are cancel safe.
    CancellationSafetyAnswers {
        mpsc_recv: true,
        oneshot_receiver: true,
        sleep: true,
        read_exact: true,
        write_all: true,
    }
}
""",
        test=r"""
use exercise::answers;

#[test]
fn mpsc_recv_is_cancel_safe() {
    assert!(answers().mpsc_recv);
}

#[test]
fn oneshot_and_sleep_are_cancel_safe() {
    let a = answers();
    assert!(a.oneshot_receiver);
    assert!(a.sleep);
}

#[test]
fn read_exact_and_write_all_are_not_cancel_safe() {
    let a = answers();
    assert!(!a.read_exact, "read_exact may have consumed bytes that would be lost");
    assert!(!a.write_all, "write_all may have written a prefix of the buffer");
}
""",
        hints=[
            "cancel safe란 Future가 완료되기 전에 drop되어도 메시지/데이터를 잃지 않는다는 뜻이다. recv가 Pending일 때는 아직 아무 메시지도 꺼내지 않았다.",
            "read_exact는 일부 바이트를 읽은 뒤 Pending 상태로 남을 수 있고, write_all도 일부를 쓴 뒤 Pending이 될 수 있다. 이 상태에서 drop되면 어디까지 진행됐는지 사라진다. Sleep과 oneshot Receiver는 drop해도 잃는 진행 상황이 없다.",
            "mpsc_recv=true, oneshot_receiver=true, sleep=true, read_exact=false, write_all=false.",
        ],
        learned="cancellation safety는 연산이 Future를 drop해도 진행 상황을 잃지 않는지를 나타내며, recv/oneshot/sleep과 read_exact/write_all이 서로 다르다는 것을 예측했다.",
        why="mpsc recv가 Pending인 동안에는 메시지를 꺼내지 않았으므로 취소해도 다음 recv에서 받을 수 있다. oneshot Receiver는 값이 채널에 남아 있고, Sleep은 drop으로 타이머 등록만 해제된다. read_exact/write_all은 부분 진행 상태가 로컬 변수에만 있어 drop과 함께 사라진다.",
        compiler="이 문제는 타입 수준의 Send/Sync와 달리 컴파일러가 cancel safety를 표시하지 않는다. 각 API 문서의 'Cancel safety' 절이 계약을 설명한다.",
        runtime="select!는 패배한 branch의 Future를 drop한다. 그 Future가 부분 I/O를 수행했다면 그 진행은 사라지고, 외부 스트림에는 이미 읽거나 쓴 바이트만 남는다.",
        mistakes=["모든 Tokio API가 cancel safe라고 가정하는 경우", "select! 루프 안에서 read_exact/write_all을 그대로 사용해 부분 읽기/쓰기를 잃는 경우", "timeout으로 감싼 read_exact가 취소된 뒤 스트림을 그대로 재사용하는 경우"],
        real_world="select! 루프에서 TCP 프레임을 읽을 때는 cancel-safe한 read/read_buf나 프레임 단위 API를 사용하고, 진행 중인 read_exact/write_all은 별도 태스크에 두거나 상태를 보존하는 방식으로 다룬다. Chapter 11의 framing과 Chapter 13의 프로토콜 설계에서 중요해진다.",
    ),
    ex(
        id="074", slug="cancellation_token", title="CancellationToken", difficulty="Intermediate", kind="Implementation", time_minutes=9,
        objective="CancellationToken을 확인하며 작업을 반복하는 워커를 구현하고, 취소 시 협력적으로 루프를 빠져나오게 한다.",
        theory="CancellationToken은 복제 가능한 취소 신호다. token.cancel()을 호출하면 모든 clone이 취소됨을 관찰하고, token.cancelled().await는 취소될 때까지 기다리는 Future다. 여기서는 워커가 루프를 돌며 작업을 하나씩 처리하고 yield_now로 다른 태스크에 기회를 준다. main이 cancel()을 호출하면 워커는 다음 반복에서 is_cancelled()를 보고 루프를 빠져나와 \"stopped\" 이벤트를 기록하고 처리한 작업 수를 반환한다.",
        apis=["tokio_util::sync::CancellationToken", "CancellationToken::is_cancelled", "CancellationToken::cancel", "CancellationToken::clone"],
        requirements=["run_until_cancelled는 token.is_cancelled()가 true가 될 때까지 작업 수를 1씩 증가시키며 yield_now().await를 호출하시오.", "루프를 빠져나오면 events에 \"stopped\"를 push하시오.", "처리한 작업 수를 반환하시오.", "이미 취소된 token이면 작업을 0개 처리하고 바로 \"stopped\"를 기록하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["워커 루프가 token.is_cancelled()를 매 반복 확인하고 yield_now로 협력적으로 양보하는지 확인한다."],
        tests=["stops_after_cancel", "already_cancelled_runs_zero_jobs", "records_stopped_event"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    let mut jobs_done = 0usize;
    loop {
        if token.is_cancelled() {
            break;
        }
        jobs_done += 1;
        tokio::task::yield_now().await;
    }
    events.lock().expect("events poisoned").push("stopped".to_string());
    jobs_done
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    _token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    // Wrong: ignores the cancellation token and always processes three jobs.
    let mut jobs_done = 0usize;
    for _ in 0..3 {
        jobs_done += 1;
        tokio::task::yield_now().await;
    }
    events.lock().unwrap().push("stopped".to_string());
    jobs_done
}
""",
        test=r"""
use exercise::run_until_cancelled;
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

#[tokio::test]
async fn stops_after_cancel() {
    let token = CancellationToken::new();
    let events = Arc::new(Mutex::new(Vec::new()));
    let worker = tokio::spawn(run_until_cancelled(token.clone(), events.clone()));

    // Let the worker process exactly one job and yield back.
    tokio::task::yield_now().await;
    token.cancel();
    let jobs = worker.await.unwrap();

    assert!(token.is_cancelled());
    assert_eq!(jobs, 1);
    assert_eq!(*events.lock().unwrap(), vec!["stopped".to_string()]);
}

#[tokio::test]
async fn already_cancelled_runs_zero_jobs() {
    let token = CancellationToken::new();
    token.cancel();
    let events = Arc::new(Mutex::new(Vec::new()));
    let jobs = run_until_cancelled(token, events.clone()).await;
    assert_eq!(jobs, 0);
    assert_eq!(*events.lock().unwrap(), vec!["stopped".to_string()]);
}

#[tokio::test]
async fn records_stopped_event() {
    let token = CancellationToken::new();
    token.cancel();
    let events = Arc::new(Mutex::new(vec!["boot".to_string()]));
    let jobs = run_until_cancelled(token, events.clone()).await;
    assert_eq!(jobs, 0);
    assert_eq!(
        *events.lock().unwrap(),
        vec!["boot".to_string(), "stopped".to_string()]
    );
}
""",
        hints=[
            "워커는 매 반복 시작에서 token.is_cancelled()를 확인한다. 아직 취소되지 않았으면 작업 수를 늘리고 yield_now().await로 main에게 기회를 준다.",
            "loop { if token.is_cancelled() { break; } jobs_done += 1; tokio::task::yield_now().await; } 루프 후 events.lock().unwrap().push(\"stopped\".to_string()); jobs_done 반환.",
            "1) jobs_done = 0 2) loop: is_cancelled 확인 → 증가 → yield 3) \"stopped\" push 4) jobs_done 반환.",
        ],
        learned="CancellationToken이 clone 간에 공유되는 취소 신호이며, 워커가 협력적으로 확인·양보해 취소에 반응한다는 것을 익혔다.",
        why="spawn된 워커가 한 번 실행되어 jobs_done=1로 만들고 yield하면 main이 깨어나 cancel한다. 워커가 다시 poll될 때 is_cancelled()가 true여서 루프를 빠져나오고 \"stopped\"를 기록한 뒤 1을 반환한다. 이미 취소된 token이면 첫 확인에서 바로 빠져나와 0을 반환한다.",
        compiler="CancellationToken은 Clone이므로 token.clone()을 태스크로 보낼 수 있다. token을 소유한 태스크와 main이 같은 취소 상태를 공유한다.",
        runtime="cancel()은 즉시 상태를 true로 바꾸고 cancelled().await로 기다리는 모든 태스크를 깨운다. 워커가 is_cancelled()를 확인하지 않으면 취소되지 않으므로 협력적 확인이 필요하다.",
        mistakes=["is_cancelled()를 확인하지 않아 취소 신호를 무시하는 경우", "cancel()을 호출한 태스크만 종료된다고 생각하는 경우(모든 clone이 영향받음)", "긴 CPU 루프에서 yield나 확인 없이 돌아 취소 반응이 늦어지는 경우"],
        real_world="여러 워커 태스크, 시세 수신 루프, 재연결 루프에 종료 신호를 전파할 때 CancellationToken이 표준이다. child_token()을 사용하면 하위 작업 그룹만 선택적으로 취소할 수도 있다.",
    ),
    ex(
        id="075", slug="graceful_shutdown", title="Graceful Shutdown", difficulty="Advanced", kind="Mini Project", time_minutes=15,
        objective="취소 신호가 이미 와 있어도 큐에 들어온 작업을 모두 drain한 뒤 종료하는 워커 풀을 구현한다.",
        theory="Graceful shutdown의 핵심은 '새 작업은 거부하되 이미 접수된 작업은 버리지 않는다'이다. 여기서는 모든 작업을 capacity가 total_jobs인 bounded channel에 미리 넣고 Sender를 drop한다(더 이상 새 작업 없음). CancellationToken을 미리 cancel한 상태에서 워커들을 spawn한다. 워커는 select! biased로 recv를 우선시해, 큐에 작업이 남아 있으면 취소 신호보다 recv를 먼저 처리한다. 큐가 비고 채널이 닫혀 recv가 None을 반환하면 종료한다. 만약 워커가 루프 시작에서 is_cancelled()만 보고 바로 빠져나오면 큐의 작업을 잃는다.",
        apis=["mpsc::channel", "CancellationToken", "tokio::select! biased", "Arc<tokio::sync::Mutex<Receiver>>", "graceful drain"],
        requirements=["capacity가 total_jobs.max(1)인 채널을 만들고 0..total_jobs를 모두 try_send한 뒤 Sender를 drop하시오.", "workers가 0이면 1로 간주하시오.", "CancellationToken을 만든 뒤 미리 cancel()하시오.", "각 워커는 Arc<Mutex<Receiver>>에서 작업을 꺼내 제곱을 계산하되, 취소 신호가 와 있어도 큐에 남은 작업을 모두 처리한 뒤 종료하시오.", "모든 워커 결과를 합쳐 오름차순으로 정렬해 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "채널에 넣은 작업을 버리지 마시오."],
        manual_review=["워커가 취소 신호를 이유로 큐에 남은 작업을 버리지 않고 drain하는지 확인한다."],
        tests=["drains_queued_jobs_after_cancel", "zero_jobs", "many_jobs_with_several_workers"],
        stub="""
use tokio_util::sync::CancellationToken;

pub async fn drain_after_cancel(total_jobs: usize, workers: usize) -> Vec<u64> {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::mpsc;
use tokio_util::sync::CancellationToken;

pub async fn drain_after_cancel(total_jobs: usize, workers: usize) -> Vec<u64> {
    let workers = workers.max(1);
    let (tx, rx) = mpsc::channel::<u64>(total_jobs.max(1));
    for job in 0..total_jobs {
        tx.try_send(job as u64)
            .expect("channel capacity equals total_jobs");
    }
    // No new work will be accepted.
    drop(tx);

    let shared_rx = Arc::new(tokio::sync::Mutex::new(rx));
    let token = CancellationToken::new();
    // Shutdown has already been requested, but queued work must still be drained.
    token.cancel();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_rx = Arc::clone(&shared_rx);
        let token = token.clone();
        handles.push(tokio::spawn(async move {
            let mut processed = Vec::new();
            loop {
                let mut rx_guard = shared_rx.lock().await;
                tokio::select! {
                    biased;
                    job = rx_guard.recv() => {
                        match job {
                            Some(job) => {
                                drop(rx_guard);
                                processed.push(job * job);
                            }
                            None => break,
                        }
                    }
                    _ = token.cancelled() => {
                        // Cancellation only stops new waiting. Anything already queued
                        // is still drained before the worker exits.
                        while let Ok(job) = rx_guard.try_recv() {
                            processed.push(job * job);
                        }
                        break;
                    }
                }
            }
            processed
        }));
    }

    let mut output = Vec::with_capacity(total_jobs);
    for handle in handles {
        match handle.await {
            Ok(mut values) => output.append(&mut values),
            Err(err) => panic!("worker task failed: {err}"),
        }
    }
    output.sort_unstable();
    output
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::mpsc;
use tokio_util::sync::CancellationToken;

pub async fn drain_after_cancel(total_jobs: usize, workers: usize) -> Vec<u64> {
    let workers = workers.max(1);
    let (tx, rx) = mpsc::channel::<u64>(total_jobs.max(1));
    for job in 0..total_jobs {
        tx.try_send(job as u64).unwrap();
    }
    drop(tx);
    let shared_rx = Arc::new(tokio::sync::Mutex::new(rx));
    let token = CancellationToken::new();
    token.cancel();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_rx = Arc::clone(&shared_rx);
        let token = token.clone();
        handles.push(tokio::spawn(async move {
            // Wrong: exits as soon as cancellation is observed, dropping queued jobs.
            if token.is_cancelled() {
                return Vec::new();
            }
            let mut processed = Vec::new();
            let mut rx_guard = shared_rx.lock().await;
            while let Some(job) = rx_guard.recv().await {
                processed.push(job * job);
            }
            processed
        }));
    }
    let mut output = Vec::new();
    for handle in handles {
        output.extend(handle.await.unwrap());
    }
    output.sort_unstable();
    output
}
""",
        test=r"""
use exercise::drain_after_cancel;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn drains_queued_jobs_after_cancel() {
    let result = tokio::time::timeout(Duration::from_secs(5), drain_after_cancel(5, 2))
        .await
        .expect("shutdown timed out");
    assert_eq!(result, vec![0, 1, 4, 9, 16]);
}

#[tokio::test(start_paused = true)]
async fn zero_jobs() {
    let result = tokio::time::timeout(Duration::from_secs(5), drain_after_cancel(0, 3))
        .await
        .expect("shutdown timed out");
    assert!(result.is_empty());

    let one_worker = tokio::time::timeout(Duration::from_secs(5), drain_after_cancel(0, 0))
        .await
        .expect("shutdown timed out");
    assert!(one_worker.is_empty());
}

#[tokio::test(start_paused = true)]
async fn many_jobs_with_several_workers() {
    let result = tokio::time::timeout(Duration::from_secs(5), drain_after_cancel(40, 4))
        .await
        .expect("shutdown timed out");
    let expected: Vec<u64> = (0..40u64).map(|x| x * x).collect();
    assert_eq!(result, expected);
}
""",
        hints=[
            "모든 작업을 capacity total_jobs인 채널에 미리 넣고 Sender를 drop한다. 취소 신호가 이미 와 있어도 워커가 큐를 비울 때까지 recv를 우선 처리해야 한다.",
            "Receiver를 Arc<tokio::sync::Mutex<_>>로 감싸 워커들이 공유한다. 각 워커는 lock을 잡고 select! { biased; job = rx.recv() => ..., _ = token.cancelled() => { try_recv로 남은 것 drain 후 break } }를 반복한다.",
            "1) capacity=total_jobs.max(1) 채널에 0..total_jobs try_send 후 drop(tx) 2) rx를 Arc<Mutex>로 공유 3) token을 cancel 4) workers만큼 spawn, biased select에서 recv 우선 / 취소 시 try_recv drain 5) 결과 합쳐 정렬.",
        ],
        learned="Graceful shutdown은 새 작업을 닫고(Sender drop) 이미 접수된 작업을 drain한 뒤 종료하는 것이며, 취소 신호는 대기 중인 recv를 깨우는 용도로만 사용해야 큐의 작업을 잃지 않는다는 것을 익혔다.",
        why="채널에 작업이 남아 있으면 recv branch가 즉시 준비되어 biased select에서 항상 선택된다. 큐가 비면 recv가 Pending이 되고, 이미 취소된 token의 cancelled()가 즉시 완료되어 try_recv로 경합적으로 남은 작업을 확인한 뒤 종료한다. 채널이 닫혀 있으면 recv가 None을 반환해 역시 종료한다. 모든 작업이 정확히 한 번 처리되어 제곱 목록이 나온다.",
        compiler="Receiver는 Clone이 아니므로 Arc<tokio::sync::Mutex<Receiver>>로 공유한다. 이 Mutex guard는 await 너머로 유지되므로 tokio::sync::Mutex여야 한다. select! branch 안에서 rx_guard를 drop한 뒤 다음 반복에서 다시 lock을 잡는다.",
        runtime="여러 워커가 Mutex를 통해 Receiver를 직렬화해 꺼내지만, 작업 계산은 lock 밖에서 이루어진다. 실제 고성능 워커 풀에서는 작업을 먼저 꺼내 lock을 바로 풀거나 work-stealing 큐를 사용한다.",
        mistakes=["취소 신호를 받자마자 break해 큐에 남은 작업을 버리는 경우", "Sender를 drop하지 않아 recv가 Pending으로 남고 취소 후에도 종료되지 않는 경우", "std::sync::Mutex로 Receiver를 감싸 guard를 await 너머로 들고 가 Send 오류를 내는 경우"],
        real_world="거래 시스템을 안전하게 내릴 때는 새 주문 접수를 중단하고, 이미 OMS/매칭 엔진에 들어간 주문과 체결 처리를 모두 끝낸 뒤 종료해야 한다. Chapter 13의 최종 프로젝트에서 이 graceful shutdown 패턴을 전체 파이프라인에 적용한다.",
    ),
]

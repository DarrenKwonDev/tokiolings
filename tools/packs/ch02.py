from ._base import ex

CHAPTER = {
    "code": "02",
    "title": "Await and Concurrency",
    "dir": "02_await_and_concurrency",
    "summary": "await, 순차 실행과 동시 실행, 비동기 sleep, join!/try_join!",
    "intro": """
`.await`는 "호출"이 아니라 "완료될 때까지 현재 작업을 양보하고 결과를 받는" 연산이다. 이 챕터에서는 await가 순차 실행을 만드는 방식과, `tokio::join!`/`try_join!`이 여러 Future를 동시에 진행시키는 방식을 비교한다. 또한 `std::thread::sleep`과 `tokio::time::sleep`이 런타임에 주는 영향이 얼마나 다른지 가상 시간(paused time)으로 실험한다.

모든 시간 비교 테스트는 `#[tokio::test(start_paused = true)]`와 Tokio의 가상 시간을 사용한다. 실제 벽시계 시간에 의존하지 않으므로 느린 머신에서도 결과가 안정적이다. 단, `std::thread::sleep`은 OS가 재우는 시간이라 가상 시간으로 제어할 수 없다는 점이 이 챕터의 핵심 관찰 중 하나다.
""",
    "goals": [
        ".await가 현재 작업을 양보하고 Output을 꺼내는 연산임을 이해한다.",
        "순차 await와 join!의 실행 시간 차이를 가상 시간으로 측정한다.",
        "try_join!이 첫 오류에서 나머지 Future를 취소한다는 것을 확인한다.",
        "tokio::time::sleep은 non-blocking이고 std::thread::sleep은 OS 스레드를 블로킹한다는 차이를 설명한다.",
        "여러 비동기 호출을 동시에 시작하도록 코드를 바꿀 수 있다.",
    ],
    "notes": "`join!`은 Future들을 같은 태스크 안에서 동시에 진행시킨다. 별도 태스크(tokio::spawn)를 만들지 않는다는 점이 중요하며, 이 차이는 Chapter 03에서 다룬다.",
    "docs": [
        ("tokio::join!", "https://docs.rs/tokio/latest/tokio/macro.join.html"),
        ("tokio::try_join!", "https://docs.rs/tokio/latest/tokio/macro.try_join.html"),
        ("tokio::time::sleep", "https://docs.rs/tokio/latest/tokio/time/fn.sleep.html"),
        ("Tokio Tutorial - Spawning (join!)", "https://tokio.rs/tokio/tutorial/spawning"),
    ],
}

EXERCISES = [
    ex(
        id="016", slug="await_basics", title="await 기본 사용", difficulty="Beginner", kind="Implementation", time_minutes=3,
        objective="async fn이 반환한 Future를 await해 값을 꺼내고, 그 값을 조합한다.",
        theory="async fn value(n)을 호출하면 Future가 만들어지고, .await가 그 Output을 꺼낸다. 여러 번 호출하면 각각 독립적인 Future가 만들어진다. 여기서는 value(1), value(2), value(3)을 await해 결과를 Vec으로 모은다.",
        apis=[".await", "Vec", "async fn"],
        requirements=["value(1), value(2), value(3)을 각각 await하시오.", "그 결과를 순서대로 담은 Vec<i32>를 반환하시오."],
        constraints=["함수 시그니처와 value 함수를 변경하지 마시오."],
        manual_review=["value를 실제로 await했는지 확인한다. 상수 Vec을 반환해도 동작 테스트는 통과한다."],
        tests=["awaits_in_order", "returns_doubled_values", "does_not_share_futures"],
        stub="""
async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    todo!()
}
""",
        solution=r"""
async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    let one = value(1).await;
    let two = value(2).await;
    let three = value(3).await;
    vec![one, two, three]
}
""",
        wrong=r"""
async fn value(n: i32) -> i32 {
    n * 2
}

pub async fn sequential_values() -> Vec<i32> {
    // Wrong: the last element does not match value(3).
    vec![2, 4, 8]
}
""",
        test=r"""
use exercise::sequential_values;

#[tokio::test]
async fn awaits_in_order() {
    assert_eq!(sequential_values().await, vec![2, 4, 6]);
}

#[tokio::test]
async fn returns_doubled_values() {
    let values = sequential_values().await;
    assert_eq!(values.len(), 3);
    for (index, value) in values.iter().enumerate() {
        assert_eq!(*value, (index as i32 + 1) * 2);
    }
}

#[tokio::test]
async fn does_not_share_futures() {
    assert_eq!(sequential_values().await, sequential_values().await);
}
""",
        hints=[
            "value를 호출하면 Future가 나온다. 그 Future에 .await를 붙이면 i32가 나온다.",
            "let one = value(1).await; 처럼 세 번 나누어 await하고 vec![one, two, three]로 모은다.",
            "1) one = value(1).await 2) two = value(2).await 3) three = value(3).await 4) vec![one, two, three] 반환.",
        ],
        learned="async fn 호출 결과에 .await를 붙여 Output을 꺼내고, 여러 결과를 조합하는 기본 흐름을 익혔다.",
        why="value(1), value(2), value(3)은 각각 별도의 Future를 만든다. 세 await가 순서대로 완료되며 2, 4, 6을 반환한다.",
        compiler="value(n).await의 타입은 i32다. vec! 매크로는 세 i32를 Vec<i32>로 만든다.",
        runtime="value Future는 첫 poll에서 즉시 Ready(n*2)를 반환하므로 런타임은 세 번 연속 폴링하고 끝낸다.",
        mistakes=["value(1).await를 세미콜론 없이 쓰지 않아 값을 잃는 경우", "서로 다른 호출을 하나의 Future로 착각하는 경우"],
        real_world="DB에서 여러 설정 값을 읽어 조합하는 초기화 코드처럼, await 결과를 순서대로 조합하는 패턴은 어디에나 있다. 다만 독립적인 호출이라면 다음 문제처럼 동시에 실행하는 편이 낫다.",
    ),
    ex(
        id="017", slug="sequential_execution", title="Sequential Execution", difficulty="Beginner", kind="Behavioral Experiment", time_minutes=6,
        objective="두 async 작업을 순차적으로 await할 때 로그가 겹치지 않는다는 것을 관찰한다.",
        theory="`a.await; b.await;`는 a가 완료된 뒤에야 b를 시작한다. a가 내부에서 await로 양보하더라도, 호출자는 a가 끝날 때까지 다음 줄로 가지 않는다. 따라서 두 작업의 start/end 로그는 A_start, A_end, B_start, B_end 순서가 된다. 반면 join!은 두 Future를 같은 태스크에서 번갈아 poll하므로 로그가 섞인다.",
        apis=["sequential .await", "tokio::task::yield_now", "Arc<Mutex<Vec<String>>>"],
        requirements=["job(log, \"A\", 1)을 await한 뒤 job(log, \"B\", 2)를 await하시오.", "두 반환값을 vec![a, b]로 반환하시오."],
        constraints=["함수 시그니처와 job 함수를 변경하지 마시오."],
        tests=["returns_job_values", "jobs_do_not_overlap", "log_has_four_entries"],
        stub="""
use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    let a = job(log.clone(), "A", 1).await;
    let b = job(log.clone(), "B", 2).await;
    vec![a, b]
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    // Wrong: join! interleaves the two jobs instead of running them sequentially.
    let (a, b) = tokio::join!(job(log.clone(), "A", 1), job(log.clone(), "B", 2));
    vec![a, b]
}
""",
        test=r"""
use exercise::run_sequential;
use std::sync::{Arc, Mutex};

#[tokio::test]
async fn returns_job_values() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let values = run_sequential(log).await;
    assert_eq!(values, vec![1, 2]);
}

#[tokio::test]
async fn jobs_do_not_overlap() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let _ = run_sequential(log.clone()).await;
    let entries = log.lock().unwrap().clone();
    let a_end = entries.iter().position(|e| e == "A_end").unwrap();
    let b_start = entries.iter().position(|e| e == "B_start").unwrap();
    assert!(a_end < b_start, "B started before A finished: {entries:?}");
}

#[tokio::test]
async fn log_has_four_entries() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let _ = run_sequential(log.clone()).await;
    assert_eq!(
        *log.lock().unwrap(),
        vec!["A_start", "A_end", "B_start", "B_end"]
    );
}
""",
        hints=[
            "await는 그 Future가 끝나야 다음 줄로 진행한다. 두 작업을 동시에 진행시키는 매크로를 쓰지 말고 순서대로 await한다.",
            "let a = job(log.clone(), \"A\", 1).await; 다음 줄에서야 let b = job(log.clone(), \"B\", 2).await; 를 실행한다.",
            "1) A job을 await해 a에 저장 2) B job을 await해 b에 저장 3) vec![a, b] 반환.",
        ],
        learned="순차 await는 첫 작업이 완전히 끝난 뒤 다음 작업을 시작하므로 두 작업의 실행 구간이 겹치지 않는다.",
        why="A.await가 Pending인 동안 호출자 태스크는 그 지점에서 멈춘다. A가 yield_now로 런타임에 제어를 넘겨도 호출자의 다음 줄(B 시작)은 실행되지 않는다. A가 끝나야 비로소 B Future가 만들어진다.",
        compiler="await 이후에야 다음 줄이 실행된다는 점은 타입 시스템이 아니라 async 상태 기계의 의미론이다. 두 Future를 동시에 진행하려면 join!이나 spawn이 필요하다.",
        runtime="A가 yield하면 런타임은 같은 태스크의 A Future를 큐에 다시 넣고, 호출자 태스크는 다음 poll에서 A를 재개한다. B는 아직 생성되지도 않았다.",
        mistakes=["job 호출 두 개를 먼저 만들어 두고 await를 나중에 하면 이미 Future만 만들 뿐 실행은 안 된다는 점을 잊는 경우", "join!과 순차 await를 같은 것으로 생각하는 경우"],
        real_world="의존 관계가 있는 작업(예: 인증 토큰 발급 → 주문 전송)은 반드시 순차 await해야 한다. 독립적인 작업은 다음 문제들처럼 동시에 실행해 지연을 줄인다.",
    ),
    ex(
        id="018", slug="async_sleep", title="비동기 sleep", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="tokio::time::sleep을 await하고, 가상 시간이 실제로 흐르는 것을 관찰한다.",
        theory="tokio::time::sleep(Duration)은 지정한 시간이 지나면 완료되는 Future를 반환한다. await하는 동안 OS 스레드를 블로킹하지 않고 다른 태스크가 실행될 수 있다. Tokio 테스트에서 start_paused = true를 사용하면 시간이 자동으로 앞으로 당겨지므로 실제로 기다리지 않고도 sleep의 가상 시간 경과를 검증할 수 있다.",
        apis=["tokio::time::sleep", "tokio::time::Instant", "Duration", "#[tokio::test(start_paused = true)]"],
        requirements=["ms 밀리초 동안 tokio::time::sleep을 await하시오.", "잠들고 나서 value를 그대로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "std::thread::sleep을 사용하지 마시오."],
        tests=["zero_delay_returns_value", "waits_virtual_time", "preserves_value_for_longer_delay"],
        stub="""
use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    sleep(Duration::from_millis(ms)).await;
    value
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    // Wrong: yields once but never actually waits for the requested duration.
    let _ = sleep(Duration::from_millis(0));
    tokio::task::yield_now().await;
    value
}
""",
        test=r"""
use exercise::wait_and_return;
use std::time::Duration;
use tokio::time::Instant;

#[tokio::test(start_paused = true)]
async fn zero_delay_returns_value() {
    assert_eq!(wait_and_return(0, 7).await, 7);
}

#[tokio::test(start_paused = true)]
async fn waits_virtual_time() {
    let start = Instant::now();
    let value = wait_and_return(75, 9).await;
    let elapsed = start.elapsed();
    assert_eq!(value, 9);
    assert!(elapsed >= Duration::from_millis(75), "elapsed: {elapsed:?}");
    assert!(elapsed < Duration::from_millis(200), "elapsed: {elapsed:?}");
}

#[tokio::test(start_paused = true)]
async fn preserves_value_for_longer_delay() {
    let start = Instant::now();
    assert_eq!(wait_and_return(2_500, -3).await, -3);
    assert!(start.elapsed() >= Duration::from_millis(2_500));
    assert!(start.elapsed() < Duration::from_millis(2_600));
}
""",
        hints=[
            "Tokio에서 시간을 기다리는 Future는 tokio::time::sleep이다. Duration::from_millis(ms)를 넘긴다.",
            "sleep(Duration::from_millis(ms)).await; 뒤에 value를 반환한다. start_paused 테스트에서는 타이머가 자동으로 진행된다.",
            "1) sleep(Duration::from_millis(ms)).await 2) value 반환.",
        ],
        learned="tokio::time::sleep이 Future를 반환하며, await하면 가상 시간이 진행되고 그동안 다른 작업이 실행될 수 있다는 것을 확인했다.",
        why="sleep Future는 타이머가 만료되기 전까지 Pending을 반환한다. paused 런타임은 실행할 작업이 없고 타이머만 남으면 시계를 다음 타이머까지 자동으로 진행시켜 깨운다.",
        compiler="sleep의 반환값은 Sleep이며 Future<Output = ()>다. Duration을 명시적으로 만들어 ms를 전달해야 한다.",
        runtime="sleep은 OS 스레드를 재우지 않는다. 타이머 휠에 등록하고 Pending을 반환해 같은 스레드의 다른 태스크가 계속 실행되게 한다.",
        mistakes=["std::thread::sleep을 async 함수 안에서 호출해 런타임 스레드를 막는 경우", "Duration::from_secs에 밀리초를 넣는 경우", "sleep의 반환값을 await하지 않는 경우"],
        real_world="재시도 백오프, 폴링 주기, 타임아웃, 하트비트 등 거의 모든 비동기 시간 처리가 sleep과 timeout 위에 구축된다. 테스트에서 start_paused를 쓰면 몇 초짜리 타이머도 즉시 검증할 수 있다.",
    ),
    ex(
        id="019", slug="blocking_vs_async_sleep", title="std::thread::sleep과 tokio::time::sleep 비교", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="std::thread::sleep은 실제 벽시계 시간을 소모하고, tokio::time::sleep은 가상 시간으로 제어된다는 차이를 관찰한다.",
        theory="std::thread::sleep은 현재 OS 스레드를 커널 수준에서 재운다. async 함수 안에서 호출해도 그 스레드에서 실행 중인 Tokio 워커(와 그 위의 모든 태스크)가 멈춘다. 반면 tokio::time::sleep은 타이머를 등록하고 Pending을 반환하므로 워커를 막지 않는다. paused 테스트에서 async_nap은 즉시(가상 시간만) 완료되지만 blocking_nap은 실제 시간을 소모한다.",
        apis=["std::thread::sleep", "tokio::time::sleep", "tokio::time::Instant"],
        requirements=["blocking_nap(ms)은 std::thread::sleep으로 ms만큼 실제로 잠든 뒤 ms를 반환하시오.", "async_nap(ms)은 tokio::time::sleep으로 ms만큼 await한 뒤 ms를 반환하시오."],
        constraints=["두 함수 시그니처를 변경하지 마시오."],
        tests=["async_nap_uses_virtual_time", "blocking_nap_consumes_real_time", "zero_durations"],
        stub="""
use std::time::Duration;

pub async fn blocking_nap(ms: u64) -> u64 {
    todo!()
}

pub async fn async_nap(ms: u64) -> u64 {
    todo!()
}
""",
        solution=r"""
use std::time::Duration;

pub async fn blocking_nap(ms: u64) -> u64 {
    std::thread::sleep(Duration::from_millis(ms));
    ms
}

pub async fn async_nap(ms: u64) -> u64 {
    tokio::time::sleep(Duration::from_millis(ms)).await;
    ms
}
""",
        wrong=r"""
use std::time::Duration;

pub async fn blocking_nap(ms: u64) -> u64 {
    // Wrong: does not block the OS thread at all.
    tokio::task::yield_now().await;
    ms
}

pub async fn async_nap(ms: u64) -> u64 {
    // Wrong: blocks the runtime thread with a synchronous sleep.
    std::thread::sleep(Duration::from_millis(ms));
    ms
}
""",
        test=r"""
use exercise::{async_nap, blocking_nap};
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn async_nap_uses_virtual_time() {
    let start = tokio::time::Instant::now();
    assert_eq!(async_nap(500).await, 500);
    let elapsed = start.elapsed();
    assert!(elapsed >= Duration::from_millis(500), "elapsed: {elapsed:?}");
    assert!(elapsed < Duration::from_millis(600), "elapsed: {elapsed:?}");
}

#[tokio::test]
async fn blocking_nap_consumes_real_time() {
    let start = std::time::Instant::now();
    assert_eq!(blocking_nap(25).await, 25);
    let elapsed = start.elapsed();
    assert!(elapsed >= Duration::from_millis(25), "std sleep returned too early: {elapsed:?}");
    assert!(elapsed < Duration::from_secs(5), "test environment stalled: {elapsed:?}");
}

#[tokio::test(start_paused = true)]
async fn zero_durations() {
    assert_eq!(blocking_nap(0).await, 0);
    assert_eq!(async_nap(0).await, 0);
}
""",
        hints=[
            "blocking_nap은 OS 스레드를 재우는 표준 라이브러리 함수를 호출한다. async_nap은 Tokio 타이머를 await한다.",
            "std::thread::sleep(Duration::from_millis(ms))는 await가 아니다. tokio::time::sleep(Duration::from_millis(ms)).await는 Future다.",
            "1) blocking_nap: std::thread::sleep(...); ms 2) async_nap: tokio::time::sleep(...).await; ms.",
        ],
        learned="std::thread::sleep은 OS 스레드를 블로킹하고 tokio::time::sleep은 Future를 반환해 워커를 막지 않는다는 차이를 가상/실제 시간으로 확인했다.",
        why="paused 런타임은 tokio 타이머만 가상으로 앞당긴다. async_nap의 타이머는 가상 시간 500ms에서 깨지만, std::thread::sleep은 커널이 실제로 25ms를 재워야 돌아온다.",
        compiler="둘 다 async fn 안에서 호출할 수 있어 컴파일러는 막지 않는다. 블로킹 여부는 타입이 아니라 런타임 의미론의 문제다.",
        runtime="std::thread::sleep은 Tokio 워커 스레드 전체를 멈춰 같은 워커의 다른 태스크와 타이머 처리를 지연시킨다. tokio::time::sleep은 타이머 큐에 등록하고 Pending을 반환한다.",
        mistakes=["async 함수 안에서 std::thread::sleep을 써도 괜찮다고 생각하는 경우", "테스트에서 실제 시간 sleep으로 동시성을 검증해 flaky 테스트를 만드는 경우", "블로킹 작업을 spawn_blocking 없이 워커에서 실행하는 경우"],
        real_world="파일 I/O, DNS 조회, 레거시 동기 클라이언트 호출처럼 블로킹 작업은 tokio::task::spawn_blocking으로 격리해야 한다. 반대로 백오프/주기 대기는 tokio::time::sleep을 사용한다.",
    ),
    ex(
        id="020", slug="join_macro", title="tokio::join!", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="tokio::join!으로 두 Future를 동시에 진행시키고, 완료 시간이 합이 아니라 최댓값이 됨을 확인한다.",
        theory="`tokio::join!(a, b)`는 두 Future를 동시에 poll하고 둘 다 완료되면 결과 튜플을 돌려준다. 두 Future는 같은 태스크에서 번갈아 실행되므로 별도 OS 스레드나 태스크가 필요 없다. 두 sleep이 동시에 시작되면 총 대기 시간은 더 큰 쪽의 지연 시간이 된다.",
        apis=["tokio::join!", "tokio::time::sleep", "tokio::time::Instant"],
        requirements=["a_ms와 b_ms 지연을 가진 두 sleep을 tokio::join!으로 동시에 실행하시오.", "(a_ms, b_ms, 경과한 가상 시간 ms)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "두 sleep을 순차적으로 await하지 마시오."],
        tests=["returns_both_values_and_elapsed", "elapsed_is_max_not_sum", "zero_and_equal_delays"],
        stub="""
use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    let start = Instant::now();
    let (a, b) = tokio::join!(delayed(a_ms), delayed(b_ms));
    (a, b, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration, Instant};

async fn delayed(ms: u64) -> u64 {
    sleep(Duration::from_millis(ms)).await;
    ms
}

pub async fn join_sleeps(a_ms: u64, b_ms: u64) -> (u64, u64, u64) {
    // Wrong: awaits sequentially, so the elapsed time is the sum.
    let start = Instant::now();
    let a = delayed(a_ms).await;
    let b = delayed(b_ms).await;
    (a, b, start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::join_sleeps;

#[tokio::test(start_paused = true)]
async fn returns_both_values_and_elapsed() {
    let (a, b, elapsed) = join_sleeps(30, 50).await;
    assert_eq!((a, b), (30, 50));
    assert_eq!(elapsed, 50);
}

#[tokio::test(start_paused = true)]
async fn elapsed_is_max_not_sum() {
    assert_eq!(join_sleeps(40, 180).await, (40, 180, 180));
    assert_eq!(join_sleeps(220, 10).await, (220, 10, 220));
    assert_eq!(join_sleeps(100, 100).await, (100, 100, 100));
}

#[tokio::test(start_paused = true)]
async fn zero_and_equal_delays() {
    assert_eq!(join_sleeps(0, 0).await, (0, 0, 0));
    assert_eq!(join_sleeps(0, 35).await, (0, 35, 35));
    assert_eq!(join_sleeps(25, 0).await, (25, 0, 25));
}
""",
        hints=[
            "두 sleep을 순서대로 await하면 시간이 더해진다. 두 Future를 동시에 진행시키는 매크로가 필요하다.",
            "tokio::join!(delayed(a_ms), delayed(b_ms))는 (a, b) 튜플을 준다. elapsed는 시작 시각을 Instant::now()로 기록해 마지막에 구한다.",
            "1) start = Instant::now() 2) let (a, b) = tokio::join!(delayed(a_ms), delayed(b_ms)); 3) (a, b, start.elapsed().as_millis() as u64) 반환.",
        ],
        learned="join!은 여러 Future를 같은 태스크에서 동시에 진행시키며, 독립적인 대기 작업의 총 시간을 최댓값으로 줄인다.",
        why="join!은 두 Future를 번갈아 poll한다. 첫 poll에서 둘 다 타이머를 등록하고 Pending이 되며, 가상 시간이 a_ms와 b_ms 중 작은 쪽부터 깨운다. 둘 다 완료됐을 때의 시간은 max(a_ms, b_ms)다.",
        compiler="join!의 반환 타입은 각 Future의 Output을 모은 튜플이다. 두 Future는 모두 같은 태스크 안에서 poll되므로 Send일 필요가 없다.",
        runtime="두 Future는 별도 태스크가 아니라 하나의 태스크 상태 기계 안에서 협력적으로 실행된다. 따라서 한 Future가 CPU를 오래 점유하면 다른 쪽도 지연된다.",
        mistakes=["join! 대신 순차 await를 써서 시간이 합해지는 경우", "join!이 새 OS 스레드를 만든다고 생각하는 경우", "join! 결과 튜플의 순서를 입력 순서와 다르게 착각하는 경우"],
        real_world="서로 독립적인 RPC 두 개를 동시에 호출하거나, 시세와 잔고를 함께 조회할 때 join!을 사용한다. 에러 처리가 필요하면 try_join!을 사용한다.",
    ),
    ex(
        id="021", slug="try_join_macro", title="tokio::try_join!", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="try_join!으로 Result Future들을 동시에 실행하고, 첫 오류가 나면 나머지가 취소되어 빨리 반환됨을 확인한다.",
        theory="`tokio::try_join!`은 모든 Future가 Ok이면 Ok 튜플을, 하나라도 Err이면 즉시 그 Err를 반환한다. 이때 아직 완료되지 않은 다른 Future들은 drop되어 취소된다. Result를 반환하는 비동기 호출 여러 개를 동시에 실행할 때 표준 도구다.",
        apis=["tokio::try_join!", "Result", "Future cancellation by drop"],
        requirements=["delayed(a_ms, a)와 delayed(b_ms, b)를 try_join!으로 동시에 실행하시오.", "성공하면 Ok((a값, b값)), 실패하면 첫 Err를 반환하되, 경과한 가상 시간 ms와 함께 반환하시오.", "두 호출이 모두 성공하면 더 오래 걸리는 쪽 시간만 경과해야 하시오."],
        constraints=["함수 시그니처와 delayed 함수를 변경하지 마시오."],
        tests=["both_ok_waits_for_slower", "first_error_short_circuits", "second_error_short_circuits", "earliest_error_wins"],
        stub="""
use tokio::time::{sleep, Duration, Instant};

pub type PairResult = Result<(i32, i32), &'static str>;

async fn delayed(ms: u64, value: PairResult) -> Result<i32, &'static str> {
    sleep(Duration::from_millis(ms)).await;
    value.map(|(a, _)| a)
}

pub async fn try_collect(
    a_ms: u64,
    a: PairResult,
    b_ms: u64,
    b: PairResult,
) -> (PairResult, u64) {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration, Instant};

pub type PairResult = Result<(i32, i32), &'static str>;

async fn delayed(ms: u64, value: PairResult) -> Result<i32, &'static str> {
    sleep(Duration::from_millis(ms)).await;
    value.map(|(a, _)| a)
}

pub async fn try_collect(
    a_ms: u64,
    a: PairResult,
    b_ms: u64,
    b: PairResult,
) -> (PairResult, u64) {
    let start = Instant::now();
    let result = tokio::try_join!(delayed(a_ms, a), delayed(b_ms, b));
    (result, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration, Instant};

pub type PairResult = Result<(i32, i32), &'static str>;

async fn delayed(ms: u64, value: PairResult) -> Result<i32, &'static str> {
    sleep(Duration::from_millis(ms)).await;
    value.map(|(a, _)| a)
}

pub async fn try_collect(
    a_ms: u64,
    a: PairResult,
    b_ms: u64,
    b: PairResult,
) -> (PairResult, u64) {
    // Wrong: sequential execution. Even when both succeed, elapsed is the sum,
    // and an early error in `a` prevents `b` from even starting.
    let start = Instant::now();
    let first = match delayed(a_ms, a).await {
        Ok(v) => v,
        Err(e) => return (Err(e), start.elapsed().as_millis() as u64),
    };
    let second = match delayed(b_ms, b).await {
        Ok(v) => v,
        Err(e) => return (Err(e), start.elapsed().as_millis() as u64),
    };
    (Ok((first, second)), start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::{try_collect, PairResult};

fn ok(a: i32, b: i32) -> PairResult {
    Ok((a, b))
}

#[tokio::test(start_paused = true)]
async fn both_ok_waits_for_slower() {
    let (result, elapsed) = try_collect(100, ok(1, 0), 250, ok(2, 0)).await;
    assert_eq!(result, Ok((1, 2)));
    assert_eq!(elapsed, 250);
}

#[tokio::test(start_paused = true)]
async fn first_error_short_circuits() {
    let (result, elapsed) = try_collect(100, Err("a failed"), 300, ok(2, 0)).await;
    assert_eq!(result, Err("a failed"));
    assert_eq!(elapsed, 100);
}

#[tokio::test(start_paused = true)]
async fn second_error_short_circuits() {
    let (result, elapsed) = try_collect(300, ok(1, 0), 80, Err("b failed")).await;
    assert_eq!(result, Err("b failed"));
    assert_eq!(elapsed, 80);
}

#[tokio::test(start_paused = true)]
async fn earliest_error_wins() {
    let (result, elapsed) = try_collect(100, Err("a failed"), 50, Err("b failed")).await;
    assert_eq!(result, Err("b failed"));
    assert_eq!(elapsed, 50);
}
""",
        hints=[
            "두 Future가 모두 Ok일 때만 Ok 튜플을 만들고, Err가 나오면 즉시 반환하는 조합기가 필요하다.",
            "tokio::try_join!(delayed(a_ms, a), delayed(b_ms, b))를 사용한다. 반환된 Result와 start.elapsed()를 함께 돌려준다.",
            "1) start = Instant::now() 2) let result = tokio::try_join!(...); 3) (result, start.elapsed().as_millis() as u64) 반환.",
        ],
        learned="try_join!은 Result Future들을 동시에 진행시키고 첫 Err에서 나머지를 취소해 조기 반환한다는 것을 확인했다.",
        why="try_join!은 매 poll마다 각 Future를 poll한다. 어느 하나가 Ready(Err(e))를 내면 즉시 Err(e)를 반환하고 나머지 Future는 스코프 종료와 함께 drop되어 타이머가 취소된다. 모두 Ok이면 가장 늦게 끝난 Future의 완료 시점에 반환한다.",
        compiler="모든 Future의 Output이 Result<T, E>이고 E 타입이 같아야 한다. 반환 타입은 Result<(T1, T2), E>로 추론된다.",
        runtime="나머지 Future를 취소하는 별도 메커니즘은 필요 없다. Future를 drop하면 등록된 타이머와 상태가 정리된다. 그래서 try_join!은 취소 안전한 조합기다.",
        mistakes=["try_join! 대신 join!을 쓰고 Result를 나중에 조합해 에러가 있어도 느린 쪽을 끝까지 기다리는 경우", "서로 다른 에러 타입을 변환하지 않아 컴파일이 안 되는 경우", "조기 반환 시간을 측정하지 않고 항상 max 시간이 걸린다고 생각하는 경우"],
        real_world="여러 거래소/서비스의 시세를 동시에 조회하고 하나라도 실패하면 주문을 중단할 때 try_join!이 정확히 맞는 도구다. 남은 요청이 취소되어 불필요한 대기와 비용을 줄인다.",
    ),
    ex(
        id="022", slug="sequential_to_concurrent", title="순차 실행을 동시 실행으로 변경", difficulty="Intermediate", kind="Debugging", time_minutes=8,
        objective="이미 동작하는 순차 코드의 반환값을 유지하면서 동시 실행으로 바꿔 지연 시간을 줄인다.",
        theory="초기 코드는 세 개의 fetch를 for 루프에서 하나씩 await하므로 정답은 맞지만 300ms가 걸린다. 세 요청이 서로 독립적이므로 tokio::join!으로 동시에 시작하면 결과 순서는 그대로 유지하면서 시간을 100ms로 줄일 수 있다. '정답이지만 느린 코드'를 '정답이면서 동시적인 코드'로 리팩터링하는 연습이다.",
        apis=["tokio::join!", "tokio::time::Instant", "tokio::time::sleep"],
        requirements=["세 개의 fetch를 동시에 실행하시오.", "반환되는 Vec<u32>는 입력 ids와 같은 순서를 유지하시오.", "경과 가상 시간은 100ms가 되어야 하시오."],
        constraints=["함수 시그니처와 fetch 함수를 변경하지 마시오.", "ids는 [u32; 3] 고정 배열이다."],
        manual_review=["tokio::join!으로 세 Future를 동시에 시작하고 결과를 입력 순서대로 vec에 담았는지 확인한다."],
        tests=["preserves_input_order", "runs_requests_concurrently", "collects_every_response"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    // Initial (working but sequential) implementation. Make it concurrent.
    let start = Instant::now();
    let mut results = Vec::with_capacity(3);
    for id in ids {
        results.push(fetch(id, log.clone()).await);
    }
    (results, start.elapsed().as_millis() as u64)
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    let start = Instant::now();
    let (a, b, c) = tokio::join!(
        fetch(ids[0], log.clone()),
        fetch(ids[1], log.clone()),
        fetch(ids[2], log.clone())
    );
    (vec![a, b, c], start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    // Still sequential: correctness is fine, but elapsed is 300ms.
    let start = Instant::now();
    let mut results = Vec::with_capacity(3);
    for id in ids {
        results.push(fetch(id, log.clone()).await);
    }
    (results, start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::fetch_all;
use std::sync::{Arc, Mutex};

#[tokio::test(start_paused = true)]
async fn preserves_input_order() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let (results, elapsed) = fetch_all([3, 1, 2], log.clone()).await;
    assert_eq!(results, vec![6, 2, 4]);
    assert_eq!(elapsed, 100);
    let mut seen = log.lock().unwrap().clone();
    seen.sort_unstable();
    assert_eq!(seen, vec![1, 2, 3]);
}

#[tokio::test(start_paused = true)]
async fn runs_requests_concurrently() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let started = tokio::time::Instant::now();
    let (_results, reported_elapsed) = fetch_all([5, 6, 7], log).await;
    assert_eq!(reported_elapsed, 100, "three 100ms requests should overlap");
    assert_eq!(started.elapsed().as_millis() as u64, 100);
}

#[tokio::test(start_paused = true)]
async fn collects_every_response() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let (results, elapsed) = fetch_all([10, 10, 10], log.clone()).await;
    assert_eq!(results, vec![20, 20, 20]);
    assert_eq!(elapsed, 100);
    assert_eq!(log.lock().unwrap().len(), 3);
}
""",
        hints=[
            "현재 for 루프는 앞 fetch가 끝나야 다음 fetch를 시작한다. 세 요청은 서로 독립적이므로 동시에 시작해도 된다.",
            "ids는 길이 3으로 고정되어 있으니 tokio::join!(fetch(ids[0], ...), fetch(ids[1], ...), fetch(ids[2], ...))로 세 Future를 한 번에 진행시킨다. join! 결과 튜플은 인자 순서를 유지한다.",
            "1) start 기록 2) let (a, b, c) = tokio::join!(fetch(ids[0], log.clone()), fetch(ids[1], log.clone()), fetch(ids[2], log.clone())); 3) (vec![a, b, c], elapsed) 반환.",
        ],
        learned="정답이지만 순차적인 코드를 join!으로 리팩터링해 결과 순서를 유지하면서 지연 시간을 1/3로 줄이는 방법을 익혔다.",
        why="join!은 세 fetch Future를 동시에 poll한다. 각 Future는 100ms 타이머를 등록하고 Pending이 되며, 가상 시간 100ms에 모두 깨어나 완료된다. join! 결과는 인자 순서를 보존하므로 vec![a, b, c]가 입력 순서와 일치한다.",
        compiler="ids[i]는 Copy이므로 여러 fetch에 그대로 넘길 수 있고, log는 Arc::clone으로 공유한다. join!의 반환 타입은 (u32, u32, u32)다.",
        runtime="세 Future는 같은 태스크 안에서 동시에 대기한다. 각자 100ms 타이머를 등록하므로 전체 대기는 100ms다. 만약 fetch가 CPU를 오래 쓰는 작업이었다면 join!만으로는 병렬화되지 않는다.",
        mistakes=["join! 결과를 Vec에 담을 때 순서를 섞는 경우", "ids를 세 번 move하려 해서 Copy를 잊는 경우", "I/O가 아닌 CPU-bound 작업도 join!으로 병렬화된다고 착각하는 경우"],
        real_world="여러 심볼의 시세 스냅샷을 동시에 조회하거나, 주문 전 잔고/포지션/리스크 한도를 동시에 확인할 때 흔히 하는 리팩터링이다. 개수가 런타임에 정해지면 Chapter 03의 JoinSet이나 spawn을 사용한다.",
    ),
]

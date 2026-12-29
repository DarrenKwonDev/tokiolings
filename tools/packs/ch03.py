from ._base import ex

CHAPTER = {
    "code": "03",
    "title": "Spawning",
    "dir": "03_spawning",
    "summary": "tokio::spawn, JoinHandle, 태스크 독립 실행, panic 처리, JoinSet",
    "intro": """
`tokio::spawn`은 Future를 **태스크(Task)** 로 만들어 Tokio 런타임의 스케줄러에 맡긴다. 태스크는 OS 스레드와 1:1이 아니다. 여러 태스크가 소수의 워커 스레드 위에서 번갈아 실행된다. 태스크는 독립적으로 실행되므로 호출자가 JoinHandle을 기다리지 않아도 계속 진행할 수 있고, JoinHandle을 drop해도 태스크는 취소되지 않는다.

이 챕터에서는 태스크 생성, JoinHandle로 결과/panic 수집, detach 의미, 여러 태스크를 JoinSet으로 관리하는 방법을 다룬다. 모든 테스트는 가상 시간을 사용해 태스크들이 실제로 겹쳐 실행되는지 확인한다.
""",
    "goals": [
        "tokio::spawn으로 독립적인 태스크를 만들고 JoinHandle로 결과를 받는다.",
        "JoinHandle을 drop하는 것과 abort하는 것의 차이를 설명한다.",
        "태스크 안에서 발생한 panic이 JoinError로 호출자에게 전달되는 것을 확인한다.",
        "JoinSet으로 동적으로 늘어나는 태스크를 수집하고 정리한다.",
        "여러 태스크의 완료 순서가 비결정적일 수 있음을 인정하고 정렬 등으로 결과를 안정화한다.",
    ],
    "notes": "tokio::spawn에 넘기는 Future는 Send + 'static이어야 한다. 태스크가 호출자와 독립적으로 스케줄되기 때문이다. JoinHandle::await의 결과는 Result<T, JoinError>다.",
    "docs": [
        ("tokio::spawn", "https://docs.rs/tokio/latest/tokio/task/fn.spawn.html"),
        ("tokio::task::JoinHandle", "https://docs.rs/tokio/latest/tokio/task/struct.JoinHandle.html"),
        ("tokio::task::JoinSet", "https://docs.rs/tokio/latest/tokio/task/struct.JoinSet.html"),
        ("Tokio Tutorial - Spawning", "https://tokio.rs/tokio/tutorial/spawning"),
    ],
}

EXERCISES = [
    ex(
        id="023", slug="tokio_spawn", title="tokio::spawn", difficulty="Beginner", kind="Implementation", time_minutes=4,
        objective="tokio::spawn으로 값을 두 배로 만드는 태스크를 만들고 JoinHandle로 결과를 받는다.",
        theory="tokio::spawn은 Future를 받아 JoinHandle<T>를 즉시 반환한다. 태스크는 런타임이 스케줄하는 대로 실행되며, JoinHandle.await는 Result<T, JoinError>를 준다. Future가 'static이어야 하므로 외부 값을 쓸 때는 async move로 소유권을 넘긴다.",
        apis=["tokio::spawn", "async move", "JoinHandle::await"],
        requirements=["값을 두 배로 만드는 작업을 tokio::spawn으로 실행하시오.", "태스크의 결과를 await해 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["실제로 tokio::spawn을 사용했는지 확인한다. 호출한 태스크에서 value * 2만 계산해도 동작 테스트는 통과한다."],
        tests=["doubles_value", "handles_zero_and_large", "works_from_inside_another_task"],
        stub="""
pub async fn spawn_double(value: u32) -> u32 {
    todo!()
}
""",
        solution=r"""
pub async fn spawn_double(value: u32) -> u32 {
    let handle = tokio::spawn(async move { value * 2 });
    handle.await.expect("spawned task panicked")
}
""",
        wrong=r"""
pub async fn spawn_double(value: u32) -> u32 {
    // Wrong operation, and no task is spawned.
    value + 2
}
""",
        test=r"""
use exercise::spawn_double;

#[tokio::test]
async fn doubles_value() {
    assert_eq!(spawn_double(21).await, 42);
    assert_eq!(spawn_double(1).await, 2);
}

#[tokio::test]
async fn handles_zero_and_large() {
    assert_eq!(spawn_double(0).await, 0);
    assert_eq!(spawn_double(1_000_000).await, 2_000_000);
}

#[tokio::test]
async fn works_from_inside_another_task() {
    let outer = tokio::spawn(async { spawn_double(21).await });
    assert_eq!(outer.await.unwrap(), 42);
}
""",
        hints=[
            "Future를 새 태스크로 보내려면 Tokio의 spawn 함수를 사용한다. 값은 async move 블록 안으로 이동시킨다.",
            "let handle = tokio::spawn(async move { value * 2 }); 그다음 handle.await는 Result를 돌려주므로 expect/unwrap으로 값을 꺼낸다.",
            "1) handle = tokio::spawn(async move { value * 2 }) 2) handle.await.expect(...) 반환.",
        ],
        learned="tokio::spawn으로 Future를 독립적인 태스크로 만들고 JoinHandle.await로 결과를 받는 기본 형태를 익혔다.",
        why="async move 블록이 value를 소유해 'static Future가 되고, tokio::spawn이 이를 태스크로 등록한다. handle.await는 태스크가 끝나면 Ok(value*2)를 준다.",
        compiler="spawn에는 Future + Send + 'static이 필요하다. u32는 Send이고 async move 블록은 외부 참조를 캡처하지 않으므로 만족한다.",
        runtime="런타임이 이 태스크를 큐에 넣고 워커가 poll한다. 호출 태스크는 handle.await에서 Pending이 되어 다른 태스크를 실행할 수 있다.",
        mistakes=["async move 대신 async를 써서 value를 빌리다 'static 오류를 내는 경우", "handle.await의 Result를 벗기지 않고 u32로 쓰려는 경우", "spawn한 태스크가 즉시 실행된다고 가정하는 경우"],
        real_world="들어오는 연결마다 요청 처리 태스크를 만들거나, 백그라운드 모니터링 작업을 띄울 때 쓰는 가장 기본 API다.",
    ),
    ex(
        id="024", slug="join_handle", title="JoinHandle", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="두 JoinHandle을 await해 두 태스크의 결과를 순서대로 수집한다.",
        theory="JoinHandle<T>는 태스크의 완료를 기다리고 결과를 꺼내는 핸들이다. 두 핸들을 순서대로 await하면 첫 번째가 끝난 뒤 두 번째 결과를 받는다. 두 태스크 자체는 이미 독립적으로 실행 중이므로 await 순서가 실행 시작 순서를 바꾸지는 않는다.",
        apis=["tokio::task::JoinHandle", "JoinHandle::await", "Result<T, JoinError>"],
        requirements=["전달받은 두 JoinHandle의 결과를 각각 await하시오.", "(a의 결과, b의 결과) 튜플을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "핸들을 drop하거나 abort하지 마시오."],
        tests=["collects_both_results", "keeps_input_order", "waits_for_delayed_tasks"],
        stub="""
use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    todo!()
}
""",
        solution=r"""
use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    let first = a.await.expect("first task panicked");
    let second = b.await.expect("second task panicked");
    (first, second)
}
""",
        wrong=r"""
use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    // Wrong: never collects the second task's value, so b is detached.
    let first = a.await.unwrap();
    (first, 0)
}
""",
        test=r"""
use exercise::join_two_handles;
use tokio::time::{sleep, Duration};

#[tokio::test]
async fn collects_both_results() {
    let a = tokio::spawn(async { 10 });
    let b = tokio::spawn(async { 32 });
    assert_eq!(join_two_handles(a, b).await, (10, 32));
}

#[tokio::test]
async fn keeps_input_order() {
    // b finishes first, but the tuple must still be (a, b).
    let a = tokio::spawn(async {
        sleep(Duration::from_millis(30)).await;
        1
    });
    let b = tokio::spawn(async { 2 });
    assert_eq!(join_two_handles(a, b).await, (1, 2));
}

#[tokio::test(start_paused = true)]
async fn waits_for_delayed_tasks() {
    let start = tokio::time::Instant::now();
    let a = tokio::spawn(async {
        sleep(Duration::from_millis(50)).await;
        50
    });
    let b = tokio::spawn(async {
        sleep(Duration::from_millis(20)).await;
        20
    });
    assert_eq!(join_two_handles(a, b).await, (50, 20));
    assert_eq!(start.elapsed().as_millis() as u64, 50);
}
""",
        hints=[
            "JoinHandle을 await하면 Result<T, JoinError>가 나온다. 두 핸들을 각각 await해야 한다.",
            "let first = a.await.expect(...); let second = b.await.expect(...); (first, second) 반환.",
            "1) a.await의 성공 값 추출 2) b.await의 성공 값 추출 3) (first, second) 반환.",
        ],
        learned="JoinHandle.await가 태스크 완료를 기다리고 Result로 결과를 전달한다는 것을 익혔다.",
        why="b가 먼저 끝나도 a.await가 먼저 호출되면 a가 완료될 때까지 호출자가 기다린다. 그 후 b.await는 이미 준비된 결과를 즉시 반환한다. 튜플 순서는 await 순서로 정해진다.",
        compiler="JoinHandle<u32>의 Output은 Result<u32, JoinError>다. expect/unwrap으로 JoinError를 처리해야 u32를 얻는다.",
        runtime="두 태스크는 각자 스케줄된다. b가 먼저 완료되면 그 결과는 JoinHandle 안에 저장되어 있다가 await 시 전달된다.",
        mistakes=["두 핸들 중 하나만 await하고 다른 하나를 잊는 경우(두 번째 태스크는 detach됨)", "JoinError 처리를 무시하는 경우"],
        real_world="여러 백그라운드 작업을 띄워 두고 특정 순서로 결과를 모아야 할 때 사용한다. 하지만 개수가 가변이면 JoinSet이 더 편하다.",
    ),
    ex(
        id="025", slug="task_return_value", title="태스크 반환값", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="태스크가 소유한 String을 변환해 반환하고, 그 반환값을 호출자가 받는다.",
        theory="tokio::spawn에 넘긴 async 블록의 마지막 값이 태스크의 Output이 된다. JoinHandle<T>의 T가 그 타입이다. String을 async move로 태스크에 넘기면 호출자는 그 소유권을 잃고, 태스크가 변환한 새 String을 결과로 돌려받는다.",
        apis=["tokio::spawn", "async move", "String::to_uppercase", "JoinHandle::await"],
        requirements=["text를 소유한 태스크를 spawn하시오.", "태스크 안에서 text를 대문자로 변환해 반환하시오.", "호출자는 태스크의 반환값을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["변환 작업이 tokio::spawn 태스크 안에서 일어나는지 확인한다. 호출자에서 바로 to_uppercase를 호출해도 동작 테스트는 통과한다."],
        tests=["returns_uppercase", "handles_empty_and_unicode", "callable_from_another_task"],
        stub="""
pub async fn spawned_upper(text: String) -> String {
    todo!()
}
""",
        solution=r"""
pub async fn spawned_upper(text: String) -> String {
    let handle = tokio::spawn(async move { text.to_uppercase() });
    handle.await.expect("uppercase task panicked")
}
""",
        wrong=r"""
pub async fn spawned_upper(text: String) -> String {
    // Wrong: returns the text unchanged.
    text
}
""",
        test=r"""
use exercise::spawned_upper;

#[tokio::test]
async fn returns_uppercase() {
    assert_eq!(spawned_upper("hello, tokio".to_string()).await, "HELLO, TOKIO");
    assert_eq!(spawned_upper("Order-42".to_string()).await, "ORDER-42");
}

#[tokio::test]
async fn handles_empty_and_unicode() {
    assert_eq!(spawned_upper(String::new()).await, "");
    assert_eq!(spawned_upper("straße".to_string()).await, "STRASSE");
}

#[tokio::test]
async fn callable_from_another_task() {
    let outer = tokio::spawn(async { spawned_upper("nested".to_string()).await });
    assert_eq!(outer.await.unwrap(), "NESTED");
}
""",
        hints=[
            "String의 소유권을 태스크로 넘기고, 태스크가 변환한 결과를 JoinHandle로 받아야 한다.",
            "let handle = tokio::spawn(async move { text.to_uppercase() }); handle.await.expect(...)를 반환한다.",
            "1) spawn(async move { text.to_uppercase() }) 2) handle.await의 성공 값 반환.",
        ],
        learned="태스크의 Output이 JoinHandle<T>의 T가 되며, 소유권을 넘긴 데이터를 변환해 결과로 돌려받는 흐름을 익혔다.",
        why="text가 async move 블록으로 이동하고, 태스크가 to_uppercase로 새 String을 만들어 반환한다. handle.await가 그 String을 호출자에게 전달한다.",
        compiler="async move 블록이 String을 소유하므로 Future는 'static이고 Send다. JoinHandle의 T는 String으로 추론된다.",
        runtime="태스크가 완료되면 결과 String이 JoinHandle을 통해 전달된다. 호출자는 그동안 다른 일을 할 수 있다.",
        mistakes=["text를 태스크로 넘긴 뒤 호출자에서 다시 사용하려는 경우", "to_uppercase가 유니코드 규칙에 따라 길이가 달라질 수 있음을 모르는 경우(예: ß → SS)"],
        real_world="요청 본문을 백그라운드 태스크에서 파싱/정규화/서명해 결과를 돌려받는 패턴이다. 태스크 경계를 넘을 때 데이터 소유권이 어떻게 이동하는지 감각을 잡는 것이 중요하다.",
    ),
    ex(
        id="026", slug="join_handle_drop_detach", title="JoinHandle drop과 detach", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="JoinHandle을 drop해도 태스크는 취소되지 않고 계속 실행된다는 것을 관찰한다.",
        theory="JoinHandle을 drop하면 태스크와의 연결만 끊어지고 태스크는 detach되어 계속 실행된다. 태스크를 중단하려면 abort()를 명시적으로 호출해야 한다. 이 문제에서는 핸들을 drop한 뒤 Notify로 신호를 보내고, 태스크가 로그에 \"done\"을 남기는지 확인한다.",
        apis=["JoinHandle drop", "tokio::task::detach semantics", "tokio::sync::Notify", "Notify::notify_one"],
        requirements=["release.notified().await 이후 log에 \"done\"을 push하는 태스크를 spawn하시오.", "그 태스크의 JoinHandle을 await하지 말고 drop하시오.", "release.notify_one()으로 신호를 보내고 태스크가 로그를 기록할 기회를 준 뒤 로그 스냅샷을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "JoinHandle::abort를 호출하지 마시오."],
        manual_review=["핸들을 await하거나 abort하지 않고 drop한 뒤 Notify로 깨우는지 확인한다. 로그가 비어 있으면 실패한다."],
        tests=["task_finishes_after_handle_drop", "log_records_completion", "keeps_preexisting_log_entries"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

pub async fn detach_and_release(
    log: Arc<Mutex<Vec<String>>>,
    release: Arc<Notify>,
) -> Vec<String> {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

pub async fn detach_and_release(
    log: Arc<Mutex<Vec<String>>>,
    release: Arc<Notify>,
) -> Vec<String> {
    let task_log = Arc::clone(&log);
    let task_release = Arc::clone(&release);
    let handle = tokio::spawn(async move {
        task_release.notified().await;
        task_log.lock().expect("log poisoned").push("done".to_string());
    });
    // Dropping a JoinHandle detaches the task; it does NOT cancel it.
    drop(handle);
    release.notify_one();
    // Let the detached task run to completion before reading the log.
    tokio::task::yield_now().await;
    let snapshot = log.lock().expect("log poisoned").clone();
    snapshot
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

pub async fn detach_and_release(
    log: Arc<Mutex<Vec<String>>>,
    release: Arc<Notify>,
) -> Vec<String> {
    let task_log = Arc::clone(&log);
    let task_release = Arc::clone(&release);
    let handle = tokio::spawn(async move {
        task_release.notified().await;
        task_log.lock().unwrap().push("done".to_string());
    });
    // Wrong: abort() cancels the task; dropping a handle alone would not.
    handle.abort();
    drop(handle);
    release.notify_one();
    tokio::task::yield_now().await;
    let snapshot = log.lock().unwrap().clone();
    snapshot
}
""",
        test=r"""
use exercise::detach_and_release;
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

#[tokio::test]
async fn task_finishes_after_handle_drop() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let release = Arc::new(Notify::new());
    let snapshot = detach_and_release(log.clone(), release).await;
    assert_eq!(snapshot, vec!["done".to_string()]);
}

#[tokio::test]
async fn log_records_completion() {
    let log = Arc::new(Mutex::new(Vec::new()));
    let release = Arc::new(Notify::new());
    let _ = detach_and_release(log.clone(), release).await;
    // Yield once more; a detached task is allowed to finish asynchronously.
    tokio::task::yield_now().await;
    assert_eq!(*log.lock().unwrap(), vec!["done".to_string()]);
}

#[tokio::test]
async fn keeps_preexisting_log_entries() {
    let log = Arc::new(Mutex::new(vec!["start".to_string()]));
    let release = Arc::new(Notify::new());
    let snapshot = detach_and_release(log, release).await;
    assert_eq!(snapshot, vec!["start".to_string(), "done".to_string()]);
}
""",
        hints=[
            "JoinHandle을 drop하는 것과 abort()하는 것은 다르다. drop만 하면 태스크는 계속 실행된다.",
            "태스크가 release.notified().await 뒤에 로그를 쓰도록 만들고, handle을 drop한 다음 release.notify_one()을 호출한다. 호출자가 로그를 읽기 전에 tokio::task::yield_now().await로 태스크가 실행될 기회를 준다.",
            "1) log를 clone해 태스크로 move 2) spawn { release.notified().await; log.push(\"done\") } 3) drop(handle) 4) release.notify_one() 5) yield_now().await 6) log 스냅샷 반환.",
        ],
        learned="JoinHandle을 drop하면 태스크가 detach되어 계속 실행되며, 취소하려면 abort()가 필요하다는 것을 실험으로 확인했다.",
        why="JoinHandle은 태스크를 소유하지 않는 관찰 핸들이다. drop해도 태스크는 런타임 큐에 남아 있고, notify_one이 저장한 permit 덕분에 신호가 유실되지 않아 태스크가 깨어나 로그를 쓴다. yield_now로 호출자가 한 번 양보하면 태스크가 완료된다.",
        compiler="JoinHandle을 drop해도 컴파일 오류나 경고는 없다. 태스크 클로저는 release와 log의 Arc를 소유하므로 'static과 Send를 만족한다.",
        runtime="런타임은 detach된 태스크를 계속 스케줄한다. Notify는 대기자가 없을 때 notify_one을 호출해도 permit을 저장하므로, 태스크가 아직 notified를 poll하지 않았어도 신호를 받는다.",
        mistakes=["JoinHandle을 drop하면 태스크가 취소된다고 생각하는 경우", "drop한 태스크의 결과를 받을 수 있다고 기대하는 경우", "notify_waiters를 써서 아직 등록되지 않은 waiter의 신호를 잃는 경우"],
        real_world="fire-and-forget 백그라운드 작업(로그 전송, 메트릭 플러시)은 JoinHandle을 저장하지 않고 detach한다. 반대로 요청 취소 시 태스크를 반드시 중단해야 한다면 abort()나 CancellationToken을 사용해야 한다.",
    ),
    ex(
        id="027", slug="spawn_many_collect", title="여러 태스크 생성 및 결과 수집", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="값마다 태스크를 spawn하고 JoinHandle을 순서대로 수집해 동시 실행 시간을 확인한다.",
        theory="각 값에 대해 tokio::spawn으로 태스크를 만들면 모든 작업이 동시에 진행된다. JoinHandle을 Vec에 모아 두고 나중에 순서대로 await하면 결과 순서는 입력 순서와 같아진다. 각 태스크가 value 밀리초만큼 sleep하므로 전체 경과 시간은 합이 아니라 최댓값이 된다.",
        apis=["tokio::spawn", "Vec<JoinHandle<T>>", "JoinHandle::await", "tokio::time::sleep"],
        requirements=["values의 각 v마다 v 밀리초 sleep한 뒤 v*v를 반환하는 태스크를 spawn하시오.", "모든 결과를 입력 순서대로 Vec<u64>로 모으시오.", "경과한 가상 시간(ms)을 함께 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "각 태스크를 spawn한 직후 바로 await하지 마시오."],
        tests=["preserves_input_order", "tasks_run_concurrently", "handles_empty_and_single"],
        stub="""
use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    todo!()
}
""",
        solution=r"""
use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    let start = Instant::now();
    let mut handles = Vec::with_capacity(values.len());
    for value in values {
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(value)).await;
            value * value
        }));
    }
    let mut results = Vec::with_capacity(handles.len());
    for handle in handles {
        results.push(handle.await.expect("worker task panicked"));
    }
    (results, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    // Wrong: spawns and immediately awaits one task at a time, so delays add up.
    let start = Instant::now();
    let mut results = Vec::new();
    for value in values {
        let handle = tokio::spawn(async move {
            sleep(Duration::from_millis(value)).await;
            value * value
        });
        results.push(handle.await.unwrap());
    }
    (results, start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::spawn_all;

#[tokio::test(start_paused = true)]
async fn preserves_input_order() {
    let (results, elapsed) = spawn_all(vec![30, 10, 20]).await;
    assert_eq!(results, vec![900, 100, 400]);
    assert_eq!(elapsed, 30);
}

#[tokio::test(start_paused = true)]
async fn tasks_run_concurrently() {
    let (results, elapsed) = spawn_all(vec![100, 100, 100, 100]).await;
    assert_eq!(results, vec![10_000; 4]);
    assert_eq!(elapsed, 100);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_and_single() {
    assert_eq!(spawn_all(vec![]).await, (vec![], 0));
    assert_eq!(spawn_all(vec![25]).await, (vec![625], 25));
    assert_eq!(spawn_all(vec![0]).await, (vec![0], 0));
}
""",
        hints=[
            "모든 태스크를 먼저 spawn해 JoinHandle을 Vec에 모아 두어야 동시에 실행된다. spawn 직후 await하면 순차 실행이 된다.",
            "for value in values { handles.push(tokio::spawn(async move { sleep(Duration::from_millis(value)).await; value * value })); } 그다음 handles를 순서대로 await해 results에 push한다.",
            "1) start 기록 2) 모든 v에 대해 spawn하며 handles에 저장 3) handles를 순서대로 await해 결과 수집 4) (results, elapsed) 반환.",
        ],
        learned="여러 태스크를 먼저 모두 spawn한 뒤 JoinHandle을 나중에 수집하면 동시 실행과 입력 순서 보존을 모두 얻을 수 있다.",
        why="각 태스크는 독립적으로 30/10/20ms 타이머를 등록한다. join을 나중에 하므로 세 타이머가 동시에 흐르고, 가장 긴 30ms에 모든 태스크가 완료된다. JoinHandle을 입력 순서대로 await하므로 결과 Vec도 입력 순서를 유지한다.",
        compiler="각 태스크의 Future는 value: u64를 move로 캡처해 'static이며 Send다. handles의 원소 타입은 JoinHandle<u64>다.",
        runtime="태스크마다 별도의 스케줄 단위가 생기지만 OS 스레드가 값마다 생기는 것은 아니다. 모든 태스크가 같은 워커 풀에서 실행된다.",
        mistakes=["spawn한 직후 바로 await해 순차 실행으로 만드는 경우", "JoinHandle을 순서 없이 완료 순서대로 수집해 결과 순서가 바뀌는 경우", "태스크 수가 매우 많을 때 제한 없이 생성하는 경우(Chapter 10의 Semaphore 참고)"],
        real_world="여러 심볼의 히스토리 데이터를 동시에 받아오거나, 샤드별 집계를 병렬로 계산할 때 사용하는 형태다. 결과 순서를 보장해야 하면 JoinHandle을 입력 순서대로 모아야 한다.",
    ),
    ex(
        id="028", slug="task_panic_handling", title="태스크 내부 panic 처리", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="태스크 안에서 발생한 panic이 호출자를 죽이지 않고 JoinError로 전달된다는 것을 확인한다.",
        theory="tokio::spawn으로 만든 태스크에서 panic이 나면 그 태스크만 unwind되고 런타임은 계속 동작한다. JoinHandle.await는 Err(JoinError)를 반환하며, 이 에러는 is_panic()으로 확인할 수 있다. 호출자는 panic을 Result로 처리해 프로그램 전체가 죽지 않게 할 수 있다.",
        apis=["tokio::spawn", "JoinHandle::await", "JoinError", "JoinError::is_panic"],
        requirements=["should_panic이 true이면 태스크 안에서 panic하시오.", "그렇지 않으면 7을 반환하는 태스크를 만드시오.", "JoinError를 사람이 읽을 수 있는 String으로 변환해 Err로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "호출자를 panic시켜서는 안 됩니다."],
        tests=["successful_task_returns_ok", "panic_becomes_err", "runtime_recovers_after_panic"],
        stub="""
pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    todo!()
}
""",
        solution=r"""
pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    let handle = tokio::spawn(async move {
        if should_panic {
            panic!("boom from spawned task");
        }
        7
    });
    handle.await.map_err(|err| {
        if err.is_panic() {
            format!("task failed: {err}")
        } else {
            format!("task cancelled: {err}")
        }
    })
}
""",
        wrong=r"""
pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    let handle = tokio::spawn(async move {
        if should_panic {
            panic!("boom from spawned task");
        }
        7
    });
    // Wrong: unwrap lets the JoinError escape as a panic in the caller.
    Ok(handle.await.unwrap())
}
""",
        test=r"""
use exercise::run_maybe_panics;

#[tokio::test]
async fn successful_task_returns_ok() {
    assert_eq!(run_maybe_panics(false).await, Ok(7));
}

#[tokio::test]
async fn panic_becomes_err() {
    let result = run_maybe_panics(true).await;
    let err = result.expect_err("a panicking task must be reported as Err");
    assert!(!err.is_empty());
    assert!(err.to_lowercase().contains("panic"), "unexpected message: {err}");
}

#[tokio::test]
async fn runtime_recovers_after_panic() {
    assert!(run_maybe_panics(true).await.is_err());
    assert_eq!(run_maybe_panics(false).await, Ok(7));
}
""",
        hints=[
            "tokio::spawn 태스크 안에서 panic이 나면 JoinHandle.await가 Err(JoinError)를 반환한다. 호출자에서 unwrap하지 말고 Result로 변환해야 한다.",
            "handle.await.map_err(|err| ...)를 사용한다. err.is_panic()으로 panic 여부를 구분하고 format!(\"... {err}\")로 메시지를 만들 수 있다.",
            "1) spawn(async move { if should_panic { panic!(...) } 7 }) 2) handle.await 3) map_err로 String 변환해 반환.",
        ],
        learned="spawn된 태스크의 panic은 JoinError로 격리되어 호출자가 Result로 처리할 수 있다는 것을 확인했다.",
        why="Tokio는 태스크의 Future를 poll하다 panic이 나면 이를 catch해 JoinError::Panic으로 JoinHandle에 저장한다. 다른 태스크와 런타임은 계속 동작한다.",
        compiler="handle.await의 타입은 Result<u32, JoinError>다. unwrap하면 JoinError에서 panic하지만, map_err를 쓰면 Result<u32, String>으로 바꿀 수 있다.",
        runtime="panic한 태스크의 JoinHandle은 Err를 반환하고, 같은 런타임의 다른 태스크는 영향을 받지 않는다. 단, panic hook이 stderr에 메시지를 출력할 수 있다.",
        mistakes=["JoinHandle.await를 unwrap해 panic을 호출자로 전파하는 경우", "panic을 정상적인 에러 처리 수단으로 남용하는 경우", "spawn_blocking 스레드의 panic도 같은 방식으로 처리된다는 점을 놓치는 경우"],
        real_world="요청 처리 태스크가 panic해도 서버 전체가 죽지 않게 하려면 JoinError를 로깅하고 500 응답으로 바꿔야 한다. 다만 panic은 복구 가능한 오류가 아니므로 정상 오류는 Result로 다루는 것이 원칙이다.",
    ),
    ex(
        id="029", slug="join_set", title="JoinSet", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="JoinSet에 태스크를 넣고 join_next로 완료되는 대로 결과를 수집한다.",
        theory="JoinSet은 동적으로 늘어나는 태스크 집합을 관리한다. set.spawn(future)로 태스크를 추가하고, set.join_next().await는 완료된 태스크 하나의 결과를 Option<Result<T, JoinError>>로 준다. 모든 태스크가 끝나고 JoinSet이 비면 None이 된다. JoinSet을 drop하면 남은 태스크들이 abort된다.",
        apis=["tokio::task::JoinSet", "JoinSet::spawn", "JoinSet::join_next"],
        requirements=["delays의 각 d마다 d 밀리초 sleep 후 d*10을 반환하는 태스크를 JoinSet에 spawn하시오.", "join_next로 모든 결과를 수집하시오.", "수집한 값들과 경과 가상 시간(ms)을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "완료 순서는 보장되지 않으므로 정렬은 테스트에서 처리한다."],
        manual_review=["JoinSet::spawn과 join_next 루프를 사용했는지 확인한다."],
        tests=["collects_all_results", "runs_tasks_concurrently", "handles_empty_input"],
        stub="""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

pub async fn join_set_delays(delays: Vec<u64>) -> (Vec<u64>, u64) {
    todo!()
}
""",
        solution=r"""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

pub async fn join_set_delays(delays: Vec<u64>) -> (Vec<u64>, u64) {
    let start = Instant::now();
    let mut set = JoinSet::new();
    for delay in delays {
        set.spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            delay * 10
        });
    }
    let mut values = Vec::new();
    while let Some(result) = set.join_next().await {
        values.push(result.expect("join_set task panicked"));
    }
    (values, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

pub async fn join_set_delays(delays: Vec<u64>) -> (Vec<u64>, u64) {
    let start = Instant::now();
    let mut set = JoinSet::new();
    for delay in delays {
        set.spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            delay * 10
        });
    }
    // Wrong: join_next is called only once, so all other tasks are dropped.
    let values = match set.join_next().await {
        Some(result) => vec![result.unwrap()],
        None => Vec::new(),
    };
    (values, start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::join_set_delays;

#[tokio::test(start_paused = true)]
async fn collects_all_results() {
    let (mut values, elapsed) = join_set_delays(vec![30, 10, 20]).await;
    values.sort_unstable();
    assert_eq!(values, vec![100, 200, 300]);
    assert_eq!(elapsed, 30);
}

#[tokio::test(start_paused = true)]
async fn runs_tasks_concurrently() {
    let (values, elapsed) = join_set_delays(vec![80, 80, 80]).await;
    assert_eq!(values.len(), 3);
    assert!(values.iter().all(|v| *v == 800));
    assert_eq!(elapsed, 80);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_input() {
    assert_eq!(join_set_delays(vec![]).await, (vec![], 0));
    let (values, elapsed) = join_set_delays(vec![0]).await;
    assert_eq!(values, vec![0]);
    assert_eq!(elapsed, 0);
}
""",
        hints=[
            "JoinSet에 모든 태스크를 넣은 뒤, 비어질 때까지 join_next().await를 반복해야 한다.",
            "set.spawn(async move { ... })로 추가하고 while let Some(result) = set.join_next().await { ... }로 수집한다. 반환값은 Result<T, JoinError>다.",
            "1) start 기록 2) JoinSet 생성 후 각 delay를 spawn 3) join_next 루프로 values에 push 4) (values, elapsed) 반환.",
        ],
        learned="JoinSet이 동적으로 늘어나는 태스크 집합을 관리하고 완료 순서대로 결과를 수집한다는 것을 익혔다.",
        why="각 태스크는 delay만큼 sleep하므로 10ms, 20ms, 30ms 순서로 완료된다. join_next는 준비된 태스크의 결과를 하나씩 반환하고, 모든 태스크가 끝나면 None을 반환한다.",
        compiler="set.spawn의 Future는 Send + 'static이어야 한다. join_next가 주는 Result<T, JoinError>에서 expect로 값을 꺼낸다.",
        runtime="JoinSet은 내부적으로 태스크를 추적한다. set이 drop될 때 아직 남아 있는 태스크는 abort되어 누수가 없다. join_next는 완료된 태스크가 없으면 Pending이다.",
        mistakes=["join_next를 한 번만 호출하고 나머지 결과를 버리는 경우(JoinSet drop 시 남은 태스크가 abort됨)", "완료 순서를 입력 순서로 착각하는 경우", "JoinSet을 계속 유지하면서 완료된 태스크를 회수하지 않아 메모리가 쌓이는 경우"],
        real_world="네트워크 서버에서 연결마다 태스크를 JoinSet에 넣고 하나가 끝날 때마다 회수하는 패턴, 또는 여러 다운로드 작업을 동적으로 추가하며 관리할 때 JoinSet이 적합하다.",
    ),
    ex(
        id="030", slug="parallel_job_collector", title="병렬 작업 수집기 구현", difficulty="Intermediate", kind="Mini Project", time_minutes=12,
        objective="Job 목록을 JoinSet으로 병렬 실행하고, 결과를 id 순서로 정렬해 결정적으로 반환한다.",
        theory="실무에서는 태스크 완료 순서가 입력 순서와 다를 수 있다. 이 문제는 Job { id, delay_ms, value }를 병렬로 실행해 (id, value*2) 결과를 모으고, id 순서로 정렬해 반환한다. 또한 전체 경과 가상 시간이 가장 긴 delay가 되도록 모든 Job을 동시에 시작해야 한다.",
        apis=["tokio::task::JoinSet", "Vec::sort_by_key", "tokio::time::sleep", "tokio::time::Instant"],
        requirements=["각 Job마다 delay_ms만큼 sleep한 뒤 (id, value*2)를 반환하는 태스크를 JoinSet에 spawn하시오.", "모든 결과를 수집해 id 오름차순으로 정렬하시오.", "정렬된 결과와 경과 가상 시간(ms)을 반환하시오.", "jobs가 비면 (vec![], 0)을 반환하시오."],
        constraints=["함수 시그니처와 Job 구조체를 변경하지 마시오."],
        manual_review=["모든 Job을 먼저 JoinSet에 넣고 나중에 결과를 수집하는지 확인한다."],
        tests=["sorts_results_by_id", "elapsed_is_longest_delay", "handles_empty_and_single_jobs"],
        stub="""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Job {
    pub id: u32,
    pub delay_ms: u64,
    pub value: u64,
}

pub async fn collect_jobs(jobs: Vec<Job>) -> (Vec<(u32, u64)>, u64) {
    todo!()
}
""",
        solution=r"""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Job {
    pub id: u32,
    pub delay_ms: u64,
    pub value: u64,
}

pub async fn collect_jobs(jobs: Vec<Job>) -> (Vec<(u32, u64)>, u64) {
    let start = Instant::now();
    let mut set = JoinSet::new();
    for job in jobs {
        set.spawn(async move {
            sleep(Duration::from_millis(job.delay_ms)).await;
            (job.id, job.value * 2)
        });
    }
    let mut results = Vec::new();
    while let Some(result) = set.join_next().await {
        results.push(result.expect("job task panicked"));
    }
    results.sort_by_key(|(id, _)| *id);
    (results, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Job {
    pub id: u32,
    pub delay_ms: u64,
    pub value: u64,
}

pub async fn collect_jobs(jobs: Vec<Job>) -> (Vec<(u32, u64)>, u64) {
    // Wrong: waits for each job as soon as it is spawned, so delays add up.
    let start = Instant::now();
    let mut set = JoinSet::new();
    let mut results = Vec::new();
    for job in jobs {
        set.spawn(async move {
            sleep(Duration::from_millis(job.delay_ms)).await;
            (job.id, job.value * 2)
        });
        if let Some(result) = set.join_next().await {
            results.push(result.unwrap());
        }
    }
    results.sort_by_key(|(id, _)| *id);
    (results, start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::{collect_jobs, Job};

fn job(id: u32, delay_ms: u64, value: u64) -> Job {
    Job { id, delay_ms, value }
}

#[tokio::test(start_paused = true)]
async fn sorts_results_by_id() {
    // Completion order is 2, 3, 1; the API must return id order.
    let jobs = vec![job(1, 30, 5), job(2, 10, 7), job(3, 20, 9)];
    let (results, elapsed) = collect_jobs(jobs).await;
    assert_eq!(results, vec![(1, 10), (2, 14), (3, 18)]);
    assert_eq!(elapsed, 30);
}

#[tokio::test(start_paused = true)]
async fn elapsed_is_longest_delay() {
    let jobs = vec![job(10, 40, 1), job(11, 100, 2), job(12, 60, 3), job(13, 20, 4)];
    let (results, elapsed) = collect_jobs(jobs).await;
    assert_eq!(results, vec![(10, 2), (11, 4), (12, 6), (13, 8)]);
    assert_eq!(elapsed, 100);
}

#[tokio::test(start_paused = true)]
async fn handles_empty_and_single_jobs() {
    assert_eq!(collect_jobs(vec![]).await, (vec![], 0));
    let (results, elapsed) = collect_jobs(vec![job(7, 25, 11)]).await;
    assert_eq!(results, vec![(7, 22)]);
    assert_eq!(elapsed, 25);
}
""",
        hints=[
            "모든 Job을 JoinSet에 넣어 두면 delay가 긴 작업이 끝날 때까지 짧은 작업들은 먼저 완료된다. 완료 순서는 id 순서와 다를 수 있다.",
            "for job in jobs { set.spawn(async move { sleep(...).await; (job.id, job.value * 2) }); }로 모두 넣은 뒤 while let Some(...) = set.join_next().await로 모으고 sort_by_key(|(id, _)| *id)로 정렬한다.",
            "1) start 기록 2) JoinSet 생성, 모든 job spawn 3) join_next 루프로 results 수집 4) id로 정렬 5) (results, elapsed) 반환.",
        ],
        learned="병렬 작업 수집기에서 완료 순서와 무관하게 결정적인 결과를 만들려면 id 같은 키로 정렬해야 하며, 모든 작업을 먼저 spawn해야 지연이 겹친다는 것을 익혔다.",
        why="세 Job은 각자 30/10/20ms 타이머를 동시에 시작한다. 완료 순서는 id 2, 3, 1이지만 sort_by_key가 id 순서로 되돌린다. 전체 시간은 가장 긴 30ms다.",
        compiler="Job은 Send + 'static이므로 async move 블록으로 이동할 수 있다. JoinSet의 결과 타입은 (u32, u64)로 추론된다.",
        runtime="JoinSet은 완료된 태스크를 큐에 보관하고 join_next가 이를 꺼낸다. 태스크 완료 순서는 스케줄링에 따라 달라질 수 있으므로 정렬이 결정성을 보장한다.",
        mistakes=["spawn 직후 join_next를 호출해 병렬성이 사라지는 경우", "정렬을 빠뜨려 테스트가 완료 순서에 의존하게 되는 경우", "JoinSet을 drop해 남은 태스크가 abort되는 것을 모르는 경우"],
        real_world="여러 거래소에서 시세를 병렬로 조회해 거래소 id 순으로 정렬하거나, 여러 리스크 검사를 병렬로 돌린 뒤 결과를 고정 순서로 집계할 때 쓰는 패턴이다.",
    ),
]

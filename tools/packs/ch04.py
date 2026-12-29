from ._base import ex

CHAPTER = {
    "code": "04",
    "title": "Runtime and Scheduling",
    "dir": "04_runtime_and_scheduling",
    "summary": "#[tokio::main], Runtime Builder, current_thread/multi_thread, yield_now, spawn_blocking",
    "intro": """
Tokio 런타임(Runtime)은 Future를 poll하고, 깨어난 태스크를 스케줄링하며, 타이머와 I/O 드라이버를 구동하는 실행 환경이다. `#[tokio::main]`은 이 런타임을 만들어 `main`을 `block_on`으로 감싸 주는 매크로일 뿐이다. 직접 `Builder`로 런타임을 만들 줄 알면 라이브러리 코드나 테스트에서 런타임을 더 유연하게 다룰 수 있다.

`current_thread` 런타임은 한 OS 스레드 위에서 모든 태스크를 협력적으로 실행하고, `multi_thread` 런타임은 워커 스레드 풀을 사용한다. 어느 쪽이든 태스크는 `.await` 지점에서 양보해야 다른 태스크가 실행된다. CPU를 오래 쓰는 작업은 `spawn_blocking`이나 별도 스레드로 격리해야 한다. Rayon은 CPU-bound 병렬 작업을 데이터 병렬 방식으로 처리하는 별도 라이브러리로, Tokio의 비동기 I/O와는 역할이 다르다.
""",
    "goals": [
        "#[tokio::main]이 런타임을 만들고 block_on을 호출하는 매크로임을 설명한다.",
        "Builder로 current_thread / multi_thread 런타임을 직접 만들고 block_on한다.",
        "current_thread에서는 태스크가 호출한 OS 스레드와 같은 스레드에서 실행됨을 확인한다.",
        "multi_thread 런타임의 워커 수와 태스크 실행 스레드를 관찰한다.",
        "yield_now가 협력적 스케줄링에서 다른 태스크에 실행 기회를 주는 역할을 이해한다.",
        "spawn_blocking으로 블로킹 작업을 전용 스레드로 격리한다.",
    ],
    "notes": "CPU-bound 작업은 Tokio 워커를 오래 점유하면 안 된다. 짧으면 spawn_blocking, 데이터 병렬 대량 연산이면 Rayon 같은 라이브러리를 고려한다. 둘 다 'await 지점'이 없는 계산을 다루는 도구라는 점이 비동기 I/O와 다르다.",
    "docs": [
        ("tokio::main", "https://docs.rs/tokio/latest/tokio/attr.main.html"),
        ("tokio::runtime::Builder", "https://docs.rs/tokio/latest/tokio/runtime/struct.Builder.html"),
        ("tokio::task::yield_now", "https://docs.rs/tokio/latest/tokio/task/fn.yield_now.html"),
        ("tokio::task::spawn_blocking", "https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html"),
    ],
}

EXERCISES = [
    ex(
        id="031", slug="tokio_main_macro", title="#[tokio::main] 이해", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="#[tokio::main]이 붙은 async 함수가 동기 함수로 변환되어 런타임을 만들고 block_on한다는 것을 확인한다.",
        theory="#[tokio::main]은 async fn을 동기 fn으로 바꾸는 속성 매크로다. 매크로는 함수 본문을 런타임 생성 + block_on 호출로 감싼다. 그래서 호출자는 .await 없이 일반 함수처럼 호출한다. 기본값은 multi_thread 런타임이며, 'static이 아닌 인자를 받는 async main은 허용되지 않는다.",
        apis=["#[tokio::main]", "tokio::spawn", "block_on (macro-generated)"],
        requirements=["#[tokio::main]이 붙은 exercise 함수 안에서 tokio::spawn으로 6 * 7을 계산하는 태스크를 만드시오.", "그 결과를 await해 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "#[tokio::main] 속성을 제거하지 마시오."],
        manual_review=["tokio::spawn으로 태스크를 만들었는지 확인한다. 42를 바로 반환해도 동작 테스트는 통과한다."],
        tests=["returns_spawned_value", "is_callable_from_sync_test", "works_from_multiple_os_threads"],
        stub="""
#[tokio::main]
pub async fn exercise() -> u32 {
    todo!()
}
""",
        solution=r"""
#[tokio::main]
pub async fn exercise() -> u32 {
    let handle = tokio::spawn(async { 6 * 7 });
    handle.await.expect("task panicked")
}
""",
        wrong=r"""
#[tokio::main]
pub async fn exercise() -> u32 {
    // Wrong value. The macro still creates a runtime, but the answer is 36.
    6 * 6
}
""",
        test=r"""
use exercise::exercise;

#[test]
fn returns_spawned_value() {
    assert_eq!(exercise(), 42);
}

#[test]
fn is_callable_from_sync_test() {
    // Two calls prove each call creates a fresh runtime and blocks until done.
    assert_eq!(exercise(), 42);
    assert_eq!(exercise(), 42);
}

#[test]
fn works_from_multiple_os_threads() {
    let first = std::thread::spawn(exercise);
    let second = std::thread::spawn(exercise);
    assert_eq!(first.join().unwrap(), 42);
    assert_eq!(second.join().unwrap(), 42);
}
""",
        hints=[
            "#[tokio::main]이 붙으면 함수는 겉으로 동기 함수처럼 보인다. 본문은 async이므로 tokio::spawn과 .await를 쓸 수 있다.",
            "let handle = tokio::spawn(async { 6 * 7 }); 그다음 handle.await의 Result에서 값을 꺼내 반환한다.",
            "1) handle = tokio::spawn(async { 6 * 7 }) 2) handle.await.expect(...) 반환.",
        ],
        learned="#[tokio::main]이 async 함수를 동기 진입점으로 바꾸고 내부에서 런타임을 생성해 block_on한다는 것을 확인했다.",
        why="매크로가 확장되면 exercise()는 호출 시마다 새 런타임을 만들고 async 블록을 block_on한다. async 블록 안에서는 tokio::spawn으로 태스크를 만들고 await할 수 있다.",
        compiler="#[tokio::main]은 async fn에만 붙일 수 있고, 인자를 받는 async fn에는 붙일 수 없다. 매크로 확장 결과 호출자는 .await 없이 exercise()를 호출한다.",
        runtime="기본 매크로는 multi_thread 런타임을 만든다. 호출할 때마다 새 런타임이 생성되고, block_on이 반환되면 런타임이 종료된다.",
        mistakes=["#[tokio::main]이 붙은 함수를 다른 async 함수 안에서 .await하려는 경우(이미 동기 함수다)", "이미 런타임 안에서 #[tokio::main] 함수를 호출해 'Cannot start a runtime from within a runtime' panic을 내는 경우", "인자를 받는 async main을 만들려다 컴파일 오류를 내는 경우"],
        real_world="main 진입점에서는 #[tokio::main]이 편리하다. 라이브러리나 테스트 헬퍼에서는 호출자의 런타임을 존중해야 하므로 매크로 대신 Runtime::new/Builder를 직접 쓰는 경우가 많다.",
    ),
    ex(
        id="032", slug="runtime_direct_block_on", title="Runtime 직접 생성 및 block_on", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="#[tokio::main] 없이 Builder로 런타임을 만들고 block_on으로 async 코드를 실행한다.",
        theory="tokio::runtime::Builder::new_current_thread().enable_all().build()은 현재 스레드용 런타임을 만든다. rt.block_on(future)는 그 런타임 컨텍스트에서 Future를 완료까지 실행한다. 이 패턴은 동기 함수 안에서 비동기 코드를 실행해야 할 때 매크로 없이 사용할 수 있는 기본형이다.",
        apis=["tokio::runtime::Builder::new_current_thread", "Builder::enable_all", "Builder::build", "Runtime::block_on"],
        requirements=["new_current_thread 런타임을 직접 생성하고 enable_all을 호출하시오.", "block_on 안에서 value * 3 + 1을 계산하는 태스크를 spawn해 await하시오.", "결과를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "#[tokio::main]을 사용하지 마시오."],
        manual_review=["Builder로 런타임을 직접 만들고 block_on을 호출했는지 확인한다."],
        tests=["computes_expected_value", "repeatable_calls", "boundary_values"],
        stub="""
pub fn run_once(value: u32) -> u32 {
    todo!()
}
""",
        solution=r"""
pub fn run_once(value: u32) -> u32 {
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .expect("failed to build runtime");
    runtime.block_on(async move {
        let handle = tokio::spawn(async move { value * 3 + 1 });
        handle.await.expect("task panicked")
    })
}
""",
        wrong=r"""
pub fn run_once(value: u32) -> u32 {
    // Wrong: never builds a runtime; returns the input unchanged.
    value
}
""",
        test=r"""
use exercise::run_once;

#[test]
fn computes_expected_value() {
    assert_eq!(run_once(0), 1);
    assert_eq!(run_once(4), 13);
    assert_eq!(run_once(100), 301);
}

#[test]
fn repeatable_calls() {
    for value in 0..20 {
        assert_eq!(run_once(value), value * 3 + 1);
    }
}

#[test]
fn boundary_values() {
    let input = (u32::MAX - 1) / 3;
    assert_eq!(run_once(input), input * 3 + 1);
}
""",
        hints=[
            "동기 함수 안에서 async 코드를 실행하려면 런타임 객체가 필요하다. tokio::runtime::Builder로 직접 만들어 보자.",
            "let rt = tokio::runtime::Builder::new_current_thread().enable_all().build().unwrap(); 그다음 rt.block_on(async move { ... })로 Future를 실행한다.",
            "1) Builder::new_current_thread().enable_all().build() 2) rt.block_on(async move { let h = tokio::spawn(async move { value * 3 + 1 }); h.await.unwrap() }) 반환.",
        ],
        learned="Builder로 런타임을 직접 생성하고 block_on으로 async 코드를 실행하는 방법을 익혔다.",
        why="Builder가 현재 스레드용 런타임과 I/O/타이머 드라이버를 만든다. block_on은 그 런타임 위에서 async 블록을 완료까지 poll하고, 내부의 spawn된 태스크 결과를 반환한다.",
        compiler="block_on의 반환 타입은 Future::Output이다. async move 블록이 value를 소유하므로 'static 제약을 만족한다.",
        runtime="new_current_thread 런타임은 호출한 OS 스레드에서만 태스크를 실행한다. block_on이 끝나면 런타임은 drop된다.",
        mistakes=["enable_all을 빼고 타이머/I/O를 쓰다가 panic하는 경우", "이미 Tokio 런타임 안에서 block_on을 호출해 중첩 런타임 panic을 내는 경우", "block_on 안에서 std::thread::sleep으로 런타임을 막는 경우"],
        real_world="FFI 경계, 동기 CLI 진입점, 테스트 헬퍼에서 비동기 라이브러리를 호출할 때 쓰는 패턴이다. 이미 비동기 컨텍스트 안이라면 block_on 대신 .await를 사용해야 한다.",
    ),
    ex(
        id="033", slug="current_thread_runtime", title="current_thread runtime", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="current_thread 런타임에서 spawn된 태스크들이 호출한 OS 스레드와 같은 ThreadId에서 실행된다는 것을 관찰한다.",
        theory="current_thread 런타임은 하나의 OS 스레드 위에서 여러 태스크를 협력적으로 실행한다. block_on을 호출한 스레드가 곧 실행 스레드이며, tokio::spawn된 태스크도 모두 그 스레드에서 poll된다. 따라서 태스크들이 block_on 호출자의 ThreadId와 같은 ID를 관찰한다.",
        apis=["Builder::new_current_thread", "tokio::spawn", "std::thread::current().id()", "Runtime::block_on"],
        requirements=["current_thread 런타임을 만드시오.", "그 런타임 안에서 태스크 3개를 spawn해 각 태스크가 실행된 OS 스레드의 ThreadId를 수집하시오.", "block_on을 호출한 스레드의 ThreadId와 세 태스크의 ThreadId 목록을 (호출자, 태스크들)로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "multi_thread 런타임을 사용하지 마시오."],
        tests=["all_tasks_share_caller_thread", "three_tasks_are_collected", "works_from_another_os_thread"],
        stub="""
use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    todo!()
}
""",
        solution=r"""
use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    let caller = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .expect("failed to build runtime");
    let ids = runtime.block_on(async {
        let mut handles = Vec::new();
        for _ in 0..3 {
            handles.push(tokio::spawn(async {
                tokio::task::yield_now().await;
                std::thread::current().id()
            }));
        }
        let mut ids = Vec::new();
        for handle in handles {
            ids.push(handle.await.expect("task panicked"));
        }
        ids
    });
    (caller, ids)
}
""",
        wrong=r"""
use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    // Wrong runtime kind: worker threads are distinct from the caller thread.
    let caller = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .enable_all()
        .build()
        .unwrap();
    let ids = runtime.block_on(async {
        let mut ids = Vec::new();
        for _ in 0..3 {
            ids.push(tokio::spawn(async { std::thread::current().id() }).await.unwrap());
        }
        ids
    });
    (caller, ids)
}
""",
        test=r"""
use exercise::task_ids;
use std::thread;

#[test]
fn all_tasks_share_caller_thread() {
    let caller = thread::current().id();
    let (reported, ids) = task_ids();
    assert_eq!(reported, caller);
    for id in &ids {
        assert_eq!(*id, caller, "current_thread tasks must run on the caller OS thread");
    }
}

#[test]
fn three_tasks_are_collected() {
    let (_, ids) = task_ids();
    assert_eq!(ids.len(), 3);
}

#[test]
fn works_from_another_os_thread() {
    let handle = thread::spawn(|| {
        let this_thread = thread::current().id();
        let (reported, ids) = task_ids();
        assert_eq!(reported, this_thread);
        assert!(ids.iter().all(|id| *id == this_thread));
        ids.len()
    });
    assert_eq!(handle.join().unwrap(), 3);
}
""",
        hints=[
            "OS 스레드가 하나뿐인 런타임을 직접 만들어야 한다. block_on을 호출한 스레드와 태스크가 실행되는 스레드가 같은지 ThreadId로 비교한다.",
            "Builder::new_current_thread().enable_all().build()로 런타임을 만들고, block_on 안에서 tokio::spawn 세 개를 만든다. 각 태스크에서 std::thread::current().id()를 반환하게 한다.",
            "1) caller = current().id() 2) current_thread 런타임 생성 3) block_on에서 태스크 3개 spawn 후 join해 ids 수집 4) (caller, ids) 반환.",
        ],
        learned="current_thread 런타임의 모든 태스크가 block_on 호출자와 같은 OS 스레드에서 실행된다는 것을 ThreadId로 확인했다.",
        why="current_thread 런타임은 별도 워커 스레드를 만들지 않고 block_on을 호출한 스레드를 실행 스레드로 사용한다. spawn된 태스크는 모두 그 스레드의 실행 큐에서 poll된다. yield_now가 있어도 같은 스레드다.",
        compiler="ThreadId는 Copy+Eq이므로 Vec에 담아 반환할 수 있다. 태스크 Future는 'static이어야 하므로 외부 참조 없이 current().id()를 직접 읽는다.",
        runtime="태스크 세 개가 하나의 OS 스레드에서 번갈아 실행된다. 한 태스크가 await 없이 무한 루프를 돌면 같은 런타임의 다른 태스크는 영원히 실행되지 못한다.",
        mistakes=["current_thread 런타임이 태스크마다 스레드를 만든다고 생각하는 경우", "CPU-bound 루프를 yield 없이 돌려 같은 런타임의 타이머/다른 태스크를 굶기는 경우", "멀티스레드 런타임과 ThreadId 관찰 결과를 혼동하는 경우"],
        real_world="current_thread 런타임은 테스트, 단일 스레드 CLI, LocalSet과 함께 쓰는 !Send 작업, WASM 타깃에서 유용하다. 멀티 코어 병렬성이 필요 없는 I/O 중심 작업에서는 오버헤드가 적다.",
    ),
    ex(
        id="034", slug="multi_thread_runtime", title="multi_thread runtime", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=8,
        objective="multi_thread 런타임의 워커 스레드 수를 확인하고, spawn된 태스크가 호출자와 다른 워커 스레드에서 실행됨을 관찰한다.",
        theory="Builder::new_multi_thread().worker_threads(n)은 n개의 워커 스레드를 가진 런타임을 만든다. block_on은 호출 스레드에서 Future를 구동하지만, tokio::spawn된 태스크는 워커 풀에서 실행된다. Handle::current().metrics().num_workers()로 설정된 워커 수를 확인할 수 있다. worker_threads를 지정하지 않으면 보통 CPU 코어 수를 사용하므로 환경에 따라 달라진다. 여기서는 3으로 명시해 결정적으로 검증한다.",
        apis=["Builder::new_multi_thread", "Builder::worker_threads", "Handle::current().metrics().num_workers", "tokio::spawn"],
        requirements=["worker_threads(3)인 multi_thread 런타임을 만드시오.", "그 런타임 안에서 호출자 ThreadId와 태스크 1개의 ThreadId, worker_threads 수, task_count=1을 RuntimeReport로 반환하시오."],
        constraints=["함수 시그니처와 RuntimeReport 구조체를 변경하지 마시오."],
        tests=["reports_three_workers", "task_runs_off_caller_thread", "report_is_consistent_across_calls"],
        stub="""
use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    todo!()
}
""",
        solution=r"""
use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    let caller_thread = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(3)
        .enable_all()
        .build()
        .expect("failed to build multi_thread runtime");
    let (worker_threads, task_thread) = runtime.block_on(async {
        let workers = tokio::runtime::Handle::current().metrics().num_workers();
        let handle = tokio::spawn(async { std::thread::current().id() });
        let task_thread = handle.await.expect("task panicked");
        (workers, task_thread)
    });
    RuntimeReport {
        worker_threads,
        task_count: 1,
        task_thread,
        caller_thread,
    }
}
""",
        wrong=r"""
use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    // Wrong runtime: one worker and it is the caller thread itself.
    let caller_thread = std::thread::current().id();
    let runtime = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .unwrap();
    let (worker_threads, task_thread) = runtime.block_on(async {
        let workers = tokio::runtime::Handle::current().metrics().num_workers();
        let handle = tokio::spawn(async { std::thread::current().id() });
        (workers, handle.await.unwrap())
    });
    RuntimeReport {
        worker_threads,
        task_count: 1,
        task_thread,
        caller_thread,
    }
}
""",
        test=r"""
use exercise::inspect_runtime;
use std::thread;

#[test]
fn reports_three_workers() {
    let report = inspect_runtime();
    assert_eq!(report.worker_threads, 3);
    assert_eq!(report.task_count, 1);
}

#[test]
fn task_runs_off_caller_thread() {
    let report = inspect_runtime();
    assert_eq!(report.caller_thread, thread::current().id());
    assert_ne!(
        report.task_thread, report.caller_thread,
        "spawned tasks on a multi_thread runtime run on worker threads, not the block_on caller thread"
    );
}

#[test]
fn report_is_consistent_across_calls() {
    let a = inspect_runtime();
    let b = inspect_runtime();
    assert_eq!(a.worker_threads, b.worker_threads);
    assert_eq!(a.caller_thread, b.caller_thread);
    assert_eq!(a.task_count, 1);
}
""",
        hints=[
            "멀티스레드 런타임은 Builder::new_multi_thread()로 만들고 worker_threads(3)으로 워커 수를 명시한다. 워커 수는 Handle::current().metrics().num_workers()로 읽을 수 있다.",
            "caller_thread는 block_on 바깥에서 std::thread::current().id()로 기록한다. block_on 안에서 tokio::spawn한 태스크가 std::thread::current().id()를 반환하게 해 task_thread를 얻는다.",
            "1) caller 기록 2) multi_thread worker_threads(3) 런타임 생성 3) block_on에서 num_workers와 spawn 태스크의 ThreadId 수집 4) RuntimeReport 조립.",
        ],
        learned="multi_thread 런타임이 지정한 수의 워커 스레드를 만들고, spawn된 태스크가 block_on 호출자와 다른 워커에서 실행된다는 것을 확인했다.",
        why="new_multi_thread는 워커 스레드 3개를 만들고 태스크를 그 큐에 분배한다. block_on은 호출자 스레드에서 실행되지만 spawn된 태스크는 워커가 poll하므로 ThreadId가 다르다.",
        compiler="ThreadId: Send + Copy이므로 spawn된 태스크가 반환할 수 있고 block_on 결과로 꺼낼 수 있다. RuntimeReport는 Eq를 유도해 비교 가능하다.",
        runtime="Tokio 워커는 work-stealing 방식으로 태스크를 실행한다. 어떤 워커가 특정 태스크를 실행할지는 보장되지 않으므로, 테스트는 '호출자와 다르다'와 '워커 수'만 확인하고 특정 워커를 지정하지 않는다.",
        mistakes=["worker_threads를 지정하지 않아 머신마다 테스트 결과가 달라지는 경우", "multi_thread에서도 block_on Future가 워커에서 실행된다고 착각하는 경우", "특정 태스크가 특정 워커에서 실행된다고 가정하는 경우"],
        real_workspace="",
        real_world="네트워크 서버, 거래 시스템처럼 여러 연결과 타이머를 동시에 처리해야 하는 서비스의 기본 런타임이다. 워커 수는 CPU 코어 수와 워크로드(주로 CPU-bound인지 I/O-bound인지)를 고려해 조정한다.",
    ),
    ex(
        id="035", slug="yield_now_cooperative", title="yield_now와 협력적 스케줄링", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=7,
        objective="yield_now().await가 다른 Future에게 실행 기회를 넘겨 실행 순서가 섞이게 만든다는 것을 관찰한다.",
        theory="Tokio 태스크는 협력적(cooperative)으로 스케줄된다. 한 Future가 await 없이 계속 실행되면 같은 스레드의 다른 작업은 실행되지 못한다. tokio::task::yield_now().await는 현재 태스크가 스스로 Pending을 반환하고 스케줄러 큐 뒤로 물러나게 해 다른 작업이 poll될 기회를 만든다. 이 문제에서는 join!이 poll하는 두 async 블록 사이에서 실행 순서가 어떻게 바뀌는지 로그로 확인한다.",
        apis=["tokio::task::yield_now", "tokio::join!", "cooperative scheduling"],
        requirements=["A 블록은 steps번 반복하며 \"A\"를 기록하고 매 반복마다 yield_now().await 하시오.", "B 블록은 \"B\"를 한 번 기록하시오.", "두 블록을 join!하고 로그 벡터를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "spawn을 사용하지 않고 join!으로 두 async 블록을 진행시키시오."],
        tests=["three_steps_interleave", "one_step", "zero_steps"],
        stub="""
use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    let log = Arc::new(Mutex::new(Vec::new()));
    let a_log = Arc::clone(&log);
    let b_log = Arc::clone(&log);
    let a = async move {
        for _ in 0..steps {
            a_log.lock().expect("log poisoned").push("A");
            tokio::task::yield_now().await;
        }
    };
    let b = async move {
        b_log.lock().expect("log poisoned").push("B");
    };
    tokio::join!(a, b);
    let result = log.lock().expect("log poisoned").clone();
    result
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};

pub async fn interleave(steps: usize) -> Vec<&'static str> {
    // Wrong: no yield_now, so A runs all its steps before B gets polled.
    let log = Arc::new(Mutex::new(Vec::new()));
    let a_log = Arc::clone(&log);
    let b_log = Arc::clone(&log);
    let a = async move {
        for _ in 0..steps {
            a_log.lock().unwrap().push("A");
        }
    };
    let b = async move {
        b_log.lock().unwrap().push("B");
    };
    tokio::join!(a, b);
    let result = log.lock().unwrap().clone();
    result
}
""",
        test=r"""
use exercise::interleave;

#[tokio::test]
async fn three_steps_interleave() {
    // A0 -> yield -> B -> A1 -> yield -> A2 -> yield -> A finishes.
    assert_eq!(interleave(3).await, vec!["A", "B", "A", "A"]);
}

#[tokio::test]
async fn one_step() {
    assert_eq!(interleave(1).await, vec!["A", "B"]);
}

#[tokio::test]
async fn zero_steps() {
    assert_eq!(interleave(0).await, vec!["B"]);
}
""",
        hints=[
            "join!은 첫 번째 Future를 poll한 뒤 Pending이면 두 번째 Future를 poll한다. A가 매 반복마다 스스로 Pending이 되게 만들어야 B가 끼어들 수 있다.",
            "A 블록의 반복문 안에서 로그를 push한 뒤 tokio::task::yield_now().await를 호출한다. B 블록은 로그에 \"B\"를 한 번 push한다. 로그는 Arc<Mutex<Vec<&'static str>>>로 공유한다.",
            "1) log, a_log, b_log Arc 준비 2) a = async move { for _ in 0..steps { push(\"A\"); yield_now().await; } } 3) b = async move { push(\"B\"); } 4) join!(a,b) 5) log 복사해 반환.",
        ],
        learned="yield_now가 협력적 스케줄링에서 다른 Future에게 실행 기회를 넘기는 명시적 양보 지점이라는 것을 관찰했다.",
        why="join!은 A를 먼저 poll한다. A는 \"A\"를 push하고 yield_now에서 Pending을 반환하므로 join!이 B를 poll해 \"B\"가 기록된다. 이후 A가 재개될 때마다 한 번씩 \"A\"를 기록하고 마지막 반복 뒤 완료된다. steps=3이면 A, B, A, A가 된다.",
        compiler="async move 블록이 Arc clone을 소유한다. MutexGuard는 push 문장이 끝나면서 drop되므로 yield_now를 가로질러 held되지 않는다. 만약 guard를 들고 yield하면 future가 Send가 아니게 될 수 있다.",
        runtime="yield_now는 현재 태스크를 스케줄 큐 뒤로 보내고 Pending을 반환한다. 다른 태스크가 없으면 즉시 재개될 수도 있지만, join!의 경우 B가 아직 poll되지 않았으므로 B가 실행 기회를 얻는다.",
        mistakes=["MutexGuard를 들고 yield_now를 await해 Send 문제나 불필요한 lock 점유를 만드는 경우", "yield_now가 OS 스레드를 양보한다고 생각하는 경우(같은 태스크 스케줄러 큐에서의 협력적 양보다)", "CPU-bound 루프에서 yield를 전혀 호출하지 않아 타이머와 다른 태스크를 굶기는 경우"],
        real_world="긴 스트림 처리나 대량의 메시지를 한 태스크에서 처리할 때 주기적으로 yield_now를 호출하면 같은 워커의 타이머/다른 연결이 굶지 않는다. 다만 진짜 병렬 CPU 작업은 spawn_blocking/Rayon으로 옮겨야 한다.",
    ),
    ex(
        id="036", slug="spawn_blocking", title="spawn_blocking", difficulty="Intermediate", kind="Implementation", time_minutes=8,
        objective="CPU를 오래 쓰는 체크섬 계산을 spawn_blocking으로 전용 블로킹 스레드에 위임하고 스레드 ID를 관찰한다.",
        theory="tokio::task::spawn_blocking은 블로킹/CPU-bound 클로저를 Tokio의 blocking thread pool에서 실행한다. async 런타임 워커를 점유하지 않으므로 다른 I/O 태스크와 타이머가 계속 진행된다. 반환값은 JoinHandle이며 .await로 Result를 받는다. 클로저는 'static + Send여야 한다. 여기서는 FNV-1a 64비트 체크섬을 blocking 스레드에서 계산하고, 호출자와 blocking 스레드의 ThreadId를 함께 반환한다.",
        apis=["tokio::task::spawn_blocking", "std::thread::current().id()", "JoinHandle::await"],
        requirements=["fnv1a(&data) 계산을 spawn_blocking 클로저 안에서 수행하시오.", "blocking 스레드 안에서 계산한 체크섬과 그 스레드의 ThreadId, 호출자 ThreadId를 (checksum, blocking_thread, caller_thread)로 반환하시오."],
        constraints=["함수 시그니처와 fnv1a 함수를 변경하지 마시오.", "계산을 async 태스크 안에서 직접 수행하지 마시오."],
        tests=["known_checksums", "runs_on_blocking_thread", "empty_and_binary_data"],
        stub="""
use std::thread::ThreadId;

pub fn fnv1a(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in data {
        hash ^= u64::from(*byte);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

pub async fn blocking_checksum(data: Vec<u8>) -> (u64, ThreadId, ThreadId) {
    todo!()
}
""",
        solution=r"""
use std::thread::ThreadId;

pub fn fnv1a(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in data {
        hash ^= u64::from(*byte);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

pub async fn blocking_checksum(data: Vec<u8>) -> (u64, ThreadId, ThreadId) {
    let caller = std::thread::current().id();
    let (checksum, blocking_thread) = tokio::task::spawn_blocking(move || {
        let checksum = fnv1a(&data);
        (checksum, std::thread::current().id())
    })
    .await
    .expect("blocking checksum task panicked");
    (checksum, blocking_thread, caller)
}
""",
        wrong=r"""
use std::thread::ThreadId;

pub fn fnv1a(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in data {
        hash ^= u64::from(*byte);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

pub async fn blocking_checksum(data: Vec<u8>) -> (u64, ThreadId, ThreadId) {
    // Wrong: does the work inline on the runtime worker and reports the caller as the blocking thread.
    let caller = std::thread::current().id();
    (fnv1a(&data), caller, caller)
}
""",
        test=r"""
use exercise::{blocking_checksum, fnv1a};
use std::thread;

#[tokio::test]
async fn known_checksums() {
    assert_eq!(fnv1a(b""), 0xcbf29ce484222325);
    assert_eq!(fnv1a(b"hello"), 0xa430d84680aabd0b);
    let (checksum, _, _) = blocking_checksum(b"hello".to_vec()).await;
    assert_eq!(checksum, 0xa430d84680aabd0b);
}

#[tokio::test]
async fn runs_on_blocking_thread() {
    let caller = thread::current().id();
    let (_, worker, reported_caller) = blocking_checksum(b"abc".to_vec()).await;
    assert_eq!(reported_caller, caller);
    assert_ne!(worker, caller, "spawn_blocking must run on a blocking-pool thread");
}

#[tokio::test]
async fn empty_and_binary_data() {
    let (empty, _, _) = blocking_checksum(Vec::new()).await;
    assert_eq!(empty, 0xcbf29ce484222325);

    let data: Vec<u8> = (0..=255u8).cycle().take(10_000).collect();
    let expected = fnv1a(&data);
    let (checksum, worker, caller) = blocking_checksum(data).await;
    assert_eq!(checksum, expected);
    assert_ne!(worker, caller);
}
""",
        hints=[
            "CPU 계산은 async 블록 안에 두면 워커 스레드를 막는다. tokio::task::spawn_blocking에 move 클로저를 넘겨 blocking thread pool에서 실행한다.",
            "let caller = std::thread::current().id(); 를 먼저 기록하고 spawn_blocking(move || (fnv1a(&data), std::thread::current().id())).await로 체크섬과 스레드 ID를 받는다.",
            "1) caller 기록 2) spawn_blocking(move || { let c = fnv1a(&data); (c, current().id()) }).await 3) (checksum, blocking_thread, caller) 반환.",
        ],
        learned="spawn_blocking이 블로킹/CPU 작업을 전용 스레드 풀로 옮겨 async 워커를 보호하고, 결과를 JoinHandle로 받는다는 것을 익혔다.",
        why="spawn_blocking 클로저는 런타임 워커가 아닌 blocking thread pool의 스레드에서 실행되므로 ThreadId가 호출자와 다르다. data와 fnv1a는 move/참조로 안전하게 전달되고, await가 완료되면 체크섬과 스레드 ID가 돌아온다.",
        compiler="클로저는 FnOnce() -> T + Send + 'static이어야 한다. data: Vec<u8>을 move로 넘기고 반환 타입은 (u64, ThreadId)로 추론된다.",
        runtime="Tokio는 필요할 때 blocking 스레드를 만들고 유휴 상태가 되면 재사용한다. blocking 스레드는 워커 풀과 분리되어 있어 다른 async 태스크가 계속 실행될 수 있다.",
        mistakes=["계산을 그냥 async 블록 안에 두어 워커를 막는 경우", "spawn_blocking을 I/O 대기용으로 남용하는 경우(비동기 I/O는 tokio::fs/net을 사용)", "blocking 클로저 안에서 다시 Tokio 핸들의 block_on을 호출하는 경우"],
        real_world="비동기 서버에서 해시/서명/압축/이미지 처리/레거시 동기 DB 드라이버 호출을 실행할 때 표준 해법이다. 대량의 데이터 병렬 CPU 작업이라면 Rayon으로 별도 풀을 구성하는 편이 낫다.",
    ),
]

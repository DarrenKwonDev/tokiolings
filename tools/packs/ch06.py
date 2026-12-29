from ._base import ex

CHAPTER = {
    "code": "06",
    "title": "Shared State",
    "dir": "06_shared_state",
    "summary": "Arc<Mutex<T>>, 임계 영역과 await, tokio::sync::Mutex, RwLock, sharding, KV store",
    "intro": """
Tokio에서 공유 상태를 다루는 방법은 크게 두 가지다. 상태를 소유한 태스크에게 메시지로 요청하거나(Chapter 08), `Arc`로 감싼 동기화 프리미티브를 직접 공유하는 것이다. 이 챕터는 후자를 다룬다.

핵심 질문은 "락을 언제 잡고 언제 놓는가"다. `std::sync::Mutex`는 짧은 동기 임계 영역에 빠르지만, guard를 await 너머로 들고 가면 Future가 Send가 아니게 된다. `tokio::sync::Mutex`는 guard를 await 너머로 들고 갈 수 있지만 그만큼 비용이 있고, 잘못 쓰면 병렬성을 불필요하게 막는다. `RwLock`은 읽기 다중/쓰기 단독을 허용하고, 경합이 심하면 키를 여러 shard로 나누는 기법을 고려한다.
""",
    "goals": [
        "Arc<Mutex<T>>를 여러 Tokio 태스크에서 공유해 안전하게 갱신한다.",
        "MutexGuard가 drop될 때 잠금이 해제되는 RAII를 이해한다.",
        "std::sync::Mutex guard를 await 너머로 들고 가지 않도록 임계 영역을 캡슐화한다.",
        "tokio::sync::Mutex로 guard를 await 너머로 유지하는 패턴과 그 비용을 이해한다.",
        "RwLock의 동시 읽기와 sharding으로 경합을 줄이는 아이디어를 이해한다.",
        "RwLock 기반 Concurrent Key-Value Store와 compare-and-swap을 구현한다.",
    ],
    "notes": "Tokio 공식 문서는 임계 영역 안에 await가 없다면 std::sync::Mutex를 권장한다. tokio::sync::Mutex는 정말로 await를 가로질러 guard를 유지해야 할 때만 사용한다.",
    "docs": [
        ("Tokio Tutorial - Shared State", "https://tokio.rs/tokio/tutorial/shared-state"),
        ("tokio::sync::Mutex", "https://docs.rs/tokio/latest/tokio/sync/struct.Mutex.html"),
        ("tokio::sync::RwLock", "https://docs.rs/tokio/latest/tokio/sync/struct.RwLock.html"),
        ("std::sync::Mutex", "https://doc.rust-lang.org/std/sync/struct.Mutex.html"),
    ],
}

EXERCISES = [
    ex(
        id="044", slug="arc_mutex", title="Arc<Mutex<T>>", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="여러 Tokio 태스크가 Arc<Mutex<Vec<usize>>>를 공유해 각자 자신의 worker 번호를 기록하게 한다.",
        theory="Tokio 태스크 사이에 가변 상태를 공유하려면 Arc<Mutex<T>>가 기본형이다. Arc는 소유권을 공유하고 Mutex는 한 번에 하나의 접근만 허용한다. 각 태스크가 lock을 잡고 push한 뒤 guard를 drop하므로 await(여기서는 yield_now)를 guard 없이 수행한다.",
        apis=["Arc<Mutex<Vec<usize>>>", "Mutex::lock", "tokio::spawn", "tokio::task::yield_now"],
        requirements=["workers개의 태스크를 spawn하시오.", "worker 번호 w인 태스크는 per_worker번 자기 번호 w를 공유 Vec에 push하시오.", "모든 태스크가 끝난 뒤 Vec을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "공유 Vec을 태스크마다 복제하지 마시오."],
        manual_review=["tokio::spawn으로 workers개 태스크를 만들고 Arc<Mutex<Vec<usize>>>를 공유했는지 확인한다."],
        tests=["appends_every_worker", "handles_zero_dimensions", "larger_run_counts_each_worker"],
        stub="""
use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    todo!()
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    let shared = Arc::new(Mutex::new(Vec::new()));
    let mut handles = Vec::with_capacity(workers);
    for worker in 0..workers {
        let log = Arc::clone(&shared);
        handles.push(tokio::spawn(async move {
            for _ in 0..per_worker {
                tokio::task::yield_now().await;
                log.lock().expect("log mutex poisoned").push(worker);
            }
        }));
    }
    for handle in handles {
        handle.await.expect("worker task panicked");
    }
    let result = shared.lock().expect("log mutex poisoned").clone();
    result
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    // Wrong: only worker 0's entries are produced.
    let _ = workers;
    let shared = Arc::new(Mutex::new(vec![0usize; per_worker]));
    shared.lock().unwrap().clone()
}
""",
        test=r"""
use exercise::concurrent_append;

#[tokio::test]
async fn appends_every_worker() {
    let entries = concurrent_append(3, 4).await;
    assert_eq!(entries.len(), 12);
    for worker in 0..3 {
        assert_eq!(entries.iter().filter(|w| **w == worker).count(), 4);
    }
    assert!(entries.iter().all(|w| *w < 3));
}

#[tokio::test]
async fn handles_zero_dimensions() {
    assert!(concurrent_append(0, 5).await.is_empty());
    assert!(concurrent_append(3, 0).await.is_empty());
    assert!(concurrent_append(0, 0).await.is_empty());
}

#[tokio::test]
async fn larger_run_counts_each_worker() {
    let entries = concurrent_append(5, 20).await;
    assert_eq!(entries.len(), 100);
    for worker in 0..5 {
        assert_eq!(entries.iter().filter(|w| **w == worker).count(), 20);
    }
}
""",
        hints=[
            "공유 Vec을 Arc<Mutex<Vec<usize>>>로 감싸고 각 태스크에 Arc::clone을 넘긴다. lock은 push하는 동안만 잡고 await 전에 해제한다.",
            "for worker in 0..workers { let log = Arc::clone(&shared); handles.push(tokio::spawn(async move { for _ in 0..per_worker { yield_now().await; log.lock().unwrap().push(worker); } })); } 이후 모든 handle을 await하고 마지막에 shared의 Vec을 clone해 반환한다.",
            "1) shared = Arc::new(Mutex::new(Vec::new())) 2) worker마다 spawn 3) 각 반복에서 yield 후 lock.push(worker) 4) handle join 5) shared lock 결과 clone 반환.",
        ],
        learned="Arc<Mutex<T>>가 여러 Tokio 태스크 사이에서 가변 상태를 안전하게 공유하는 기본 패턴이며, lock은 짧게 유지해야 한다는 것을 익혔다.",
        why="모든 태스크가 같은 Mutex를 통해 Vec에 접근하므로 push가 직렬화되어 데이터 레이스가 없다. yield_now가 lock 바깥에 있어 태스크들이 번갈아 실행되며, 총 workers*per_worker개의 원소가 남는다.",
        compiler="Arc<Mutex<Vec<usize>>>는 Send+Sync이므로 tokio::spawn의 Future가 캡처할 수 있다. MutexGuard는 lock 문장이 끝나면서 drop되어 await 지점에서 Future가 guard를 들고 있지 않는다.",
        runtime="경합이 생기면 lock을 기다리는 태스크는 워커를 막지 않고 Pending이 된다. guard가 drop되면 대기 중인 태스크가 깨어난다.",
        mistakes=["lock guard를 await 너머로 들고 가 std::sync::Mutex에서는 컴파일 오류를 내는 경우", "lock을 잡은 채 많은 작업을 해 경합을 키우는 경우", "마지막에 lock을 풀지 않고 결과를 clone하지 않아 deadlock/compile 문제를 만드는 경우"],
        real_world="여러 연결 태스크가 공유하는 접속 로그, 통계, 작은 인메모리 캐시에 적합하다. 작업량이 많아지면 lock 범위를 줄이거나 샤딩/액터 패턴으로 옮긴다.",
    ),
    ex(
        id="045", slug="mutex_guard_raii", title="MutexGuard와 RAII", difficulty="Beginner", kind="Implementation", time_minutes=5,
        objective="MutexGuard가 스코프를 벗어날 때 자동으로 잠금을 해제하는 RAII 동작을 확인한다.",
        theory="Mutex::lock()은 MutexGuard를 반환한다. MutexGuard는 Deref/DerefMut로 내부 값에 접근하게 하고, drop될 때 뮤텍스를 해제한다. 함수가 반환되면 지역 guard는 자동으로 drop되므로 별도의 unlock 호출이 필요 없다. std::mem::forget으로 guard를 잊으면 잠금이 영원히 풀리지 않는다.",
        apis=["Mutex::lock", "MutexGuard", "Drop", "Mutex::try_lock"],
        requirements=["mutex를 잠그고 value를 Vec 끝에 push하시오.", "push 후 Vec의 길이를 반환하시오.", "함수가 끝나면 잠금이 해제되어야 하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["MutexGuard를 함수 밖으로 빼돌리거나 forget하지 않고 스코프 종료로 해제하는지 확인한다."],
        tests=["pushes_and_returns_len", "lock_is_available_after_return", "repeated_calls_do_not_deadlock"],
        stub="""
use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    todo!()
}
""",
        solution=r"""
use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    let mut guard = mutex.lock().expect("mutex poisoned");
    guard.push(value);
    guard.len()
}
""",
        wrong=r"""
use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    let mut guard = mutex.lock().unwrap();
    guard.push(value);
    let len = guard.len();
    // Wrong: leaks the guard, so the mutex is never unlocked.
    std::mem::forget(guard);
    len
}
""",
        test=r"""
use exercise::push_then_measure;
use std::sync::Mutex;

#[test]
fn pushes_and_returns_len() {
    let mutex = Mutex::new(vec![1, 2]);
    assert_eq!(push_then_measure(&mutex, 7), 3);
    let guard = mutex.try_lock().expect("mutex must be unlocked after the function returns");
    assert_eq!(*guard, vec![1, 2, 7]);
}

#[test]
fn lock_is_available_after_return() {
    let mutex = Mutex::new(Vec::new());
    for value in 0..10 {
        assert_eq!(push_then_measure(&mutex, value), value as usize + 1);
        assert!(mutex.try_lock().is_ok(), "lock was not released");
    }
}

#[test]
fn repeated_calls_do_not_deadlock() {
    // A fresh mutex per iteration keeps a leaked lock from blocking the next call.
    for value in 0..5 {
        let mutex = Mutex::new(vec![value]);
        assert_eq!(push_then_measure(&mutex, value + 1), 2);
        assert!(mutex.try_lock().is_ok(), "lock leaked on iteration {value}");
    }
}
""",
        hints=[
            "MutexGuard는 스코프를 벗어나면 자동으로 drop되면서 잠금을 풉니다. 직접 unlock할 필요가 없습니다.",
            "let mut guard = mutex.lock().unwrap(); guard.push(value); 그다음 guard.len()을 반환하면 함수 종료 시 guard가 drop됩니다.",
            "1) guard = mutex.lock().unwrap() 2) guard.push(value) 3) guard.len() 반환.",
        ],
        learned="MutexGuard의 Drop이 잠금 해제를 자동으로 수행하므로 잠금 범위는 guard의 스코프와 같다는 것을 확인했다.",
        why="함수가 반환될 때 지역 변수 guard가 drop되고, MutexGuard의 Drop 구현이 뮤텍스를 해제한다. 그래서 다음 try_lock이 성공한다. forget을 쓰면 Drop이 실행되지 않아 잠금이 영원히 남는다.",
        compiler="MutexGuard는 DerefMut를 구현하므로 &mut *guard로 Vec을 수정할 수 있다. guard.len()은 Vec::len으로 자동 역참조된다. Non-lexical lifetime 덕분에 마지막 사용 뒤 guard가 조기 drop될 수도 있다.",
        runtime="std::sync::Mutex는 OS 스레드를 블로킹할 수 있는 동기 프리미티브다. 임계 영역이 짧기 때문에 여기서는 async가 필요 없다.",
        mistakes=["guard를 std::mem::forget하거나 ManuallyDrop으로 감싸 잠금을 누수하는 경우", "lock을 중첩 호출해 자기 자신을 기다리는 deadlock을 만드는 경우", "guard를 drop한 뒤 내부 값 참조를 계속 쓰려는 경우"],
        real_world="RAII 기반 잠금은 panic이 나도 unwinding 중 guard가 drop되어 잠금이 풀린다는 장점이 있다. 임계 영역을 함수로 캡슐화하면 잠금 범위를 눈으로 확인하기 쉬워진다.",
    ),
    ex(
        id="046", slug="guard_across_await", title="await를 가로지르는 MutexGuard", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=8,
        objective="tokio::sync::Mutex의 guard를 await 너머로 유지하면 다른 태스크가 잠금을 얻지 못한다는 것을 관찰한다.",
        theory="tokio::sync::Mutex는 guard를 await 너머로 들고 갈 수 있다. guard가 살아 있는 동안 다른 태스크의 lock().await는 Pending이 되어 기다린다. 이 문제에서는 gate.notified().await를 guard 안에서 기다리게 해, main이 timeout으로 lock을 시도했을 때 실패하는지 확인한다. 문이 열리면 같은 guard로 한 번 더 증가시키고 값을 반환한다.",
        apis=["tokio::sync::Mutex", "tokio::sync::Notify", "tokio::time::timeout", "MutexGuard across await"],
        requirements=["mutex.lock().await으로 guard를 얻으시오.", "guard 안에서 값을 1 증가시키고 gate.notified().await 하시오.", "깨어난 뒤 같은 guard로 값을 한 번 더 증가시키고 최종 값을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "gate를 기다리는 동안 guard를 drop하지 마시오."],
        manual_review=["gate.notified().await가 guard 스코프 안에 있는지 확인한다. timeout 테스트가 이 동작을 직접 검증한다."],
        tests=["lock_is_held_across_await", "completes_after_notify", "concurrent_updates_are_serialized"],
        stub="""
use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    let mut guard = mutex.lock().await;
    *guard += 1;
    // The guard stays alive across this await; other lockers must wait.
    gate.notified().await;
    *guard += 1;
    *guard
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    // Wrong: releases the lock before awaiting the gate.
    {
        let mut guard = mutex.lock().await;
        *guard += 1;
    }
    gate.notified().await;
    let mut guard = mutex.lock().await;
    *guard += 1;
    *guard
}
""",
        test=r"""
use exercise::update_across_await;
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::{Mutex, Notify};

#[tokio::test(start_paused = true)]
async fn lock_is_held_across_await() {
    let mutex = Arc::new(Mutex::new(0));
    let gate = Arc::new(Notify::new());
    let worker = tokio::spawn(update_across_await(mutex.clone(), gate.clone()));
    tokio::task::yield_now().await; // let the worker acquire the lock and wait on gate

    let attempt = tokio::time::timeout(Duration::from_millis(10), mutex.lock()).await;
    assert!(attempt.is_err(), "the guard must still be held while waiting on gate");

    gate.notify_one();
    let value = tokio::time::timeout(Duration::from_secs(1), worker)
        .await
        .expect("worker did not finish")
        .unwrap();
    assert_eq!(value, 2);
    assert_eq!(*mutex.lock().await, 2);
}

#[tokio::test(start_paused = true)]
async fn completes_after_notify() {
    let mutex = Arc::new(Mutex::new(40));
    let gate = Arc::new(Notify::new());
    // Store a permit before the task runs, so notified() is ready immediately.
    gate.notify_one();
    let worker = tokio::spawn(update_across_await(mutex.clone(), gate.clone()));
    let value = tokio::time::timeout(Duration::from_secs(1), worker)
        .await
        .expect("worker did not finish")
        .unwrap();
    assert_eq!(value, 42);
    assert_eq!(*mutex.lock().await, 42);
}

#[tokio::test(start_paused = true)]
async fn concurrent_updates_are_serialized() {
    let mutex = Arc::new(Mutex::new(0));
    let mut handles = Vec::new();
    for _ in 0..4 {
        let gate = Arc::new(Notify::new());
        gate.notify_one();
        handles.push(tokio::spawn(update_across_await(mutex.clone(), gate)));
    }
    let mut values = Vec::new();
    for handle in handles {
        values.push(tokio::time::timeout(Duration::from_secs(1), handle).await.unwrap().unwrap());
    }
    values.sort_unstable();
    assert_eq!(values, vec![2, 4, 6, 8]);
    assert_eq!(*mutex.lock().await, 8);
}
""",
        hints=[
            "guard를 변수에 담은 채 gate.notified().await를 호출하면 guard가 살아 있는 동안 다른 lock 시도가 막힌다. 같은 guard로 두 번 증가시켜야 한다.",
            "let mut guard = mutex.lock().await; *guard += 1; gate.notified().await; *guard += 1; *guard 반환. guard를 블록으로 감싸 미리 drop하지 않는다.",
            "1) guard 획득 2) *guard += 1 3) gate.notified().await 4) *guard += 1 5) *guard 반환.",
        ],
        learned="tokio::sync::Mutex는 guard를 await 너머로 유지할 수 있으며, 그동안 다른 태스크의 lock은 대기한다는 것을 timeout으로 확인했다.",
        why="guard가 gate.notified().await 동안 살아 있으므로 main의 lock().await는 guard가 drop될 때까지 완료되지 않는다. paused 런타임에서 10ms timeout이 먼저 만료되어 Err가 된다. gate.notify_one 이후 worker가 두 번째 증가를 수행하고 guard를 drop하면 값은 2가 된다.",
        compiler="tokio::sync::MutexGuard는 Send이므로 guard를 든 Future도 tokio::spawn할 수 있다. std::sync::MutexGuard였다면 이 코드는 Send 오류로 컴파일되지 않는다(Exercise 040 참고).",
        runtime="tokio::sync::Mutex는 대기자를 블로킹하지 않고 큐에 넣는다. guard가 await 중에도 유지되므로 다른 태스크는 같은 mutex에서 Pending 상태로 기다린다. 임계 영역이 길어지면 그만큼 동시성이 줄어든다.",
        mistakes=["정말 필요한 경우가 아닌데 tokio::sync::Mutex를 남용하는 경우", "guard를 await 너머로 들고 가면서 긴 I/O를 수행해 다른 태스크를 오래 막는 경우", "notify_waiters를 먼저 호출해 permit 없이 신호를 잃는 경우(테스트는 notify_one을 사용)"],
        real_world="연결별 상태를 보호하면서 그 상태에 대한 비동기 초기화/대기(예: 연결 핸드셰이크)가 필요할 때 tokio::sync::Mutex를 쓴다. 하지만 대부분은 lock 안에 await가 없도록 설계하는 편이 낫다.",
    ),
    ex(
        id="047", slug="sync_section_encapsulation", title="동기 함수로 임계 영역 캡슐화", difficulty="Intermediate", kind="Debugging", time_minutes=7,
        objective="std::sync::Mutex 보호 구간을 작은 동기 블록으로 캡슐화해 await 전에 guard를 확실히 해제한다.",
        theory="std::sync::Mutex를 async 코드에서 쓸 때는 lock을 잡은 채 await하지 않아야 한다. 가장 안전한 방법은 '필요한 대기(barrier.wait().await)를 먼저 끝내고, 그 다음 짧은 동기 블록 { lock, 갱신, 값 읽기 }을 실행하는 것'이다. 이렇게 하면 Future는 Send로 유지되고 잠금 시간도 최소화된다.",
        apis=["std::sync::Mutex", "tokio::sync::Barrier", "block scope for drop", "tokio::spawn"],
        requirements=["barrier.wait().await으로 모든 참가자가 도착할 때까지 기다리시오.", "그 후 counter를 잠그고 1 증가시킨 새 값을 반환하시오.", "MutexGuard를 await 너머로 유지하지 마시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["Barrier 대기 전에 lock을 잡지 않고, lock 블록이 await 없이 끝나는지 확인한다."],
        tests=["increments_after_all_arrive", "preserves_existing_value", "zero_workers"],
        stub="""
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    // Initial buggy version: holds the std MutexGuard across barrier.wait().await,
    // so the returned future is not Send and cannot be spawned.
    let mut guard = counter.lock().expect("mutex poisoned");
    barrier.wait().await;
    *guard += 1;
    *guard
}
""",
        solution=r"""
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    barrier.wait().await;
    let updated = {
        let mut guard = counter.lock().expect("mutex poisoned");
        *guard += 1;
        *guard
    };
    updated
}
""",
        wrong=r"""
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

pub async fn increment_after_barrier(counter: Arc<Mutex<u64>>, barrier: Arc<Barrier>) -> u64 {
    // Wrong: still holds the std MutexGuard across the barrier await.
    let mut guard = counter.lock().unwrap();
    barrier.wait().await;
    *guard += 1;
    *guard
}
""",
        test=r"""
use exercise::increment_after_barrier;
use std::sync::{Arc, Mutex};
use tokio::sync::Barrier;

#[tokio::test]
async fn increments_after_all_arrive() {
    let counter = Arc::new(Mutex::new(0u64));
    let barrier = Arc::new(Barrier::new(5));
    let handles: Vec<_> = (0..4)
        .map(|_| tokio::spawn(increment_after_barrier(counter.clone(), barrier.clone())))
        .collect();
    barrier.wait().await;
    let mut values = Vec::new();
    for handle in handles {
        values.push(handle.await.unwrap());
    }
    values.sort_unstable();
    assert_eq!(values, vec![1, 2, 3, 4]);
    assert_eq!(*counter.lock().unwrap(), 4);
}

#[tokio::test]
async fn preserves_existing_value() {
    let counter = Arc::new(Mutex::new(41u64));
    let barrier = Arc::new(Barrier::new(2));
    let handle = tokio::spawn(increment_after_barrier(counter.clone(), barrier.clone()));
    barrier.wait().await;
    assert_eq!(handle.await.unwrap(), 42);
    assert_eq!(*counter.lock().unwrap(), 42);
}

#[tokio::test]
async fn zero_workers() {
    let counter = Arc::new(Mutex::new(7u64));
    let barrier = Arc::new(Barrier::new(1));
    let value = increment_after_barrier(counter.clone(), barrier).await;
    assert_eq!(value, 8);
}
""",
        hints=[
            "std::sync::MutexGuard는 Send가 아니다. barrier.wait().await 전에 lock을 잡으면 Future가 !Send가 되어 tokio::spawn이 컴파일되지 않는다.",
            "barrier.wait().await을 먼저 끝내고, 그다음 { let mut guard = counter.lock()...; *guard += 1; *guard } 블록으로 갱신한다.",
            "1) barrier.wait().await 2) 블록 안에서 lock, +1, 새 값 복사 3) 블록이 끝나 guard drop 4) 새 값 반환.",
        ],
        learned="std::sync::Mutex를 async 코드에서 안전하게 쓰려면 lock 블록을 await 바깥에 두어야 하며, 이렇게 하면 Future가 Send로 유지되고 임계 영역도 짧아진다는 것을 익혔다.",
        why="barrier.wait().await이 끝난 뒤에만 lock을 잡으므로 guard가 await를 가로지르지 않는다. 각 태스크는 짧게 lock을 잡고 +1한 값을 복사한 뒤 guard를 drop한다. 그 값들이 1..4가 된다.",
        compiler="수정 전 코드는 guard가 barrier.wait().await를 가로질러 살아 있어 Future: !Send가 되고 tokio::spawn에서 오류가 난다. 블록으로 감싸면 guard의 수명이 await 앞에서 끝나 Future가 Send가 된다.",
        runtime="Barrier가 모든 태스크를 동시에 출발시킨 뒤 각 태스크가 짧게 lock을 잡는다. std Mutex는 짧은 임계 영역에서 경쟁할 때 효율적이다.",
        mistakes=["lock을 먼저 잡고 await하는 경우", "lock을 잡은 채로 복잡한 계산을 해 임계 영역을 길게 만드는 경우", "Barrier 참가자 수를 잘못 세어 deadlock을 만드는 경우"],
        real_world="공유 카운터/캐시를 async 핸들러에서 갱신할 때의 정석 패턴이다. 'await는 lock 바깥, lock 안은 동기 코드만'을 규칙으로 삼으면 Send 오류와 성능 문제를 동시에 줄일 수 있다.",
    ),
    ex(
        id="048", slug="tokio_mutex", title="tokio::sync::Mutex", difficulty="Intermediate", kind="Implementation", time_minutes=7,
        objective="tokio::sync::Mutex guard를 await 너머로 유지하며 한 라운드에 두 번 증가시키는 작업을 여러 태스크가 수행하게 한다.",
        theory="tokio::sync::Mutex는 guard를 await 너머로 들고 갈 수 있다. lock().await은 비동기로 대기하므로 다른 태스크가 실행될 수 있다. 여기서는 각 라운드마다 guard를 잡고 +1, yield_now().await, 다시 +1을 수행한다. guard가 yield를 가로질러 유지되므로 한 라운드의 두 증가는 다른 태스크와 섞이지 않는다.",
        apis=["tokio::sync::Mutex", "Mutex::lock().await", "tokio::task::yield_now"],
        requirements=["rounds번 반복하면서 매 라운드 mutex.lock().await으로 guard를 얻으시오.", "guard 안에서 값을 1 증가시키고 yield_now().await 한 뒤 다시 1 증가시키시오.", "마지막 라운드에서 guard가 가진 값을 반환하시오. rounds가 0이면 0을 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "std::sync::Mutex를 사용하지 마시오."],
        manual_review=["guard를 yield_now().await 너머로 유지했는지 확인한다. guard를 중간에 drop하면 두 증가 사이에 다른 태스크가 끼어들 수 있다."],
        tests=["single_task_rounds", "zero_rounds", "concurrent_tasks_serialize"],
        stub="""
use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    let mut last = 0;
    for _ in 0..rounds {
        let mut guard = mutex.lock().await;
        *guard += 1;
        tokio::task::yield_now().await;
        *guard += 1;
        last = *guard;
    }
    last
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    // Wrong: releases the guard before yield and only increments once per round.
    for _ in 0..rounds {
        let mut guard = mutex.lock().await;
        *guard += 1;
        drop(guard);
        tokio::task::yield_now().await;
    }
    let value = *mutex.lock().await;
    value
}
""",
        test=r"""
use exercise::tokio_mutex_increment;
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::Mutex;

#[tokio::test(start_paused = true)]
async fn single_task_rounds() {
    let mutex = Arc::new(Mutex::new(0u64));
    let value = tokio::time::timeout(
        Duration::from_secs(1),
        tokio_mutex_increment(mutex.clone(), 3),
    )
    .await
    .expect("timed out");
    assert_eq!(value, 6);
    assert_eq!(*mutex.lock().await, 6);
}

#[tokio::test(start_paused = true)]
async fn zero_rounds() {
    let mutex = Arc::new(Mutex::new(10u64));
    let value = tokio::time::timeout(
        Duration::from_secs(1),
        tokio_mutex_increment(mutex.clone(), 0),
    )
    .await
    .expect("timed out");
    assert_eq!(value, 0);
    assert_eq!(*mutex.lock().await, 10);
}

#[tokio::test(start_paused = true)]
async fn concurrent_tasks_serialize() {
    let mutex = Arc::new(Mutex::new(0u64));
    let mut handles = Vec::new();
    for _ in 0..4 {
        handles.push(tokio::spawn(tokio_mutex_increment(mutex.clone(), 5)));
    }
    let mut last_values = Vec::new();
    for handle in handles {
        let value = tokio::time::timeout(Duration::from_secs(1), handle)
            .await
            .expect("worker timed out")
            .unwrap();
        last_values.push(value);
    }
    assert_eq!(*mutex.lock().await, 40, "4 tasks * 5 rounds * 2 increments");
    last_values.sort_unstable();
    assert_eq!(last_values.len(), 4);
    assert!(last_values.iter().all(|v| *v >= 10 && *v <= 40 && *v % 2 == 0));
    assert_eq!(*last_values.last().unwrap(), 40);
}
""",
        hints=[
            "tokio::sync::Mutex의 lock()은 async 함수이므로 .await가 필요하다. guard를 yield_now().await 동안 그대로 들고 있어야 한 라운드의 두 증가가 원자적으로 보인다.",
            "for _ in 0..rounds { let mut guard = mutex.lock().await; *guard += 1; yield_now().await; *guard += 1; last = *guard; } 마지막 last를 반환한다.",
            "1) last = 0 2) rounds번 반복: lock().await → +1 → yield_now().await → +1 → last 갱신 3) last 반환.",
        ],
        learned="tokio::sync::Mutex는 guard를 await 너머로 유지할 수 있고, 그동안 다른 태스크는 lock().await에서 비동기로 대기한다는 것을 익혔다.",
        why="각 라운드에서 guard가 yield_now().await 동안 살아 있으므로 다른 태스크는 lock을 얻지 못한다. 라운드가 끝나면 guard가 drop되고 다음 태스크가 진입한다. 4개 태스크가 5라운드씩 두 번 증가하므로 최종 값은 정확히 40이다.",
        compiler="tokio::sync::MutexGuard는 Send이므로 guard를 든 Future를 tokio::spawn할 수 있다. std::sync::Mutex였다면 같은 코드가 Send 오류로 컴파일되지 않는다.",
        runtime="lock().await은 즉시 guard를 못 얻으면 Pending이 되어 다른 태스크가 실행될 기회를 준다. 공정성은 Tokio mutex가 FIFO 큐로 보장한다.",
        mistakes=["guard를 yield 전에 drop해 임계 영역을 쪼개는 경우", "증가를 한 번만 하고 두 번 했다고 착각하는 경우", "rounds == 0일 때 0이 아니라 현재 mutex 값을 반환하는 경우"],
        real_world="연결 상태를 비동기 초기화하면서 보호해야 하거나, 한 임계 영역 안에서 다른 async 호출을 해야 하는 드문 경우에 사용한다. 짧은 카운터 갱신에는 std Mutex나 Atomic이 더 적합하다.",
    ),
    ex(
        id="049", slug="rwlock_config_store", title="RwLock", difficulty="Intermediate", kind="Implementation", time_minutes=9,
        objective="tokio::sync::RwLock으로 동시 읽기가 가능한 ConfigStore를 구현하고, 두 읽기 태스크가 read guard를 동시에 유지함을 확인한다.",
        theory="RwLock은 여러 읽기 guard를 동시에 허용하고 쓰기 guard는 단독으로 허용한다. 설정 값처럼 읽기가 압도적으로 많은 데이터에 적합하다. len_synchronized는 read guard를 잡은 채 Barrier에서 기다린다. 두 읽기 태스크가 Barrier를 통과한다는 것은 두 read guard가 동시에 존재한다는 뜻이다. 만약 Mutex로 구현하면 두 번째 태스크가 lock을 얻지 못해 Barrier가 깨지고 timeout이 발생한다.",
        apis=["tokio::sync::RwLock", "RwLock::read", "RwLock::write", "tokio::sync::Barrier"],
        requirements=["ConfigStore::new로 빈 저장소를 만드시오.", "set은 key/value를 저장하고 기존 값을 덮어쓰시오.", "get은 key에 해당하는 값을 clone해 반환하시오.", "snapshot은 (key, value)를 key 오름차순으로 정렬해 반환하시오.", "len_synchronized는 read guard를 잡은 채 barrier.wait().await 한 뒤 저장소 길이를 반환하시오."],
        constraints=["함수 시그니처와 ConfigStore의 공개 API를 변경하지 마시오.", "내부 저장소는 tokio::sync::RwLock을 사용하시오."],
        manual_review=["tokio::sync::RwLock을 사용했는지 확인한다. len_synchronized의 동시성 테스트가 Mutex 구현을 timeout으로 걸러낸다."],
        tests=["set_get_and_overwrite", "snapshot_is_sorted", "concurrent_readers_share_lock", "empty_store"],
        stub="""
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, RwLock};

pub struct ConfigStore {
    inner: RwLock<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) {
        todo!()
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        todo!()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        todo!()
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        todo!()
    }
}
""",
        solution=r"""
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, RwLock};

pub struct ConfigStore {
    inner: RwLock<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner
            .write()
            .await
            .insert(key.to_string(), value.to_string());
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.read().await.get(key).cloned()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.read().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        let guard = self.inner.read().await;
        let len = guard.len();
        // Two readers can be here at the same time because both hold read guards.
        barrier.wait().await;
        len
    }
}
""",
        wrong=r"""
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, Mutex};

// Wrong: a Mutex makes the two "readers" exclusive, so len_synchronized deadlocks
// at the barrier (detected by the test timeout).
pub struct ConfigStore {
    inner: Mutex<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        Self {
            inner: Mutex::new(HashMap::new()),
        }
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner.lock().await.insert(key.to_string(), value.to_string());
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.lock().await.get(key).cloned()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.lock().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        let guard = self.inner.lock().await;
        let len = guard.len();
        barrier.wait().await;
        len
    }
}
""",
        test=r"""
use exercise::ConfigStore;
use std::sync::Arc;
use std::time::Duration;
use tokio::sync::Barrier;

#[tokio::test]
async fn set_get_and_overwrite() {
    let store = ConfigStore::new();
    assert_eq!(store.get("missing").await, None);
    store.set("mode", "paper").await;
    store.set("symbol", "SOL-PERP").await;
    assert_eq!(store.get("mode").await.as_deref(), Some("paper"));
    assert_eq!(store.get("symbol").await.as_deref(), Some("SOL-PERP"));
    store.set("mode", "live-sim").await;
    assert_eq!(store.get("mode").await.as_deref(), Some("live-sim"));
}

#[tokio::test]
async fn snapshot_is_sorted() {
    let store = ConfigStore::new();
    store.set("zeta", "3").await;
    store.set("alpha", "1").await;
    store.set("mu", "2").await;
    assert_eq!(
        store.snapshot().await,
        vec![
            ("alpha".to_string(), "1".to_string()),
            ("mu".to_string(), "2".to_string()),
            ("zeta".to_string(), "3".to_string()),
        ]
    );
}

#[tokio::test(start_paused = true)]
async fn concurrent_readers_share_lock() {
    let store = Arc::new(ConfigStore::new());
    store.set("a", "1").await;
    store.set("b", "2").await;
    let barrier = Arc::new(Barrier::new(2));
    let first = tokio::spawn({
        let store = store.clone();
        let barrier = barrier.clone();
        async move { store.len_synchronized(barrier).await }
    });
    let second = tokio::spawn({
        let store = store.clone();
        let barrier = barrier.clone();
        async move { store.len_synchronized(barrier).await }
    });
    let joined = tokio::time::timeout(Duration::from_secs(5), async {
        (first.await.unwrap(), second.await.unwrap())
    })
    .await
    .expect("readers could not hold the lock at the same time");
    assert_eq!(joined, (2, 2));
}

#[tokio::test]
async fn empty_store() {
    let store = ConfigStore::new();
    assert_eq!(store.snapshot().await, vec![]);
    assert_eq!(store.get("x").await, None);
}
""",
        hints=[
            "set은 write() guard로 HashMap에 insert하고, get/snapshot은 read() guard로 읽는다. len_synchronized는 read guard를 잡은 상태에서 barrier.wait().await를 호출해야 한다.",
            "let guard = self.inner.read().await; let len = guard.len(); barrier.wait().await; len. read guard를 잡고 있으므로 다른 읽기 태스크도 동시에 read guard를 얻어 barrier에 도달할 수 있다.",
            "1) new: RwLock::new(HashMap::new()) 2) set: write().await.insert 3) get: read().await.get().cloned() 4) snapshot: read guard에서 모아 정렬 5) len_synchronized: read guard → len → barrier.wait().await → len.",
        ],
        learned="RwLock은 동시 읽기를 허용하고 쓰기만 단독으로 허용하며, Barrier와 timeout을 조합하면 그 동시성을 결정적으로 검증할 수 있다는 것을 익혔다.",
        why="두 읽기 태스크가 각각 read guard를 얻어도 서로 배타적이지 않으므로 둘 다 barrier.wait()에 도달한다. Barrier가 풀리면 둘 다 len=2를 반환한다. Mutex였다면 두 번째 read가 lock을 기다리며 barrier에 도달하지 못해 timeout이 된다.",
        compiler="tokio::sync::RwLockReadGuard는 Send이므로 read guard를 든 Future를 spawn할 수 있다. snapshot은 guard를 오래 잡지 않도록 복사한 뒤 drop하고 정렬한다.",
        runtime="읽기 guard가 하나도 없을 때 write가 진행되고, write가 끝나야 새 read가 시작된다. 읽기가 많은 워크로드에서 읽기끼리 병렬로 진행될 수 있다.",
        mistakes=["read guard를 잡은 채로 오래 걸리는 작업을 해 writer를 굶기는 경우", "Mutex와 RwLock을 성능 차이만으로 선택하고 실제 접근 패턴을 보지 않는 경우", "snapshot에서 guard를 잡은 채 정렬/포맷팅까지 해 쓰기를 오래 막는 경우"],
        real_world="설정, 심볼 메타데이터, 라우팅 테이블처럼 읽기가 압도적으로 많고 가끔 갱신되는 데이터에 적합하다. writer가 드물지 않다면 샤딩이나 actor/메시지 패싱이 더 나을 수 있다.",
    ),
    ex(
        id="050", slug="lock_contention_sharding", title="Lock Contention과 Sharding", difficulty="Advanced", kind="Implementation", time_minutes=12,
        objective="키를 여러 shard의 Mutex<HashMap<u64, u64>>로 분산하는 ShardedCounter를 구현해 경합을 줄인다.",
        theory="하나의 Mutex<HashMap>에 모든 키를 몰아넣으면 서로 다른 키를 갱신하는 태스크도 같은 lock을 기다린다(lock contention). Sharding은 key % shard_count로 키 공간을 N개의 독립적인 Mutex로 나누어 서로 다른 shard의 갱신이 병렬로 진행되게 한다. 대신 total()처럼 전체를 읽는 연산은 모든 shard를 순회해야 한다.",
        apis=["Vec<Mutex<HashMap<u64, u64>>>", "HashMap::entry", "hash sharding"],
        requirements=["new(shards)는 shards개의 shard를 만들되, 0이면 1개로 처리하시오.", "add(key, delta)는 key가 속한 shard의 HashMap에서 해당 key 값을 delta만큼 증가시키시오.", "get(key)는 해당 shard에서 key 값을 반환하시오(없으면 0).", "total()은 모든 shard의 값 합을 반환하시오.", "shard_count()는 실제 shard 수를 반환하시오."],
        constraints=["함수 시그니처와 공개 메서드를 변경하지 마시오.", "add와 get은 같은 key -> 같은 shard 매핑을 사용해야 하시오."],
        tests=["new_with_zero_shards_uses_one", "routes_keys_to_shards", "zero_delta_and_missing_keys", "concurrent_adds_preserve_totals"],
        stub="""
pub struct ShardedCounter {
    _private: (),
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let _ = shards;
        todo!()
    }

    pub fn add(&self, key: u64, delta: u64) {
        let _ = (key, delta);
        todo!()
    }

    pub fn get(&self, key: u64) -> u64 {
        let _ = key;
        todo!()
    }

    pub fn total(&self) -> u64 {
        todo!()
    }

    pub fn shard_count(&self) -> usize {
        todo!()
    }
}
""",
        solution=r"""
use std::collections::HashMap;
use std::sync::Mutex;

pub struct ShardedCounter {
    shards: Vec<Mutex<HashMap<u64, u64>>>,
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let count = shards.max(1);
        let mut inner = Vec::with_capacity(count);
        for _ in 0..count {
            inner.push(Mutex::new(HashMap::new()));
        }
        Self { shards: inner }
    }

    fn shard(&self, key: u64) -> &Mutex<HashMap<u64, u64>> {
        let index = (key as usize) % self.shards.len();
        &self.shards[index]
    }

    pub fn add(&self, key: u64, delta: u64) {
        let mut map = self.shard(key).lock().expect("shard mutex poisoned");
        *map.entry(key).or_insert(0) += delta;
    }

    pub fn get(&self, key: u64) -> u64 {
        let map = self.shard(key).lock().expect("shard mutex poisoned");
        map.get(&key).copied().unwrap_or(0)
    }

    pub fn total(&self) -> u64 {
        let mut total = 0u64;
        for shard in &self.shards {
            let map = shard.lock().expect("shard mutex poisoned");
            total += map.values().sum::<u64>();
        }
        total
    }

    pub fn shard_count(&self) -> usize {
        self.shards.len()
    }
}
""",
        wrong=r"""
use std::collections::HashMap;
use std::sync::Mutex;

pub struct ShardedCounter {
    shards: Vec<Mutex<HashMap<u64, u64>>>,
}

impl ShardedCounter {
    pub fn new(shards: usize) -> Self {
        let count = shards.max(1);
        let mut inner = Vec::new();
        for _ in 0..count {
            inner.push(Mutex::new(HashMap::new()));
        }
        Self { shards: inner }
    }

    pub fn add(&self, key: u64, delta: u64) {
        // Wrong: always writes into shard 0, but get() reads from key % shard_count.
        let mut map = self.shards[0].lock().unwrap();
        *map.entry(key).or_insert(0) += delta;
    }

    pub fn get(&self, key: u64) -> u64 {
        let index = (key as usize) % self.shards.len();
        let map = self.shards[index].lock().unwrap();
        map.get(&key).copied().unwrap_or(0)
    }

    pub fn total(&self) -> u64 {
        let mut total = 0u64;
        for shard in &self.shards {
            let map = shard.lock().unwrap();
            total += map.values().sum::<u64>();
        }
        total
    }

    pub fn shard_count(&self) -> usize {
        self.shards.len()
    }
}
""",
        test=r"""
use exercise::ShardedCounter;
use std::sync::Arc;

#[test]
fn new_with_zero_shards_uses_one() {
    assert_eq!(ShardedCounter::new(0).shard_count(), 1);
    assert_eq!(ShardedCounter::new(1).shard_count(), 1);
    assert_eq!(ShardedCounter::new(7).shard_count(), 7);
}

#[test]
fn routes_keys_to_shards() {
    let counter = ShardedCounter::new(4);
    let mut expected_total = 0u64;
    for key in 0..20u64 {
        let delta = key + 1;
        counter.add(key, delta);
        assert_eq!(counter.get(key), delta, "key {key}");
        expected_total += delta;
    }
    assert_eq!(counter.total(), expected_total);
    assert_eq!(counter.get(999), 0);
}

#[test]
fn zero_delta_and_missing_keys() {
    let counter = ShardedCounter::new(3);
    counter.add(7, 0);
    assert_eq!(counter.get(7), 0);
    assert_eq!(counter.get(8), 0);
    assert_eq!(counter.total(), 0);
    counter.add(7, 5);
    counter.add(7, 6);
    assert_eq!(counter.get(7), 11);
    assert_eq!(counter.total(), 11);
}

#[tokio::test(flavor = "multi_thread", worker_threads = 2)]
async fn concurrent_adds_preserve_totals() {
    let counter = Arc::new(ShardedCounter::new(8));
    let mut handles = Vec::new();
    for worker in 0..4u64 {
        let counter = Arc::clone(&counter);
        handles.push(tokio::spawn(async move {
            for round in 0..50u64 {
                let key = worker * 100 + round;
                counter.add(key, 2);
                tokio::task::yield_now().await;
            }
        }));
    }
    for handle in handles {
        handle.await.unwrap();
    }
    assert_eq!(counter.total(), 4 * 50 * 2);
    for worker in 0..4u64 {
        for round in 0..50u64 {
            assert_eq!(counter.get(worker * 100 + round), 2);
        }
    }
}
""",
        hints=[
            "각 shard는 독립적인 Mutex<HashMap<u64, u64>>다. key를 shard 개수로 나눈 나머지로 shard를 고르면 add와 get이 같은 shard를 보게 된다.",
            "new에서는 shards.max(1)개의 Mutex<HashMap>을 만든다. add는 let index = key as usize % self.shards.len(); 로 shard를 고르고 entry(key).or_insert(0)에 delta를 더한다. total은 모든 shard의 values().sum()을 합산한다.",
            "1) shards: Vec<Mutex<HashMap<u64,u64>>> 2) new(count=max(1,shards)) 3) add/get: index=key%len 4) add는 entry+delta, get은 copied().unwrap_or(0) 5) total은 각 shard lock 후 합산.",
        ],
        learned="Sharding이 키 공간을 독립적인 lock 단위로 나누어 서로 다른 키의 갱신이 같은 lock을 기다리지 않게 만든다는 것을 익혔다.",
        why="add와 get이 동일한 key % shard_count 매핑을 사용하므로 각 키는 항상 같은 shard에서 읽고 쓴다. 서로 다른 shard의 연산은 서로 다른 Mutex를 잡으므로 병렬로 진행될 수 있고, total은 모든 shard를 순회해 합을 구한다.",
        compiler="ShardedCounter는 Vec<Mutex<HashMap<u64,u64>>>를 소유하며 Send+Sync다. Arc<ShardedCounter>로 여러 태스크에 공유해 tokio::spawn할 수 있다.",
        runtime="같은 shard에 속한 키끼리는 여전히 경합하지만 다른 shard끼리는 독립적이다. total()은 모든 shard를 순서대로 잠그므로 동시 갱신과 겹치면 일시적으로 일관성이 약할 수 있다(강한 스냅샷이 필요하면 모든 lock을 한 번에 잡아야 한다).",
        mistakes=["add와 get에서 서로 다른 shard 매핑을 사용하는 경우", "shards == 0일 때 0으로 나누어 panic하는 경우", "shard 수를 너무 크게 잡아 메모리와 total() 비용을 키우는 경우", "total()이 강한 스냅샷을 보장한다고 가정하는 경우"],
        real_world="고빈도 카운터, 주문 ID 풀, 심볼별 통계처럼 키별로 독립적인 상태를 고성능으로 갱신할 때 샤딩을 사용한다. DashMap 같은 라이브러리도 내부적으로 shard별 lock을 사용한다.",
    ),
    ex(
        id="051", slug="concurrent_kv_store", title="Concurrent Key-Value Store", difficulty="Advanced", kind="Mini Project", time_minutes=15,
        objective="tokio::sync::RwLock<HashMap> 기반 KV 저장소에 get/set/delete/snapshot과 원자적 compare_and_swap을 구현한다.",
        theory="compare_and_swap(expected, new_value)은 '현재 값이 expected와 같을 때만' new_value로 바꾸고 true를 반환한다. expected가 None이면 키가 없을 때만 삽입한다. 이 연산은 read와 write 사이에 다른 태스크가 끼어들면 안 되므로 하나의 write guard 안에서 비교와 쓰기를 모두 수행해야 한다. 이 원자성 덕분에 CAS 루프로 lock-free에 가까운 카운터 갱신을 만들 수 있다.",
        apis=["tokio::sync::RwLock", "RwLock::read", "RwLock::write", "compare-and-swap loop"],
        requirements=["new로 빈 저장소를 만드시오.", "get은 값을 clone해 Option<String>으로 반환하시오.", "set은 값을 저장/덮어쓰기하시오.", "delete는 키가 있었으면 true, 없었으면 false를 반환하시오.", "len은 저장된 키 수를 반환하시오.", "snapshot은 (key, value)를 key 오름차순으로 정렬해 반환하시오.", "compare_and_swap은 write guard 안에서 현재 값과 expected를 비교해 같을 때만 new_value를 저장하고 true를 반환하시오."],
        constraints=["함수 시그니처와 KvStore의 공개 API를 변경하지 마시오.", "compare_and_swap의 비교와 쓰기는 하나의 write guard 안에서 수행하시오."],
        manual_review=["compare_and_swap이 read guard와 write guard를 따로 잡지 않고 하나의 write guard로 원자적으로 수행되는지 확인한다."],
        tests=["basic_operations", "cas_semantics", "cas_counter_under_contention"],
        stub="""
use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct KvStore {
    inner: RwLock<HashMap<String, String>>,
}

impl KvStore {
    pub fn new() -> Self {
        todo!()
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        let _ = key;
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) {
        let _ = (key, value);
        todo!()
    }

    pub async fn delete(&self, key: &str) -> bool {
        let _ = key;
        todo!()
    }

    pub async fn len(&self) -> usize {
        todo!()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        todo!()
    }

    pub async fn compare_and_swap(
        &self,
        key: &str,
        expected: Option<&str>,
        new_value: &str,
    ) -> bool {
        let _ = (key, expected, new_value);
        todo!()
    }
}
""",
        solution=r"""
use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct KvStore {
    inner: RwLock<HashMap<String, String>>,
}

impl KvStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.read().await.get(key).cloned()
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner
            .write()
            .await
            .insert(key.to_string(), value.to_string());
    }

    pub async fn delete(&self, key: &str) -> bool {
        self.inner.write().await.remove(key).is_some()
    }

    pub async fn len(&self) -> usize {
        self.inner.read().await.len()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.read().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn compare_and_swap(
        &self,
        key: &str,
        expected: Option<&str>,
        new_value: &str,
    ) -> bool {
        // One write guard covers both the comparison and the write, so no other
        // task can change the value in between.
        let mut guard = self.inner.write().await;
        let current = guard.get(key).map(String::as_str);
        if current == expected {
            guard.insert(key.to_string(), new_value.to_string());
            true
        } else {
            false
        }
    }
}
""",
        wrong=r"""
use std::collections::HashMap;
use tokio::sync::RwLock;

pub struct KvStore {
    inner: RwLock<HashMap<String, String>>,
}

impl KvStore {
    pub fn new() -> Self {
        Self {
            inner: RwLock::new(HashMap::new()),
        }
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        self.inner.read().await.get(key).cloned()
    }

    pub async fn set(&self, key: &str, value: &str) {
        self.inner.write().await.insert(key.to_string(), value.to_string());
    }

    pub async fn delete(&self, key: &str) -> bool {
        self.inner.write().await.remove(key).is_some()
    }

    pub async fn len(&self) -> usize {
        self.inner.read().await.len()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        let guard = self.inner.read().await;
        let mut entries: Vec<(String, String)> = guard
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        entries.sort_by(|a, b| a.0.cmp(&b.0));
        entries
    }

    pub async fn compare_and_swap(
        &self,
        key: &str,
        expected: Option<&str>,
        new_value: &str,
    ) -> bool {
        // Wrong: overwrites whenever the key exists (or expected is None), ignoring the
        // actual current value, so stale CAS operations succeed and lose updates.
        let mut guard = self.inner.write().await;
        match expected {
            Some(_) => {
                if guard.contains_key(key) {
                    guard.insert(key.to_string(), new_value.to_string());
                    true
                } else {
                    false
                }
            }
            None => {
                guard.insert(key.to_string(), new_value.to_string());
                true
            }
        }
    }
}
""",
        test=r"""
use exercise::KvStore;
use std::sync::Arc;
use std::time::Duration;

#[tokio::test]
async fn basic_operations() {
    let store = KvStore::new();
    assert_eq!(store.len().await, 0);
    assert_eq!(store.get("a").await, None);
    store.set("b", "2").await;
    store.set("a", "1").await;
    assert_eq!(store.len().await, 2);
    assert_eq!(store.get("a").await.as_deref(), Some("1"));
    store.set("a", "10").await;
    assert_eq!(store.get("a").await.as_deref(), Some("10"));
    assert_eq!(
        store.snapshot().await,
        vec![("a".to_string(), "10".to_string()), ("b".to_string(), "2".to_string())]
    );
    assert!(store.delete("a").await);
    assert!(!store.delete("a").await);
    assert_eq!(store.len().await, 1);
    assert_eq!(store.get("a").await, None);
}

#[tokio::test]
async fn cas_semantics() {
    let store = KvStore::new();
    assert!(store.compare_and_swap("k", None, "a").await);
    assert_eq!(store.get("k").await.as_deref(), Some("a"));

    assert!(store.compare_and_swap("k", Some("a"), "b").await);
    assert_eq!(store.get("k").await.as_deref(), Some("b"));

    // Stale expected value must fail and leave the value untouched.
    assert!(!store.compare_and_swap("k", Some("a"), "c").await);
    assert_eq!(store.get("k").await.as_deref(), Some("b"));

    // expected None means "only if absent".
    assert!(!store.compare_and_swap("k", None, "c").await);
    assert_eq!(store.get("k").await.as_deref(), Some("b"));

    assert!(!store.compare_and_swap("missing", Some("x"), "y").await);
    assert_eq!(store.get("missing").await, None);

    assert!(store.delete("k").await);
    assert!(store.compare_and_swap("k", None, "fresh").await);
    assert_eq!(store.get("k").await.as_deref(), Some("fresh"));
}

#[tokio::test(start_paused = true)]
async fn cas_counter_under_contention() {
    let store = Arc::new(KvStore::new());
    store.set("counter", "0").await;
    let mut handles = Vec::new();
    for _ in 0..4 {
        let store = Arc::clone(&store);
        handles.push(tokio::spawn(async move {
            for _ in 0..25 {
                loop {
                    let current = store.get("counter").await.unwrap();
                    let next = (current.parse::<u32>().unwrap() + 1).to_string();
                    // Yield between read and CAS so other tasks can race with us.
                    tokio::task::yield_now().await;
                    if store.compare_and_swap("counter", Some(&current), &next).await {
                        break;
                    }
                }
            }
        }));
    }
    for handle in handles {
        tokio::time::timeout(Duration::from_secs(5), handle)
            .await
            .expect("CAS loop did not finish")
            .unwrap();
    }
    assert_eq!(store.get("counter").await.as_deref(), Some("100"));
}
""",
        hints=[
            "읽기 연산은 read guard, 쓰기 연산은 write guard를 사용한다. compare_and_swap은 비교와 쓰기가 하나의 write guard 안에서 끝나야 다른 태스크가 중간에 끼어들지 못한다.",
            "compare_and_swap에서 let mut guard = self.inner.write().await; let current = guard.get(key).map(String::as_str); if current == expected { guard.insert(...); true } else { false }. snapshot은 read guard에서 모아 key로 정렬한다.",
            "1) new: RwLock::new(HashMap::new()) 2) get: read().await.get().cloned() 3) set: write().await.insert 4) delete: write().await.remove().is_some() 5) len/snapshot은 read guard 6) CAS는 write guard 하나로 비교 후 insert.",
        ],
        learned="CAS를 하나의 write guard 안에서 원자적으로 수행해야 stale write가 사라지며, 그 위에 경쟁적인 카운터 갱신 루프를 만들 수 있다는 것을 익혔다.",
        why="비교와 쓰기가 같은 write guard 안에 있으므로 다른 태스크는 그 사이에 값을 바꿀 수 없다. CAS 루프는 실패하면 최신 값을 다시 읽어 재시도하므로 4개 태스크가 25번씩 증가해도 최종 값이 정확히 100이 된다.",
        compiler="RwLock write guard는 &mut HashMap을 제공하므로 insert와 remove가 가능하다. current == expected 비교에서 current는 Option<&str>, expected도 Option<&str>이라 수명 문제 없이 비교된다.",
        runtime="write guard는 한 번에 하나의 태스크만 얻는다. 읽기가 많은 get은 read guard로 동시에 처리된다. CAS 루프는 경합이 심하면 재시도가 늘어나지만 데이터 손실은 없다.",
        mistakes=["get 후 별도의 set으로 CAS를 흉내 내 경쟁 조건을 만드는 경우", "expected가 None일 때 '아무 키나 덮어쓰기'로 구현하는 경우", "snapshot을 정렬하지 않아 테스트/호출자가 순서에 의존하게 되는 경우"],
        real_world="인메모리 설정/캐시 저장소, 시퀀스 발급기, 락 없이 상태를 갱신하는 CAS 루프의 기초다. 더 큰 규모에서는 Chapter 08의 actor-style KV store나 전용 저장소(Redis 등)로 발전한다.",
    ),
]

from ._base import ex

CHAPTER = {
    "code": "10",
    "title": "Synchronization and Load Control",
    "dir": "10_synchronization_and_load_control",
    "summary": "Semaphore, 동시 실행 제한, Barrier, Notify, bounded worker pool, 과부하 오류 정책",
    "intro": """
비동기 시스템에서도 동시에 실행되는 작업 수와 대기하는 작업 수를 제한해야 한다. 제한이 없으면 느린 의존성 하나가 수천 개의 태스크와 메모리를 잡아먹는다. Tokio는 이를 위한 동기화 도구로 `Semaphore`, `Barrier`, `Notify`를 제공한다.

- `Semaphore`: permit 개수만큼 동시에 진행하게 한다. acquire().await로 permit을 얻고 drop으로 반납한다.
- `Barrier`: N개의 태스크가 모두 도착할 때까지 서로를 기다리게 한다.
- `Notify`: 상태를 저장하지 않고 태스크 하나/전체를 깨우는 가벼운 알림. `notify_one`은 permit을 저장하지만 `notify_waiters`는 저장하지 않는다.

이 챕터의 마지막 두 문제에서는 bounded queue와 worker pool을 만들고, 큐가 가득 찼을 때의 과부하 정책(대기 대신 즉시 거부)과 작업 타임아웃을 명시적으로 구현한다.
""",
    "goals": [
        "Semaphore의 permit 획득/반납으로 동시 실행 수를 제한한다.",
        "Semaphore가 없을 때와 있을 때의 최대 동시 실행 수와 가상 경과 시간을 비교한다.",
        "Barrier로 모든 워커가 도착한 뒤에만 다음 단계로 진행하게 한다.",
        "Notify의 permit 저장 의미와 notify_one/notify_waiters 차이를 이해한다.",
        "bounded job queue와 고정 worker pool을 구성하고, 큐 포화 시 Rejected 정책을 구현한다.",
    ],
    "notes": "Semaphore::acquire_owned()는 OwnedSemaphorePermit를 반환해 태스크로 move할 수 있다. permit은 drop될 때 자동으로 반납된다.",
    "docs": [
        ("tokio::sync::Semaphore", "https://docs.rs/tokio/latest/tokio/sync/struct.Semaphore.html"),
        ("tokio::sync::Barrier", "https://docs.rs/tokio/latest/tokio/sync/struct.Barrier.html"),
        ("tokio::sync::Notify", "https://docs.rs/tokio/latest/tokio/sync/struct.Notify.html"),
    ],
}

EXERCISES = [
    ex(
        id="076", slug="semaphore_basics", title="Semaphore", difficulty="Intermediate", kind="Implementation", time_minutes=5,
        objective="Semaphore의 permit을 직접 acquire/drop하며 용량 초과와 반납 후 재획득을 확인한다.",
        theory="Semaphore::new(n)은 permit n개를 가진 세마포어를 만든다. try_acquire()는 permit이 있으면 Ok(SemaphorePermit)를, 없으면 Err를 반환한다. permit을 drop하면 세마포어에 반납된다. 여기서는 용량 2로 두 permit을 잡고, 세 번째 획득이 실패하는지, 하나를 drop한 뒤 다시 성공하는지 확인한다.",
        apis=["tokio::sync::Semaphore", "Semaphore::new", "Semaphore::try_acquire", "SemaphorePermit drop"],
        requirements=["용량 2인 Semaphore를 만드시오.", "permit 두 개를 획득한 상태에서 세 번째 try_acquire가 성공하는지 기록하시오.", "permit 하나를 drop한 뒤 다시 try_acquire가 성공하는지 기록하시오.", "(세 번째 성공 여부, 반납 후 성공 여부)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["probe_reports_capacity", "third_acquire_fails_before_release", "permit_is_reusable_after_drop"],
        # (test names are defined below; this list is validated against the test source)
        stub="""
use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    todo!()
}
""",
        solution=r"""
use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    let semaphore = Semaphore::new(2);
    let first = semaphore.try_acquire().expect("first permit");
    let _second = semaphore.try_acquire().expect("second permit");
    let third_before_release = semaphore.try_acquire().is_ok();
    drop(first);
    let after_release = semaphore.try_acquire().is_ok();
    (third_before_release, after_release)
}
""",
        wrong=r"""
use tokio::sync::Semaphore;

pub async fn permit_probe() -> (bool, bool) {
    // Wrong: gives the semaphore three permits and expects the third acquire to succeed.
    let semaphore = Semaphore::new(3);
    let _first = semaphore.try_acquire().unwrap();
    let _second = semaphore.try_acquire().unwrap();
    let third_before_release = semaphore.try_acquire().is_ok();
    (third_before_release, true)
}
""",
        test=r"""
use exercise::permit_probe;

#[tokio::test]
async fn probe_reports_capacity() {
    assert_eq!(permit_probe().await, (false, true));
}

#[tokio::test]
async fn third_acquire_fails_before_release() {
    let (before, _) = permit_probe().await;
    assert!(!before, "a 2-permit semaphore must reject the third concurrent acquire");
}

#[tokio::test]
async fn permit_is_reusable_after_drop() {
    let (_, after) = permit_probe().await;
    assert!(after, "dropping one permit must make room for another acquire");
}
""",
        hints=[
            "Semaphore::new(2)로 permit 두 개를 만들고 try_acquire()를 세 번 호출해 보자. permit이 부족하면 Err가 온다.",
            "획득한 permit을 변수에 저장해야 drop 시점을 제어할 수 있다. let first = semaphore.try_acquire().unwrap(); 두 개를 잡은 뒤 세 번째 is_ok()를 기록하고, drop(first) 후 다시 try_acquire().is_ok()를 기록한다.",
            "1) sem = Semaphore::new(2) 2) p1, p2 획득 3) before = try_acquire().is_ok() 4) drop(p1) 5) after = try_acquire().is_ok() 6) (before, after).",
        ],
        learned="Semaphore가 정해진 수의 permit을 관리하고, permit을 drop하면 자동으로 반납되어 재획득이 가능하다는 것을 익혔다.",
        why="permit 두 개가 모두 사용 중일 때 세 번째 try_acquire는 permit이 없어 Err를 반환한다. first를 drop하면 permit이 하나 반납되어 다음 try_acquire가 Ok가 된다.",
        compiler="try_acquire()의 반환 타입은 Result<SemaphorePermit<'_>, TryAcquireError>다. permit 변수를 _로 버리면 즉시 drop되어 잠금이 풀리므로 변수에 담아 두어야 한다.",
        runtime="Semaphore는 permit 카운터를 원자적으로 관리한다. 경쟁이 있어도 permit 수를 초과해 동시에 진행하는 태스크는 없다.",
        mistakes=["permit을 변수에 저장하지 않고 `_`로 버려 즉시 반납되는 경우", "try_acquire의 Err를 panic으로 처리하는 경우", "acquire().await와 try_acquire()의 차이(대기 여부)를 혼동하는 경우"],
        real_world="외부 API/DB 연결의 동시 호출 수를 제한하거나, 메모리를 많이 쓰는 작업의 동시 실행 수를 제한할 때 Semaphore를 사용한다. try_acquire는 대기 없이 즉시 거부하는 정책에 적합하다.",
    ),
    ex(
        id="077", slug="limit_concurrency", title="동시 실행 개수 제한", difficulty="Intermediate", kind="Implementation", time_minutes=10,
        objective="Semaphore로 동시에 실행되는 작업 수를 제한하고, 최대 동시성과 가상 경과 시간이 limit에 맞게 변하는 것을 확인한다.",
        theory="각 작업은 시작 전에 Semaphore::acquire_owned().await로 permit을 얻는다. permit이 없으면 대기하므로 동시에 실행되는 작업 수는 limit을 넘지 못한다. 모두 같은 work_ms만큼 sleep하면 작업은 ceil(tasks/limit)개의 배치로 처리되어 경과 시간이 그만큼 늘어난다. AtomicUsize로 현재 실행 중인 수와 최댓값을 기록해 이를 관찰한다.",
        apis=["Semaphore::new", "Semaphore::acquire_owned", "OwnedSemaphorePermit", "AtomicUsize::fetch_max"],
        requirements=["limit이 0이면 1로 간주하시오.", "tasks가 0이면 (0, 0)을 반환하시오.", "각 태스크는 owned permit을 획득한 뒤 current를 1 증가시키고 최댓값을 갱신한 뒤 work_ms만큼 sleep하고 current를 1 감소시키시오.", "(관찰된 최대 동시 실행 수, 경과 가상 시간 ms)를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "Semaphore로 동시 실행 수를 제한하시오."],
        manual_review=["Semaphore::acquire_owned로 permit을 획득하고 sleep 동안 유지하는지 확인한다."],
        tests=["limits_active_workers", "elapsed_matches_batches", "fewer_tasks_than_limit", "zero_tasks"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Semaphore;
use tokio::time::{sleep, Duration, Instant};

pub async fn bounded_concurrency(tasks: usize, limit: usize, work_ms: u64) -> (usize, u64) {
    todo!()
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Semaphore;
use tokio::time::{sleep, Duration, Instant};

pub async fn bounded_concurrency(tasks: usize, limit: usize, work_ms: u64) -> (usize, u64) {
    if tasks == 0 {
        return (0, 0);
    }
    let limit = limit.max(1);
    let start = Instant::now();
    let semaphore = Arc::new(Semaphore::new(limit));
    let current = Arc::new(AtomicUsize::new(0));
    let max_seen = Arc::new(AtomicUsize::new(0));

    let mut handles = Vec::with_capacity(tasks);
    for _ in 0..tasks {
        let semaphore = Arc::clone(&semaphore);
        let current = Arc::clone(&current);
        let max_seen = Arc::clone(&max_seen);
        handles.push(tokio::spawn(async move {
            let permit = semaphore
                .acquire_owned()
                .await
                .expect("semaphore is never closed");
            let running = current.fetch_add(1, Ordering::SeqCst) + 1;
            max_seen.fetch_max(running, Ordering::SeqCst);
            sleep(Duration::from_millis(work_ms)).await;
            current.fetch_sub(1, Ordering::SeqCst);
            drop(permit);
        }));
    }
    for handle in handles {
        handle.await.expect("worker task panicked");
    }
    let max_active = max_seen.load(Ordering::SeqCst);
    (max_active, start.elapsed().as_millis() as u64)
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::time::{sleep, Duration, Instant};

pub async fn bounded_concurrency(tasks: usize, limit: usize, work_ms: u64) -> (usize, u64) {
    // Wrong: no semaphore, so all tasks run at the same time.
    let _ = limit;
    if tasks == 0 {
        return (0, 0);
    }
    let start = Instant::now();
    let current = Arc::new(AtomicUsize::new(0));
    let max_seen = Arc::new(AtomicUsize::new(0));
    let mut handles = Vec::new();
    for _ in 0..tasks {
        let current = Arc::clone(&current);
        let max_seen = Arc::clone(&max_seen);
        handles.push(tokio::spawn(async move {
            let running = current.fetch_add(1, Ordering::SeqCst) + 1;
            max_seen.fetch_max(running, Ordering::SeqCst);
            sleep(Duration::from_millis(work_ms)).await;
            current.fetch_sub(1, Ordering::SeqCst);
        }));
    }
    for handle in handles {
        handle.await.unwrap();
    }
    (max_seen.load(Ordering::SeqCst), start.elapsed().as_millis() as u64)
}
""",
        test=r"""
use exercise::bounded_concurrency;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn limits_active_workers() {
    let result = tokio::time::timeout(Duration::from_secs(5), bounded_concurrency(5, 2, 100))
        .await
        .expect("bounded_concurrency timed out");
    assert_eq!(result, (2, 300));
}

#[tokio::test(start_paused = true)]
async fn elapsed_matches_batches() {
    let result = tokio::time::timeout(Duration::from_secs(5), bounded_concurrency(4, 1, 50))
        .await
        .expect("bounded_concurrency timed out");
    assert_eq!(result, (1, 200));

    let result = tokio::time::timeout(Duration::from_secs(5), bounded_concurrency(7, 3, 20))
        .await
        .expect("bounded_concurrency timed out");
    assert_eq!(result, (3, 60));
}

#[tokio::test(start_paused = true)]
async fn fewer_tasks_than_limit() {
    let result = tokio::time::timeout(Duration::from_secs(5), bounded_concurrency(3, 5, 100))
        .await
        .expect("bounded_concurrency timed out");
    assert_eq!(result, (3, 100));
}

#[tokio::test(start_paused = true)]
async fn zero_tasks() {
    let result = tokio::time::timeout(Duration::from_secs(5), bounded_concurrency(0, 2, 100))
        .await
        .expect("bounded_concurrency timed out");
    assert_eq!(result, (0, 0));
}
""",
        hints=[
            "각 태스크가 sleep하기 전에 Semaphore::acquire_owned().await로 permit을 얻고, sleep이 끝난 뒤 permit을 drop하게 한다. permit을 얻지 못한 태스크는 자동으로 대기한다.",
            "current와 max_seen을 AtomicUsize로 두고, permit 획득 후 current를 +1, max_seen.fetch_max, sleep, current를 -1 한다. 시작 시각을 기록해 모든 태스크 join 후 elapsed를 반환한다.",
            "1) tasks==0 처리, limit=max(1) 2) Semaphore::new(limit), current/max_seen AtomicUsize 3) tasks번 spawn: acquire_owned → current+1/max 갱신 → sleep → current-1 → permit drop 4) join 5) (max_seen, elapsed) 반환.",
        ],
        learned="Semaphore permit을 작업 시작 전에 획득하고 끝까지 유지하면 동시에 실행되는 작업 수를 limit으로 제한할 수 있으며, 대기 작업은 배치로 처리된다는 것을 익혔다.",
        why="limit=2, tasks=5이면 먼저 두 태스크가 permit을 얻어 100ms sleep한다. 나머지는 acquire에서 Pending이다. 100ms에 두 permit이 반납되면 다음 두 태스크가 시작하고, 마지막 하나는 200ms에 시작해 300ms에 끝난다. 최대 동시 실행 수는 2, 경과 시간은 300ms다.",
        compiler="acquire_owned()는 OwnedSemaphorePermit를 반환하므로 'static 태스크 안에서 안전하게 들고 있을 수 있다. Arc<Semaphore>를 clone해 각 태스크에 넘긴다.",
        runtime="permit이 없으면 acquire_owned().await가 Pending이 되어 다른 태스크가 실행될 수 있다. permit이 반납되면 대기 중인 태스크가 깨어난다. sleep은 가상 시간으로 자동 진행된다.",
        mistakes=["permit을 sleep 전에 drop해 제한이 풀리는 경우", "Semaphore를 clone하지 않고 move해 컴파일 오류를 내는 경우", "limit=0으로 Semaphore를 만들면 아무 작업도 시작되지 않는다는 점을 처리하지 않는 경우"],
        real_world="외부 거래소 API rate limit, DB 커넥션 풀, 동시 다운로드 수 제한, 백그라운드 작업 동시성 제어에 사용한다. 큐잉 정책(무한 대기 vs 즉시 거부)은 다음 문제들에서 다룬다.",
    ),
    ex(
        id="078", slug="barrier", title="Barrier", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=8,
        objective="Barrier를 사용해 서로 다른 지연으로 도착하는 워커들이 모두 모인 뒤에만 카운터를 읽게 한다.",
        theory="Barrier::new(n)은 n개의 wait() 호출이 모일 때까지 모든 참가자를 대기시킨다. 마지막 참가자가 도착하면 모두 깨어난다. 여기서는 i번째 워커가 (i+1)*10ms 후 arrived를 1 증가시키고 barrier.wait().await한 뒤 arrived를 읽는다. Barrier가 없으면 먼저 도착한 워커가 아직 도착하지 않은 워커를 세지 못한 값을 읽게 된다.",
        apis=["tokio::sync::Barrier", "Barrier::wait", "AtomicUsize", "tokio::time::sleep"],
        requirements=["workers가 0이면 빈 Vec을 반환하시오.", "Barrier::new(workers)를 만드시오.", "i번째 워커(i=0..workers)는 (i+1)*10ms sleep 후 arrived를 1 증가시키고 barrier.wait().await 한 뒤 arrived 값을 반환하시오.", "각 워커의 반환값을 모아 Vec으로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        manual_review=["Barrier::wait().await를 arrived 증가 이후, arrived 읽기 이전에 두었는지 확인한다."],
        tests=["all_workers_see_total", "single_worker", "zero_workers", "many_workers"],
        stub="""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Barrier;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    todo!()
}
""",
        solution=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Barrier;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    if workers == 0 {
        return Vec::new();
    }
    let arrived = Arc::new(AtomicUsize::new(0));
    let barrier = Arc::new(Barrier::new(workers));
    let mut handles = Vec::with_capacity(workers);

    for index in 0..workers {
        let arrived = Arc::clone(&arrived);
        let barrier = Arc::clone(&barrier);
        let delay = (index as u64 + 1) * 10;
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            arrived.fetch_add(1, Ordering::SeqCst);
            barrier.wait().await;
            arrived.load(Ordering::SeqCst)
        }));
    }

    let mut results = Vec::with_capacity(workers);
    for handle in handles {
        results.push(handle.await.expect("worker task panicked"));
    }
    results
}
""",
        wrong=r"""
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    // Wrong: yields instead of waiting at a Barrier, so early workers read a partial count.
    if workers == 0 {
        return Vec::new();
    }
    let arrived = Arc::new(AtomicUsize::new(0));
    let mut handles = Vec::with_capacity(workers);
    for index in 0..workers {
        let arrived = Arc::clone(&arrived);
        let delay = (index as u64 + 1) * 10;
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(delay)).await;
            arrived.fetch_add(1, Ordering::SeqCst);
            tokio::task::yield_now().await;
            arrived.load(Ordering::SeqCst)
        }));
    }
    let mut results = Vec::new();
    for handle in handles {
        results.push(handle.await.unwrap());
    }
    results
}
""",
        test=r"""
use exercise::synchronized_arrivals;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn all_workers_see_total() {
    let result = tokio::time::timeout(Duration::from_secs(5), synchronized_arrivals(4))
        .await
        .expect("synchronized_arrivals timed out");
    assert_eq!(result, vec![4, 4, 4, 4]);
}

#[tokio::test(start_paused = true)]
async fn single_worker() {
    let result = tokio::time::timeout(Duration::from_secs(5), synchronized_arrivals(1))
        .await
        .expect("synchronized_arrivals timed out");
    assert_eq!(result, vec![1]);
}

#[tokio::test(start_paused = true)]
async fn zero_workers() {
    let result = tokio::time::timeout(Duration::from_secs(5), synchronized_arrivals(0))
        .await
        .expect("synchronized_arrivals timed out");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn many_workers() {
    let result = tokio::time::timeout(Duration::from_secs(5), synchronized_arrivals(12))
        .await
        .expect("synchronized_arrivals timed out");
    assert_eq!(result, vec![12; 12]);
}
""",
        hints=[
            "각 워커가 도착 카운터를 증가시킨 뒤 Barrier::wait().await로 다른 워커들을 기다리게 한다. Barrier가 풀린 뒤 읽으면 모두가 도착한 값을 본다.",
            "let barrier = Arc::new(Barrier::new(workers)); 각 태스크에 arrived와 barrier의 Arc clone을 넘긴다. sleep(delay).await → arrived.fetch_add(1) → barrier.wait().await → arrived.load().",
            "1) workers==0이면 vec![] 2) arrived=0, barrier=Barrier::new(workers) 3) index마다 delay=(index+1)*10 spawn 4) join 결과 Vec 반환.",
        ],
        learned="Barrier가 서로 다른 속도로 도착하는 태스크들을 동기화해 모든 참가자가 같은 시점의 상태를 관찰하게 한다는 것을 익혔다.",
        why="가장 늦은 워커가 40ms에 도착해 arrived=4가 되고 barrier.wait()에 도착하는 순간 Barrier가 열린다. 그 전까지 먼저 도착한 워커들은 barrier.wait()에서 Pending으로 기다렸으므로 모두 arrived=4를 읽는다. yield만 사용하면 10ms에 깨어난 워커가 arrived=1을 읽고 완료해 버린다.",
        compiler="Barrier<'_>는 Arc로 공유해 태스크에 넘긴다. wait()는 BarrierWait Future를 반환하며 .await로 모든 참가자가 모일 때까지 기다린다.",
        runtime="Barrier는 내부 카운터를 사용해 마지막 참가자가 도착하면 대기 중인 모든 태스크의 waker를 깨운다. Barrier는 재사용 가능하지만 여기서는 한 번만 사용한다.",
        mistakes=["Barrier 참가자 수를 잘못 세어 deadlock에 빠지는 경우", "Barrier 대신 yield_now만 사용해 동기화를 기대하는 경우", "Barrier가 상태를 저장한다고 생각하는 경우(Barrier는 도착 동기화만 한다)"],
        real_world="여러 서비스의 초기화가 모두 끝난 뒤 트래픽을 받기 시작하거나, 병렬 계산의 단계 사이를 동기화하거나, 테스트에서 여러 태스크를 같은 지점에서 출발시킬 때 사용한다.",
    ),
    ex(
        id="079", slug="notify_permit", title="Notify", difficulty="Intermediate", kind="Behavioral Experiment", time_minutes=6,
        objective="notify_one이 대기자가 없을 때도 permit을 저장해 이후 notified().await가 즉시 완료된다는 것을 확인한다.",
        theory="Notify::notify_one()은 현재 대기 중인 태스크를 하나 깨우고, 대기자가 없으면 permit를 하나 저장한다. 나중에 notified().await를 호출하면 저장된 permit를 소비해 즉시 완료된다. 반면 notify_waiters()는 현재 등록된 대기자만 깨우고 permit를 저장하지 않으므로, 대기자가 없을 때 호출하면 신호가 사라진다.",
        apis=["tokio::sync::Notify", "Notify::notified", "Notify::notify_one", "Notify::notify_waiters", "tokio::time::timeout"],
        requirements=["Notify를 만드시오.", "waiter를 기다리기 전에 notify_one()을 호출하시오.", "notified().await가 10ms timeout 안에 완료되면 true, timeout이면 false를 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오."],
        tests=["stored_permit_is_not_lost", "waiter_completes_without_waiting", "repeatable"],
        stub="""
use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    todo!()
}
""",
        solution=r"""
use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    let notify = Notify::new();
    // No waiter yet: notify_one stores one permit.
    notify.notify_one();
    let waiter = async {
        notify.notified().await;
        true
    };
    timeout(Duration::from_millis(10), waiter).await.unwrap_or(false)
}
""",
        wrong=r"""
use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    // Wrong: notify_waiters does not store a permit when nobody is waiting.
    let notify = Notify::new();
    notify.notify_waiters();
    let waiter = async {
        notify.notified().await;
        true
    };
    timeout(Duration::from_millis(10), waiter).await.unwrap_or(false)
}
""",
        test=r"""
use exercise::notify_before_wait;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn stored_permit_is_not_lost() {
    let result = tokio::time::timeout(Duration::from_secs(5), notify_before_wait())
        .await
        .expect("outer timeout");
    assert!(result, "notify_one before notified() must store a permit");
}

#[tokio::test(start_paused = true)]
async fn waiter_completes_without_waiting() {
    let start = tokio::time::Instant::now();
    let result = notify_before_wait().await;
    assert!(result);
    assert_eq!(start.elapsed().as_millis(), 0, "stored permit should complete immediately");
}

#[tokio::test(start_paused = true)]
async fn repeatable() {
    for _ in 0..3 {
        assert!(notify_before_wait().await);
    }
}
""",
        hints=[
            "notify_one은 대기자가 없으면 permit를 하나 저장한다. 이후 notified().await는 그 permit를 소비해 즉시 완료된다.",
            "let notify = Notify::new(); notify.notify_one(); let waiter = async { notify.notified().await; true }; timeout(Duration::from_millis(10), waiter).await.unwrap_or(false)",
            "1) Notify 생성 2) notify_one() 3) notified().await 뒤 true를 반환하는 async 블록 4) 10ms timeout으로 감싸 unwrap_or(false).",
        ],
        learned="Notify::notify_one은 대기자가 없을 때도 permit를 저장하지만 notify_waiters는 저장하지 않는다는 차이를 실험으로 확인했다.",
        why="notify_one은 permit를 세마포어 카운터처럼 저장한다. 이후 notified() Future가 poll될 때 permit를 소비해 즉시 Ready가 된다. notify_waiters는 현재 등록된 waiter만 깨우고 permit를 남기지 않아, 아무도 없을 때 호출하면 waiter는 timeout까지 기다리게 된다.",
        compiler="notified()는 NotifyWait Future를 반환하며 .await로 완료를 기다린다. waiter async 블록은 bool을 반환하고 timeout의 Output은 Result<bool, Elapsed>다.",
        runtime="notify_one은 permit 카운터를 최대 1까지 증가시키고 대기자가 있으면 그중 하나를 깨운다. 여러 번 호출해도 저장되는 permit는 최대 1개다. notify_waiters는 대기자만 깨운다.",
        mistakes=["notify_waiters를 먼저 호출해 permit를 잃는 경우", "notify_one을 여러 번 호출하면 permit가 여러 개 저장된다고 생각하는 경우(최대 1개)", "notified() Future를 만들기만 하고 await하지 않는 경우"],
        real_world="notify_one은 작업 큐에 새 항목이 생겼음을 워커 하나에게 알리는 데 적합하다. notify_waiters는 설정 리로드처럼 현재 대기 중인 모든 태스크를 깨우되, 과거 신호를 저장할 필요가 없을 때 사용한다.",
    ),
    ex(
        id="080", slug="bounded_worker_pool", title="Bounded Worker Pool", difficulty="Advanced", kind="Mini Project", time_minutes=15,
        objective="bounded job queue와 고정 worker pool을 구성해 모든 작업을 입력 순서대로 처리한다.",
        theory="Worker pool은 job queue에서 작업을 꺼내 처리하는 고정 개수의 워커 태스크다. Receiver는 Clone이 아니므로 Arc<tokio::sync::Mutex<Receiver>>로 공유하거나 별도 dispatcher를 둔다. 여기서는 각 워커가 lock을 잡고 job을 하나 recv한 뒤 lock을 풀고 처리한다. main은 job channel이 가득 차면 send().await로 기다리며(backpressure), 결과는 별도 채널로 모은다. 결과 완료 순서는 워커 스케줄링에 따라 달라지므로 작업 index로 정렬해 입력 순서를 복원한다.",
        apis=["mpsc::channel(capacity)", "Arc<tokio::sync::Mutex<Receiver>>", "mpsc::unbounded_channel (results)", "worker pool", "sort_by_key"],
        requirements=["workers가 0이면 1로, capacity가 0이면 1로 간주하시오.", "capacity인 job 채널과 결과 채널을 만드시오.", "workers개의 워커 태스크가 job을 받아 v*3을 계산해 결과 채널로 (index, 결과)를 보내게 하시오.", "main은 jobs를 index와 함께 모두 전송한 뒤 Sender를 drop하고, 모든 워커가 끝날 때까지 기다리시오.", "결과를 index 순서로 정렬해 값만 Vec<u64>로 반환하시오."],
        constraints=["함수 시그니처를 변경하지 마시오.", "job 채널은 capacity로 제한된 mpsc::channel을 사용하시오."],
        manual_review=["워커들이 같은 Receiver를 공유하며 각자 job을 받아 처리하고, 모든 워커 완료 후 결과를 index로 정렬하는지 확인한다."],
        tests=["processes_all_jobs_in_order", "empty_jobs", "works_with_capacity_one", "zero_workers_uses_one"],
        stub="""
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn run_pool(jobs: Vec<u64>, workers: usize, capacity: usize) -> Vec<u64> {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn run_pool(jobs: Vec<u64>, workers: usize, capacity: usize) -> Vec<u64> {
    let workers = workers.max(1);
    let capacity = capacity.max(1);

    let (job_tx, job_rx) = mpsc::channel::<(usize, u64)>(capacity);
    let shared_job_rx = Arc::new(tokio::sync::Mutex::new(job_rx));
    let (result_tx, mut result_rx) = mpsc::unbounded_channel::<(usize, u64)>();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_job_rx = Arc::clone(&shared_job_rx);
        let result_tx = result_tx.clone();
        handles.push(tokio::spawn(async move {
            loop {
                // Hold the receiver lock only while receiving, not while processing.
                let job = {
                    let mut rx = shared_job_rx.lock().await;
                    rx.recv().await
                };
                let Some((index, value)) = job else {
                    break;
                };
                let output = value * 3;
                if result_tx.send((index, output)).is_err() {
                    break;
                }
            }
        }));
    }
    drop(result_tx);

    for (index, job) in jobs.into_iter().enumerate() {
        if job_tx.send((index, job)).await.is_err() {
            break;
        }
    }
    drop(job_tx);

    for handle in handles {
        handle.await.expect("worker task panicked");
    }

    let mut outputs = Vec::new();
    while let Ok(pair) = result_rx.try_recv() {
        outputs.push(pair);
    }
    outputs.sort_by_key(|(index, _)| *index);
    outputs.into_iter().map(|(_, value)| value).collect()
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn run_pool(jobs: Vec<u64>, workers: usize, capacity: usize) -> Vec<u64> {
    let workers = workers.max(1);
    let capacity = capacity.max(1);
    let (job_tx, job_rx) = mpsc::channel::<(usize, u64)>(capacity);
    let shared_job_rx = Arc::new(tokio::sync::Mutex::new(job_rx));
    let (result_tx, mut result_rx) = mpsc::unbounded_channel::<(usize, u64)>();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_job_rx = Arc::clone(&shared_job_rx);
        let result_tx = result_tx.clone();
        handles.push(tokio::spawn(async move {
            // Wrong: each worker processes at most one job and exits.
            let job = {
                let mut rx = shared_job_rx.lock().await;
                rx.recv().await
            };
            if let Some((index, value)) = job {
                let _ = result_tx.send((index, value * 3));
            }
        }));
    }
    drop(result_tx);

    for (index, job) in jobs.into_iter().enumerate() {
        if job_tx.send((index, job)).await.is_err() {
            break;
        }
    }
    drop(job_tx);
    for handle in handles {
        handle.await.unwrap();
    }
    let mut outputs = Vec::new();
    while let Ok(pair) = result_rx.try_recv() {
        outputs.push(pair);
    }
    outputs.sort_by_key(|(index, _)| *index);
    outputs.into_iter().map(|(_, value)| value).collect()
}
""",
        test=r"""
use exercise::run_pool;
use std::time::Duration;

#[tokio::test(start_paused = true)]
async fn processes_all_jobs_in_order() {
    let result = tokio::time::timeout(Duration::from_secs(5), run_pool(vec![1, 2, 3, 4, 5, 6, 7, 8], 3, 2))
        .await
        .expect("run_pool timed out");
    assert_eq!(result, vec![3, 6, 9, 12, 15, 18, 21, 24]);
}

#[tokio::test(start_paused = true)]
async fn empty_jobs() {
    let result = tokio::time::timeout(Duration::from_secs(5), run_pool(vec![], 3, 2))
        .await
        .expect("run_pool timed out");
    assert!(result.is_empty());
}

#[tokio::test(start_paused = true)]
async fn works_with_capacity_one() {
    let jobs: Vec<u64> = (0..20).collect();
    let result = tokio::time::timeout(Duration::from_secs(5), run_pool(jobs, 4, 1))
        .await
        .expect("run_pool timed out");
    let expected: Vec<u64> = (0..20).map(|v| v * 3).collect();
    assert_eq!(result, expected);
}

#[tokio::test(start_paused = true)]
async fn zero_workers_uses_one() {
    let result = tokio::time::timeout(Duration::from_secs(5), run_pool(vec![1, 2, 3], 0, 2))
        .await
        .expect("run_pool timed out");
    assert_eq!(result, vec![3, 6, 9]);
}
""",
        hints=[
            "Receiver는 Clone이 아니므로 Arc<tokio::sync::Mutex<Receiver>>로 감싸 워커들이 공유한다. 각 워커는 lock을 잡고 recv().await한 뒤 lock을 풀고 계산한다.",
            "결과는 별도 unbounded_channel로 (index, value*3)을 보낸다. main은 job_tx로 jobs를 모두 보내고 drop한 뒤 워커들을 await하고, 결과를 index로 정렬한다. 워커 루프는 recv가 None을 반환할 때까지 반복해야 한다.",
            "1) job channel(cap), shared rx Arc<Mutex>, result channel 2) workers번 spawn: loop { lock → recv → unlock; None이면 break; result.send((idx, v*3)) } 3) jobs index와 함께 send 후 drop(job_tx) 4) 워커 await 5) 결과 수집 → index 정렬 → 값만 반환.",
        ],
        learned="bounded job queue + 공유 Receiver + 고정 워커 + 결과 index 정렬로 backpressure와 결정적 출력을 함께 갖는 worker pool을 구현했다.",
        why="워커들은 lock을 잡고 job을 하나씩 꺼내며, main은 capacity가 가득 차면 send에서 기다린다. 모든 job이 처리되고 job_tx가 drop되면 워커들의 recv가 None을 받아 루프를 끝낸다. 완료 순서는 워커 스케줄링에 따라 달라질 수 있지만 index로 정렬하므로 출력은 입력 순서와 같다.",
        compiler="shared_job_rx는 Arc<tokio::sync::Mutex<Receiver<...>>>이므로 여러 태스크가 공유할 수 있다. std::sync::Mutex를 쓰면 recv().await 동안 guard를 들고 있어 Future가 Send가 아니게 된다.",
        runtime="워커가 recv에서 기다리는 동안 lock을 잡고 있으므로 다른 워커는 lock에서 기다린다. 작업 처리 중에는 lock을 놓아 다른 워커가 다음 job을 꺼낼 수 있다. capacity=1이어도 main과 워커가 번갈아 진행해 deadlock이 없다.",
        mistakes=["워커 루프에서 None을 받은 뒤 break하지 않아 무한 루프를 도는 경우", "lock을 잡은 채로 작업 계산을 해 직렬화되는 경우", "결과를 index로 정렬하지 않아 완료 순서에 의존하는 경우", "job_tx를 drop하지 않아 워커가 끝나지 않는 경우"],
        real_world="주문 처리 워커, 이메일 발송 워커, 이미지 변환 풀 등에서 사용하는 기본 구조다. 더 높은 처리량이 필요하면 크로스빔 채널이나 work-stealing 큐를 사용하지만, 이 패턴은 Tokio 표준 라이브러리만으로 충분히 견고하다.",
    ),
    ex(
        id="081", slug="overload_policy", title="과부하 처리 및 오류 정책", difficulty="Advanced", kind="Mini Project", time_minutes=18,
        objective="bounded queue가 가득 차면 즉시 Rejected로 거부하고, 작업 타임아웃(TimedOut)과 실패(Failed)를 구분하는 과부하 정책을 구현한다.",
        theory="과부하는 반드시 정책으로 다뤄야 한다. 여기서는 (1) 큐에 빈자리가 없으면 try_send로 즉시 Rejected, (2) 워커가 작업을 처리하는 시간이 limit_ms를 넘으면 TimedOut, (3) 시간 안에 끝났지만 fail 플래그가 true이면 Failed, (4) 그 외에는 Completed(id*10)으로 정의한다. 결과가 완료 순서와 무관하게 결정적이도록 id로 정렬한다. 큐가 가득 찬 상태에서 대기(send().await)를 택하면 지연이 무한정 늘어나므로, 여기서는 빠른 거부(fail-fast) 정책을 선택한다.",
        apis=["Sender::try_send", "TrySendError::Full", "tokio::time::timeout", "worker pool", "error policy"],
        requirements=["workers와 capacity가 0이면 1로 간주하시오.", "워커는 Arc<tokio::sync::Mutex<Receiver>>에서 JobSpec을 받아 작업 시간 work_ms를 timeout(limit_ms)로 감싸 실행하시오.", "work_ms가 limit_ms를 초과하면 TimedOut, 제한 안에 끝나고 fail이면 Failed, 아니면 Completed(id as u64 * 10)을 결과로 보내시오.", "main은 job_tx.try_send로 제출하되 Full이면 그 JobSpec의 id로 Rejected 보고서를 만드시오.", "모든 보고서를 id 오름차순으로 정렬해 반환하시오."],
        constraints=["함수 시그니처와 JobSpec/JobOutcome/JobReport 타입을 변경하지 마시오.", "제출 단계에서 send().await로 무한 대기하지 마시오."],
        manual_review=["main이 try_send로 제출하고 Full을 Rejected로 변환하는지, 워커가 timeout으로 TimedOut을 판정하는지 확인한다."],
        tests=["rejects_when_queue_is_full", "times_out_slow_jobs", "reports_failed_jobs", "handles_empty_jobs"],
        stub="""
use std::sync::Arc;
use tokio::sync::mpsc;
use tokio::time::{sleep, timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobSpec {
    pub id: usize,
    pub work_ms: u64,
    pub fail: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum JobOutcome {
    Completed(u64),
    TimedOut,
    Failed,
    Rejected,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobReport {
    pub id: usize,
    pub outcome: JobOutcome,
}

pub async fn submit_jobs(
    jobs: Vec<JobSpec>,
    workers: usize,
    capacity: usize,
    limit_ms: u64,
) -> Vec<JobReport> {
    todo!()
}
""",
        solution=r"""
use std::sync::Arc;
use tokio::sync::mpsc;
use tokio::time::{sleep, timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobSpec {
    pub id: usize,
    pub work_ms: u64,
    pub fail: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum JobOutcome {
    Completed(u64),
    TimedOut,
    Failed,
    Rejected,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobReport {
    pub id: usize,
    pub outcome: JobOutcome,
}

pub async fn submit_jobs(
    jobs: Vec<JobSpec>,
    workers: usize,
    capacity: usize,
    limit_ms: u64,
) -> Vec<JobReport> {
    let workers = workers.max(1);
    let capacity = capacity.max(1);

    let (job_tx, job_rx) = mpsc::channel::<JobSpec>(capacity);
    let shared_job_rx = Arc::new(tokio::sync::Mutex::new(job_rx));
    let (report_tx, mut report_rx) = mpsc::unbounded_channel::<JobReport>();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_job_rx = Arc::clone(&shared_job_rx);
        let report_tx = report_tx.clone();
        handles.push(tokio::spawn(async move {
            loop {
                let job = {
                    let mut rx = shared_job_rx.lock().await;
                    rx.recv().await
                };
                let Some(job) = job else {
                    break;
                };

                let work = async {
                    sleep(Duration::from_millis(job.work_ms)).await;
                    if job.fail {
                        JobOutcome::Failed
                    } else {
                        JobOutcome::Completed(job.id as u64 * 10)
                    }
                };
                let outcome = match timeout(Duration::from_millis(limit_ms), work).await {
                    Ok(outcome) => outcome,
                    Err(_elapsed) => JobOutcome::TimedOut,
                };
                if report_tx.send(JobReport { id: job.id, outcome }).is_err() {
                    break;
                }
            }
        }));
    }
    drop(report_tx);

    let mut reports = Vec::new();
    for job in jobs {
        match job_tx.try_send(job) {
            Ok(()) => {}
            Err(mpsc::error::TrySendError::Full(job)) => reports.push(JobReport {
                id: job.id,
                outcome: JobOutcome::Rejected,
            }),
            Err(mpsc::error::TrySendError::Closed(job)) => reports.push(JobReport {
                id: job.id,
                outcome: JobOutcome::Rejected,
            }),
        }
    }
    drop(job_tx);

    for handle in handles {
        handle.await.expect("worker task panicked");
    }
    while let Ok(report) = report_rx.try_recv() {
        reports.push(report);
    }
    reports.sort_by_key(|report| report.id);
    reports
}
""",
        wrong=r"""
use std::sync::Arc;
use tokio::sync::mpsc;
use tokio::time::{sleep, timeout, Duration};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobSpec {
    pub id: usize,
    pub work_ms: u64,
    pub fail: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum JobOutcome {
    Completed(u64),
    TimedOut,
    Failed,
    Rejected,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct JobReport {
    pub id: usize,
    pub outcome: JobOutcome,
}

pub async fn submit_jobs(
    jobs: Vec<JobSpec>,
    workers: usize,
    capacity: usize,
    limit_ms: u64,
) -> Vec<JobReport> {
    // Wrong overload policy: awaits `send` instead of rejecting, so the queue
    // absorbs the burst and nothing is ever Rejected.
    let workers = workers.max(1);
    let capacity = capacity.max(1);
    let (job_tx, job_rx) = mpsc::channel::<JobSpec>(capacity);
    let shared_job_rx = Arc::new(tokio::sync::Mutex::new(job_rx));
    let (report_tx, mut report_rx) = mpsc::unbounded_channel::<JobReport>();

    let mut handles = Vec::with_capacity(workers);
    for _ in 0..workers {
        let shared_job_rx = Arc::clone(&shared_job_rx);
        let report_tx = report_tx.clone();
        handles.push(tokio::spawn(async move {
            loop {
                let job = {
                    let mut rx = shared_job_rx.lock().await;
                    rx.recv().await
                };
                let Some(job) = job else {
                    break;
                };
                let work = async {
                    sleep(Duration::from_millis(job.work_ms)).await;
                    if job.fail {
                        JobOutcome::Failed
                    } else {
                        JobOutcome::Completed(job.id as u64 * 10)
                    }
                };
                let outcome = match timeout(Duration::from_millis(limit_ms), work).await {
                    Ok(outcome) => outcome,
                    Err(_) => JobOutcome::TimedOut,
                };
                let _ = report_tx.send(JobReport { id: job.id, outcome });
            }
        }));
    }
    drop(report_tx);

    let mut reports = Vec::new();
    for job in jobs {
        job_tx.send(job).await.unwrap();
    }
    drop(job_tx);
    for handle in handles {
        handle.await.unwrap();
    }
    while let Ok(report) = report_rx.try_recv() {
        reports.push(report);
    }
    reports.sort_by_key(|report| report.id);
    reports
}
""",
        test=r"""
use exercise::{submit_jobs, JobOutcome, JobReport, JobSpec};
use std::time::Duration;

fn job(id: usize, work_ms: u64, fail: bool) -> JobSpec {
    JobSpec { id, work_ms, fail }
}

fn report(id: usize, outcome: JobOutcome) -> JobReport {
    JobReport { id, outcome }
}

#[tokio::test(start_paused = true)]
async fn rejects_when_queue_is_full() {
    let jobs = vec![job(0, 0, false), job(1, 0, false), job(2, 0, false), job(3, 0, false), job(4, 0, false)];
    let reports = tokio::time::timeout(Duration::from_secs(5), submit_jobs(jobs, 2, 2, 100))
        .await
        .expect("submit_jobs timed out");
    assert_eq!(
        reports,
        vec![
            report(0, JobOutcome::Completed(0)),
            report(1, JobOutcome::Completed(10)),
            report(2, JobOutcome::Rejected),
            report(3, JobOutcome::Rejected),
            report(4, JobOutcome::Rejected),
        ]
    );
}

#[tokio::test(start_paused = true)]
async fn times_out_slow_jobs() {
    let jobs = vec![job(0, 50, false), job(1, 150, false)];
    let reports = tokio::time::timeout(Duration::from_secs(5), submit_jobs(jobs, 2, 5, 100))
        .await
        .expect("submit_jobs timed out");
    assert_eq!(
        reports,
        vec![
            report(0, JobOutcome::Completed(0)),
            report(1, JobOutcome::TimedOut),
        ]
    );
}

#[tokio::test(start_paused = true)]
async fn reports_failed_jobs() {
    let jobs = vec![job(5, 10, true), job(6, 10, false)];
    let reports = tokio::time::timeout(Duration::from_secs(5), submit_jobs(jobs, 2, 5, 100))
        .await
        .expect("submit_jobs timed out");
    assert_eq!(
        reports,
        vec![
            report(5, JobOutcome::Failed),
            report(6, JobOutcome::Completed(60)),
        ]
    );
}

#[tokio::test(start_paused = true)]
async fn handles_empty_jobs() {
    let reports = tokio::time::timeout(Duration::from_secs(5), submit_jobs(vec![], 2, 2, 100))
        .await
        .expect("submit_jobs timed out");
    assert!(reports.is_empty());
}
""",
        hints=[
            "제출은 try_send로 하고 Full이면 그 job을 Rejected 보고서로 바꾼다. 워커는 timeout(limit, work)로 작업을 감싸 Err면 TimedOut, Ok면 fail 여부에 따라 Failed/Completed를 보낸다.",
            "워커 루프: Arc<Mutex<Receiver>>에서 job을 꺼내 let work = async { sleep(work_ms).await; if fail { Failed } else { Completed(id*10) } }; match timeout(limit, work).await { Ok(o)=>o, Err(_)=>TimedOut }. main: for job in jobs { match job_tx.try_send(job) { Ok=>{}, Err(Full(job)|Closed(job)) => reports.push(Rejected) } }.",
            "1) workers/capacity 보정 2) job channel(cap), shared rx, unbounded report channel 3) 워커 spawn: recv → timeout 작업 → report send 4) main: try_send, 실패분 Rejected 수집 5) drop(job_tx), 워커 await 6) report_rx에서 수집 후 id 정렬.",
        ],
        learned="과부하 정책은 큐 포화 시 즉시 거부(Rejected), 처리 시간 초과(TimedOut), 작업 실패(Failed)를 명시적으로 구분해야 하며, 각 경로가 결정적인 보고서를 남긴다는 것을 익혔다.",
        why="current_thread 런타임에서는 main이 try_send를 반복하는 동안 워커가 아직 poll되지 않으므로 queue capacity 2가 정확히 채워지고 id 0,1만 접수되어 나머지는 Rejected가 된다. 접수된 작업은 timeout으로 감싸져 150ms 작업은 100ms에 취소되어 TimedOut, fail 작업은 10ms 뒤 Failed가 된다. 모든 보고서를 id로 정렬해 완료 순서와 무관하게 결과가 같다.",
        compiler="JobSpec은 Send이므로 channel과 태스크로 이동할 수 있다. try_send의 Err는 TrySendError::Full(job) 또는 Closed(job)로 원래 값을 돌려주므로 id를 읽어 Rejected 보고서를 만들 수 있다.",
        runtime="큐가 가득 차면 try_send는 기다리지 않고 즉시 Err를 반환한다. timeout은 limit_ms가 지나면 작업 Future를 drop해 취소한다. capacity=2인 큐는 순간적인 버스트만 흡수하고 나머지는 호출자에게 즉시 알린다.",
        mistakes=["과부하에서 send().await로 무한 대기해 지연이 누적되게 하는 경우", "타임아웃된 작업을 Failed로 잘못 분류하는 경우", "Rejected 작업의 보고서를 누락해 호출자가 결과를 기다리게 하는 경우", "완료 순서로 결과를 반환해 호출자가 id로 매칭해야 하는 부담을 주는 경우"],
        real_world="주문 게이트웨이, 시세 처리, API 서버에서 큐가 가득 찼을 때 빠르게 429/Rejected를 돌려주는 것이 무한 대기보다 안전하다. 타임아웃과 실패를 구분하면 재시도 가능 여부를 결정할 수 있다. Chapter 13 최종 프로젝트에서 bounded order channel과 이 정책을 사용한다.",
    ),
]

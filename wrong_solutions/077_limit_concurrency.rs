// Representative WRONG solution for Exercise 077 - 동시 실행 개수 제한
// This file exists only for grader verification; it must fail the tests.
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

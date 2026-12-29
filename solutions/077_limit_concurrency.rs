// Reference solution for Exercise 077 - 동시 실행 개수 제한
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

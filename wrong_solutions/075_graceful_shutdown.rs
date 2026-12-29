// Representative WRONG solution for Exercise 075 - Graceful Shutdown
// This file exists only for grader verification; it must fail the tests.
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

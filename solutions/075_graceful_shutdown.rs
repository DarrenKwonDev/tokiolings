// Reference solution for Exercise 075 - Graceful Shutdown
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

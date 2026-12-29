// Representative WRONG solution for Exercise 080 - Bounded Worker Pool
// This file exists only for grader verification; it must fail the tests.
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

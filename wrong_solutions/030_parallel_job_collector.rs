// Representative WRONG solution for Exercise 030 - 병렬 작업 수집기 구현
// This file exists only for grader verification; it must fail the tests.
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

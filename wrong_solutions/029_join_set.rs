// Representative WRONG solution for Exercise 029 - JoinSet
// This file exists only for grader verification; it must fail the tests.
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

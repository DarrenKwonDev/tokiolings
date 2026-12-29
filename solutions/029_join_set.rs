// Reference solution for Exercise 029 - JoinSet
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
    let mut values = Vec::new();
    while let Some(result) = set.join_next().await {
        values.push(result.expect("join_set task panicked"));
    }
    (values, start.elapsed().as_millis() as u64)
}

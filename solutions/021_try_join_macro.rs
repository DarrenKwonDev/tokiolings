// Reference solution for Exercise 021 - tokio::try_join!
use tokio::time::{sleep, Duration, Instant};

pub type PairResult = Result<(i32, i32), &'static str>;

async fn delayed(ms: u64, value: PairResult) -> Result<i32, &'static str> {
    sleep(Duration::from_millis(ms)).await;
    value.map(|(a, _)| a)
}

pub async fn try_collect(
    a_ms: u64,
    a: PairResult,
    b_ms: u64,
    b: PairResult,
) -> (PairResult, u64) {
    let start = Instant::now();
    let result = tokio::try_join!(delayed(a_ms, a), delayed(b_ms, b));
    (result, start.elapsed().as_millis() as u64)
}

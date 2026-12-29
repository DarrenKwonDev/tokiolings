// Representative WRONG solution for Exercise 021 - tokio::try_join!
// This file exists only for grader verification; it must fail the tests.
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
    // Wrong: sequential execution. Even when both succeed, elapsed is the sum,
    // and an early error in `a` prevents `b` from even starting.
    let start = Instant::now();
    let first = match delayed(a_ms, a).await {
        Ok(v) => v,
        Err(e) => return (Err(e), start.elapsed().as_millis() as u64),
    };
    let second = match delayed(b_ms, b).await {
        Ok(v) => v,
        Err(e) => return (Err(e), start.elapsed().as_millis() as u64),
    };
    (Ok((first, second)), start.elapsed().as_millis() as u64)
}

// Representative WRONG solution for Exercise 027 - 여러 태스크 생성 및 결과 수집
// This file exists only for grader verification; it must fail the tests.
use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    // Wrong: spawns and immediately awaits one task at a time, so delays add up.
    let start = Instant::now();
    let mut results = Vec::new();
    for value in values {
        let handle = tokio::spawn(async move {
            sleep(Duration::from_millis(value)).await;
            value * value
        });
        results.push(handle.await.unwrap());
    }
    (results, start.elapsed().as_millis() as u64)
}

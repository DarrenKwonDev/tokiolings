// Reference solution for Exercise 027 - 여러 태스크 생성 및 결과 수집
use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    let start = Instant::now();
    let mut handles = Vec::with_capacity(values.len());
    for value in values {
        handles.push(tokio::spawn(async move {
            sleep(Duration::from_millis(value)).await;
            value * value
        }));
    }
    let mut results = Vec::with_capacity(handles.len());
    for handle in handles {
        results.push(handle.await.expect("worker task panicked"));
    }
    (results, start.elapsed().as_millis() as u64)
}

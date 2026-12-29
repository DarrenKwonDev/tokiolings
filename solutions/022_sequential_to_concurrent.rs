// Reference solution for Exercise 022 - 순차 실행을 동시 실행으로 변경
use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    let start = Instant::now();
    let (a, b, c) = tokio::join!(
        fetch(ids[0], log.clone()),
        fetch(ids[1], log.clone()),
        fetch(ids[2], log.clone())
    );
    (vec![a, b, c], start.elapsed().as_millis() as u64)
}

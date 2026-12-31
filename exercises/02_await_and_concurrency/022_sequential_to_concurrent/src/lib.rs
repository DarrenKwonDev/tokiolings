//! Exercise 022 - 순차 실행을 동시 실행으로 변경
//!
//! 학습 목표
//! 이미 동작하는 순차 코드의 반환값을 유지하면서
//! 동시 실행으로 바꿔 지연 시간을 줄인다.
//!
//! 요구사항
//! 1. 세 개의 fetch를 동시에 실행하시오.
//! 2. 반환되는 Vec<u32>는 입력 ids와 같은 순서를 유지하시오.
//! 3. 경과 가상 시간은 100ms가 되어야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 fetch 함수를 변경하지 마시오.
//! - ids는 [u32; 3] 고정 배열이다.

use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration, Instant};

async fn fetch(id: u32, log: Arc<Mutex<Vec<u32>>>) -> u32 {
    sleep(Duration::from_millis(100)).await;
    log.lock().unwrap().push(id);
    id * 2
}

pub async fn fetch_all(ids: [u32; 3], log: Arc<Mutex<Vec<u32>>>) -> (Vec<u32>, u64) {
    // Initial (working but sequential) implementation. Make it concurrent.
    let start = Instant::now();
    let mut results = Vec::with_capacity(3);

    let res = tokio::join!(
        fetch(ids[0], log.clone()),
        fetch(ids[1], log.clone()),
        fetch(ids[2], log.clone()),
    );
    let (a, b, c) = res;
    results.push(a);
    results.push(b);
    results.push(c);

    (results, start.elapsed().as_millis() as u64)
}

//! Exercise 017 - Sequential Execution
//!
//! 학습 목표
//! 두 async 작업을 순차적으로 await할 때 로그가 겹치지 않는다는 것을 관찰한다.
//!
//! 요구사항
//! 1. job(log, "A", 1)을 await한 뒤 job(log, "B", 2)를 await하시오.
//! 2. 두 반환값을 vec![a, b]로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 job 함수를 변경하지 마시오.

use std::sync::{Arc, Mutex};

async fn job(log: Arc<Mutex<Vec<String>>>, name: &'static str, value: i32) -> i32 {
    log.lock().unwrap().push(format!("{name}_start"));
    tokio::task::yield_now().await;
    log.lock().unwrap().push(format!("{name}_end"));
    value
}

pub async fn run_sequential(log: Arc<Mutex<Vec<String>>>) -> Vec<i32> {
    let a = job(log.clone(), "A", 1).await;
    let b = job(log.clone(), "B", 2).await;
    vec![a, b]
}

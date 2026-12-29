//! Exercise 072 - JoinHandle::abort
//!
//! 학습 목표
//! JoinHandle::abort로 실행 중인 태스크를 취소하고, await가 JoinError(is_cancelled)를 반환한다는 것을 확인한다.
//!
//! 요구사항
//! 1. "started"를 push하고 1초 sleep한 뒤 "finished"를 push하는 태스크를 spawn하시오.
//! 2. 태스크가 시작될 기회를 준 뒤 abort()를 호출하시오.
//! 3. JoinHandle.await의 에러에서 is_cancelled()를 확인하고, 로그 스냅샷과 함께 (스냅샷, 취소 여부)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - abort 후 JoinHandle.await를 호출하시오.

use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn abort_worker(log: Arc<Mutex<Vec<String>>>) -> (Vec<String>, bool) {
    todo!()
}

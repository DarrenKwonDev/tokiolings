//! Exercise 034 - multi_thread runtime
//!
//! 학습 목표
//! multi_thread 런타임의 워커 스레드 수를 확인하고, spawn된 태스크가 호출자와 다른 워커 스레드에서 실행됨을 관찰한다.
//!
//! 요구사항
//! 1. worker_threads(3)인 multi_thread 런타임을 만드시오.
//! 2. 그 런타임 안에서 호출자 ThreadId와 태스크 1개의 ThreadId, worker_threads 수, task_count=1을 RuntimeReport로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 RuntimeReport 구조체를 변경하지 마시오.

use std::thread::ThreadId;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RuntimeReport {
    pub worker_threads: usize,
    pub task_count: usize,
    pub task_thread: ThreadId,
    pub caller_thread: ThreadId,
}

pub fn inspect_runtime() -> RuntimeReport {
    todo!()
}

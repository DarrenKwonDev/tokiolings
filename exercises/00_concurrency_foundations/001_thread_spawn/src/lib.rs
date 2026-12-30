//! Exercise 001 - std::thread::spawn
//!
//! 학습 목표
//! std::thread::spawn으로 새 OS Thread를 만들고, 그 스레드에서 계산한 값을 반환받는다.
//!
//! 요구사항
//! 1. 새 스레드에서 42를 계산해 반환하시오.
//! 2. 그 스레드의 ThreadId와 계산 결과를 함께 반환하시오.
//!
//! 제약 조건
//! - 호출한 스레드에서 직접 값을 만들어 반환하지 마시오.

use std::thread::{self, JoinHandle, ThreadId};

pub fn compute_on_thread() -> (u64, ThreadId) {
    let handle: JoinHandle<u64> = thread::spawn(|| 42);
    let res = handle.join().unwrap(); // 여기서 handle을 소진함.
                                      // (res as u64)
}

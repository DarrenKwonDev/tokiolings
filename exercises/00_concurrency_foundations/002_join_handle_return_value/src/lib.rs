//! Exercise 002 - JoinHandle과 반환값
//!
//! 학습 목표
//! JoinHandle::join으로 워커 스레드의 반환값을 수집하고, 클로저가 동적으로 전달되는 것을 관찰한다.
//!
//! 요구사항
//! 1. 전달받은 클로저 f를 새 스레드에서 실행하시오.
//! 2. f의 반환값과 그 스레드의 ThreadId를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 호출한 스레드에서 f를 실행하지 마시오.

use std::thread::{self, ThreadId};

pub fn run_and_collect<F>(f: F) -> (i32, ThreadId)
where
    F: FnOnce() -> i32 + Send + 'static,
{
    let hd = thread::spawn(|| (f(), thread::current().id()));
    let res = hd.join().unwrap();
    res
}

//! Exercise 051 - MutexGuard와 RAII
//!
//! 학습 목표
//! MutexGuard가 스코프를 벗어날 때 자동으로 잠금을 해제하는 RAII 동작을 확인한다.
//!
//! 요구사항
//! 1. mutex를 잠그고 value를 Vec 끝에 push하시오.
//! 2. push 후 Vec의 길이를 반환하시오.
//! 3. 함수가 끝나면 잠금이 해제되어야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::sync::Mutex;

pub fn push_then_measure(mutex: &Mutex<Vec<i32>>, value: i32) -> usize {
    todo!()
}

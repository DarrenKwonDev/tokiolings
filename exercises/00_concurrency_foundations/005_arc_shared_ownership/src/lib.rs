//! Exercise 005 - Arc와 공유 소유권
//!
//! 학습 목표
//! Arc::clone으로 여러 스레드가 같은 데이터를 공유하고, strong_count로 소유자 수를 확인한다.
//!
//! 요구사항
//! 1. 데이터를 Arc로 감싸고 thread_count개의 스레드에 Arc::clone을 넘기시오.
//! 2. 각 스레드는 공유 데이터의 길이를 반환하시오.
//! 3. thread_count개의 Arc::clone을 모두 만든 직후(스레드를 spawn하기 전)에 Arc::strong_count로 읽은 값과 각 스레드의 반환값을 함께 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 데이터 Vec<String>을 스레드마다 복제하지 마시오.

use std::{sync::Arc, thread};

pub fn spawn_readers(data: Vec<String>, thread_count: usize) -> (Vec<usize>, usize) {
    let shared = Arc::new(data);

    for _ in 0..thread_count {
        thread::spawn(move || {})
    }
}

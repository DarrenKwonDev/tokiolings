//! Exercise 014 - Future의 중복 사용 및 소비
//!
//! 학습 목표
//! 하나의 Future를 두 번 await하려 할 때의 컴파일 오류를 이해하고,
//! 두 개의 독립적인 Future를 만들어 해결한다.
//!
//! 요구사항
//! 1. 컴파일 오류를 수정하시오.
//! 2. next_value를 두 번 호출해 1과 2를 차례로 얻으시오.
//! 3. 반환값 (first, second)와 카운터 증가 횟수가 모두 2가 되도록 하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 next_value를 변경하지 마시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn next_value(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn consume_two(counter: Arc<AtomicUsize>) -> (usize, usize) {
    let fut = next_value(Arc::clone(&counter));
    let fut2 = next_value(Arc::clone(&counter));
    let first = fut.await;
    let second = fut2.await;
    (first, second)
}

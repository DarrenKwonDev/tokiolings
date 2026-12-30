//! Exercise 010 - Lazy Execution
//!
//! 학습 목표
//! async fn 호출만으로는 본문이 실행되지 않고, await해야 부수 효과가 발생한다는 것을 실험으로 확인한다.
//!
//! 요구사항
//! 1. record(counter) Future를 만드시오.
//! 2. run이 true일 때만 그 Future를 await하시오.
//! 3. 반환값은 항상 그 시점의 counter 현재 값이다. run이 false면 증가하지 않은 값 그대로를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 record 함수를 변경하지 마시오.
//! - run이 false일 때 record를 실행하지 마시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn record(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub async fn run_lazy(counter: Arc<AtomicUsize>, run: bool) -> usize {
    if run {
        record(Arc::clone(&counter)).await;
    }
    counter.load(Ordering::SeqCst)
}

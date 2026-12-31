//! Exercise 015 - 일반 함수와 async 함수 비교
//!
//! 학습 목표
//! 동기 함수 호출은 즉시 실행되지만
//! async 함수 호출은 await 전까지 실행되지 않는다는 차이를 관찰한다.
//!
//! 요구사항
//! 1. normal_call(counter)은 mark Future를 만들고
//! await하지 않은 채 버린 뒤 카운터 값을 반환하시오.
//! 2. async_call(counter)은 mark(counter).await의 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 mark를 변경하지 마시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

async fn mark(counter: Arc<AtomicUsize>) -> usize {
    counter.fetch_add(1, Ordering::SeqCst) + 1
}

pub fn normal_call(counter: Arc<AtomicUsize>) -> usize {
    let fut = mark(Arc::clone(&counter));
    drop(fut);
    counter.load(Ordering::SeqCst)
}

pub async fn async_call(counter: Arc<AtomicUsize>) -> usize {
    mark(counter).await
}

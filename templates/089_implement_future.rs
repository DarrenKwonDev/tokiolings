//! Exercise 089 - Future trait 직접 구현
//!
//! 학습 목표
//! ReadyOnce<T>에 Future 트레이트를 직접 구현해 첫 poll에서 값을 반환하고, 완료 후 재poll은 panic하게 한다.
//!
//! 요구사항
//! 1. impl<T: Unpin> Future for ReadyOnce<T>를 구현하시오.
//! 2. 첫 poll에서 value.take()의 값을 Poll::Ready로 반환하시오.
//! 3. 값이 이미 소비된 뒤 다시 poll되면 panic하시오.
//!
//! 제약 조건
//! - 함수/타입 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct ReadyOnce<T> {
    value: Option<T>,
}

impl<T> ReadyOnce<T> {
    pub fn new(value: T) -> Self {
        Self { value: Some(value) }
    }
}

impl<T: Unpin> Future for ReadyOnce<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<T> {
        todo!()
    }
}

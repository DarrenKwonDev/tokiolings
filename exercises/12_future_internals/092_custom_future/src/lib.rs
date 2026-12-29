//! Exercise 092 - Custom Future
//!
//! 학습 목표
//! 첫 poll에서 wake_by_ref() 후 Pending, 두 번째 poll에서 값을 반환하는 YieldThenValue<T> Future를 구현한다.
//!
//! 요구사항
//! 1. impl<T: Unpin> Future for YieldThenValue<T>를 구현하시오.
//! 2. 첫 poll에서는 yielded=true, cx.waker().wake_by_ref(), Poll::Pending을 반환하시오.
//! 3. 두 번째 poll에서는 value.take()의 값을 Poll::Ready로 반환하시오.
//!
//! 제약 조건
//! - 함수/타입 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.

use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldThenValue<T> {
    value: Option<T>,
    yielded: bool,
}

impl<T> YieldThenValue<T> {
    pub fn new(value: T) -> Self {
        Self {
            value: Some(value),
            yielded: false,
        }
    }
}

impl<T: Unpin> Future for YieldThenValue<T> {
    type Output = T;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<T> {
        todo!()
    }
}
